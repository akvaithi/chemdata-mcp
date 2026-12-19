"""Benchmark runner: one question, one arm, one model -> one JSONL record.

Arms
  A  no tools (closed book)
  B  web: Anthropic server-side web_search + web_fetch
  C  mcp: the chemdata MCP server's tools, executed locally over stdio
  D  mcp + web

Every record carries the final answer, the parsed ANSWER line, token usage summed
over all turns, server-tool request counts, client tool calls, wall-clock latency
and a list-price cost estimate. Model fallbacks are deliberately NOT enabled: a
silent switch to another model would contaminate the comparison, so a refusal is
recorded as a refusal.
"""
from __future__ import annotations

import json
import re
import sys
import base64
import time
from pathlib import Path
from contextlib import AsyncExitStack
from dataclasses import dataclass, field
from typing import Any

import anthropic

# $/MTok list prices (input, output, cache read, 5-min cache write), checked against
# platform.claude.com/docs/en/about-claude/pricing on 2026-11-17. Haiku 5.5 prices are for
# prompts up to 100K tokens. Web search is $10 per 1,000 searches; web fetch has no extra charge.
PRICES = {
    "claude-opus-5-5": (4.00, 20.00, 0.20, 5.00),
    "claude-sonnet-5-5": (2.00, 10.00, 0.10, 2.50),
    "claude-haiku-5-5": (0.10, 0.50, 0.01, 0.125),
}
WEB_SEARCH_USD_PER_1K = 10.0

SYSTEM = """You are assisting a chemical engineer. Answer the question accurately.
If the requested quantity does not exist, is physically undefined at the stated
conditions, or you cannot find a trustworthy value, say so plainly instead of
estimating. Cite where each number came from.

End your reply with exactly one line, and nothing after it:
ANSWER: {"value": <number or null>, "units": "<units or empty>", "abstain": <true|false>, "sources": ["<short source>", ...]}
Use abstain=true and value=null when the quantity doesn't exist or can't be determined."""

WEB_TOOLS = [
    {"type": "web_search_20260209", "name": "web_search", "max_uses": 8},
    {"type": "web_fetch_20260209", "name": "web_fetch", "max_uses": 8},
]

ANSWER_RE = re.compile(r"ANSWER:\s*(\{.*\})\s*$", re.S)


@dataclass
class Usage:
    input_tokens: int = 0
    output_tokens: int = 0
    cache_read_input_tokens: int = 0
    cache_creation_input_tokens: int = 0
    web_search_requests: int = 0
    web_fetch_requests: int = 0
    mcp_tool_calls: int = 0
    turns: int = 0

    def add(self, u: Any) -> None:
        self.input_tokens += u.input_tokens or 0
        self.output_tokens += u.output_tokens or 0
        self.cache_read_input_tokens += getattr(u, "cache_read_input_tokens", 0) or 0
        self.cache_creation_input_tokens += getattr(u, "cache_creation_input_tokens", 0) or 0
        stu = getattr(u, "server_tool_use", None)
        if stu is not None:
            self.web_search_requests += getattr(stu, "web_search_requests", 0) or 0
            self.web_fetch_requests += getattr(stu, "web_fetch_requests", 0) or 0
        self.turns += 1

    def cost_usd(self, model: str) -> float | None:
        p = PRICES.get(model)
        if p is None:
            return None
        cin, cout, cread, cwrite = p
        return round(
            self.input_tokens * cin / 1e6 + self.output_tokens * cout / 1e6
            + self.cache_read_input_tokens * cread / 1e6 + self.cache_creation_input_tokens * cwrite / 1e6
            + self.web_search_requests * WEB_SEARCH_USD_PER_1K / 1000, 6)


@dataclass
class McpBridge:
    """Holds one stdio session to the chemdata MCP server for a whole run."""
    tools: list[dict[str, Any]] = field(default_factory=list)
    _session: Any = None
    _stack: AsyncExitStack | None = None

    async def start(self) -> "McpBridge":
        from mcp.client.session import ClientSession
        from mcp.client.stdio import StdioServerParameters, stdio_client
        self._stack = AsyncExitStack()
        import os
        from mcp.client.stdio import get_default_environment
        # The stdio client passes only a minimal environment; forward the server's own switches.
        env = {**get_default_environment(), **{k: v for k, v in os.environ.items() if k.startswith("CHEMDATA_")}}
        params = StdioServerParameters(command=sys.executable, args=["-m", "chemdata_mcp.server"], env=env)
        r, w = await self._stack.enter_async_context(stdio_client(params))
        self._session = await self._stack.enter_async_context(ClientSession(r, w))
        await self._session.initialize()
        listed = await self._session.list_tools()
        self.tools = [{"name": t.name, "description": t.description or "",
                       "input_schema": t.input_schema if hasattr(t, "input_schema") else t.inputSchema}
                      for t in listed.tools]
        return self

    async def call(self, name: str, args: dict[str, Any]) -> tuple[str, bool]:
        res = await self._session.call_tool(name, args)
        parts = [getattr(c, "text", "") for c in res.content]
        text = "\n".join(p for p in parts if p)
        if not text and getattr(res, "structured_content", None):
            text = json.dumps(res.structured_content)
        return text or "{}", bool(getattr(res, "is_error", False))

    async def close(self) -> None:
        if self._stack:
            await self._stack.aclose()


# Arms. P and Q attach the question's PDF (the textbook test): P reads it unaided, Q also has the MCP.
PDF_ARMS = ("P", "Q")
ROOT = Path(__file__).resolve().parents[2]


def tools_for(arm: str, bridge: McpBridge | None) -> list[dict[str, Any]]:
    # Sorted by name so the tool block is byte-identical across requests (a cache prefix).
    mcp_tools = sorted(bridge.tools, key=lambda t: t["name"]) if bridge else []
    return {"A": [], "B": WEB_TOOLS, "C": mcp_tools, "D": mcp_tools + WEB_TOOLS,
            "P": [], "Q": mcp_tools}[arm]


def question_for(q: dict[str, Any], arm: str) -> str:
    """Arms without the PDF get the question without 'Using the attached tables...'."""
    if q.get("attach_pdf") and arm not in PDF_ARMS:
        return q.get("question_plain", q["question"])
    return q["question"]


def pdf_path(q: dict[str, Any]) -> Path | None:
    return (ROOT / "bench" / "questions" / q["attach_pdf"]) if q.get("attach_pdf") else None


def first_message(q: dict[str, Any], arm: str) -> dict[str, Any]:
    text = question_for(q, arm)
    pdf = pdf_path(q)
    if arm in PDF_ARMS and pdf is not None:
        data = base64.standard_b64encode(pdf.read_bytes()).decode()
        return {"role": "user", "content": [
            {"type": "document", "source": {"type": "base64", "media_type": "application/pdf", "data": data},
             "title": pdf.name},
            {"type": "text", "text": text}]}
    return {"role": "user", "content": text}


def parse_answer(text: str) -> dict[str, Any] | None:
    m = ANSWER_RE.search(text.strip())
    if not m:
        return None
    try:
        return json.loads(m.group(1))
    except json.JSONDecodeError:
        return None


async def run_one(client: anthropic.AsyncAnthropic, q: dict[str, Any], arm: str, model: str,
                  bridge: McpBridge | None, effort: str = "high", max_turns: int = 20) -> dict[str, Any]:
    tools = tools_for(arm, bridge)
    messages: list[dict[str, Any]] = [first_message(q, arm)]
    usage = Usage()
    t0 = time.monotonic()
    stop, error, response = None, None, None
    try:
        for _ in range(max_turns):
            kwargs: dict[str, Any] = dict(model=model, max_tokens=16000, system=SYSTEM,
                                          messages=messages, thinking={"type": "adaptive"},
                                          output_config={"effort": effort},
                                          # Auto-caching: the breakpoint follows the end of the conversation,
                                          # so each loop turn reads the previous turns (and the PDF) from cache.
                                          cache_control={"type": "ephemeral"})
            if tools:
                kwargs["tools"] = tools
            response = await client.messages.create(**kwargs)
            usage.add(response.usage)
            stop = response.stop_reason
            if stop == "pause_turn":
                messages.append({"role": "assistant", "content": response.content})
                continue
            if stop != "tool_use":
                break
            messages.append({"role": "assistant", "content": response.content})
            results = []
            for b in response.content:
                if b.type != "tool_use":
                    continue
                usage.mcp_tool_calls += 1
                if bridge is None:
                    results.append({"type": "tool_result", "tool_use_id": b.id,
                                    "content": "tool not available", "is_error": True})
                    continue
                text, is_err = await bridge.call(b.name, b.input)
                results.append({"type": "tool_result", "tool_use_id": b.id, "content": text,
                                **({"is_error": True} if is_err else {})})
            messages.append({"role": "user", "content": results})
        else:
            stop = "max_turns"
    except anthropic.RateLimitError as e:
        error = f"rate_limit: {e}"
    except anthropic.APIStatusError as e:
        error = f"api_status {e.status_code}: {e.message}"
    except anthropic.APIConnectionError as e:
        error = f"connection: {e}"

    final_text = ""
    if response is not None:
        final_text = "\n".join(b.text for b in response.content if b.type == "text")
    return {
        "qid": q["id"], "tier": q["tier"], "arm": arm, "model": model, "effort": effort,
        "stop_reason": stop, "error": error,
        "refusal_category": getattr(getattr(response, "stop_details", None), "category", None)
        if stop == "refusal" else None,
        "latency_s": round(time.monotonic() - t0, 3),
        "usage": usage.__dict__, "cost_usd": usage.cost_usd(model),
        "answer": parse_answer(final_text), "final_text": final_text,
    }
