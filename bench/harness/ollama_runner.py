"""Open-model backend: run a question through a local Ollama model, with or without the MCP.

Arms A (no tools) and C (chemdata MCP) only: Ollama has no web search, and adding our own
would make arm B a different arm from the Claude runs. Same system prompt, ANSWER-line
format and JSONL record shape as runner.py, so the grader and analyzer work unchanged.

Free to run (local GPU). Endpoint: CHEMDATA_OLLAMA_URL, default http://localhost:11434.
Tokens are Ollama's prompt_eval_count / eval_count; cost is 0.
"""
from __future__ import annotations

import json
import os
import time
from typing import Any

import httpx

from .runner import SYSTEM, McpBridge, parse_answer, question_for

OLLAMA = os.environ.get("CHEMDATA_OLLAMA_URL", "http://localhost:11434")
# Ollama defaults to a few-thousand-token context and silently truncates past it: MCP tool results
# overflowed it and the model lost the question (2026-11-17 run). Set it explicitly.
NUM_CTX = int(os.environ.get("CHEMDATA_OLLAMA_NUM_CTX", "16384"))
# Output cap. 4096 cut off long multi-step answers (ThermoQA cycles) before the ANSWER line.
NUM_PREDICT = int(os.environ.get("CHEMDATA_OLLAMA_NUM_PREDICT", "4096"))


def ollama_tools(bridge: McpBridge) -> list[dict[str, Any]]:
    return [{"type": "function", "function": {"name": t["name"], "description": t["description"],
                                              "parameters": t["input_schema"]}} for t in bridge.tools]


async def run_one_ollama(q: dict[str, Any], arm: str, model: str, bridge: McpBridge | None,
                         max_turns: int = 12, timeout_s: float = 600) -> dict[str, Any]:
    t0 = time.monotonic()
    msgs: list[dict[str, Any]] = [{"role": "system", "content": SYSTEM}, {"role": "user", "content": question_for(q, arm)}]
    tools = ollama_tools(bridge) if arm == "C" and bridge else None
    usage = {"input_tokens": 0, "output_tokens": 0, "cache_read_input_tokens": 0, "cache_creation_input_tokens": 0,
             "web_search_requests": 0, "web_fetch_requests": 0, "mcp_tool_calls": 0, "turns": 0}
    error, final_text, stop = None, "", None
    async with httpx.AsyncClient(timeout=timeout_s) as client:
        for _ in range(max_turns):
            body = {"model": model, "messages": msgs, "stream": False, "options": {"temperature": 0, "num_ctx": NUM_CTX, "num_predict": NUM_PREDICT}}
            if tools:
                body["tools"] = tools
            try:
                r = await client.post(f"{OLLAMA}/api/chat", json=body)
                r.raise_for_status()
                data = r.json()
            except Exception as e:  # noqa: BLE001
                error = f"ollama: {str(e)[:200]}"
                break
            usage["turns"] += 1
            usage["input_tokens"] += data.get("prompt_eval_count", 0) or 0
            usage["output_tokens"] += data.get("eval_count", 0) or 0
            msg = data.get("message") or {}
            msgs.append(msg)
            calls = msg.get("tool_calls") or []
            if not calls:
                final_text, stop = msg.get("content") or "", data.get("done_reason") or "stop"
                break
            for c in calls:
                fn = c.get("function") or {}
                args = fn.get("arguments") or {}
                if isinstance(args, str):
                    try:
                        args = json.loads(args)
                    except json.JSONDecodeError:
                        args = {}
                usage["mcp_tool_calls"] += 1
                try:
                    out, _ = await bridge.call(fn.get("name", ""), args)
                except Exception as e:  # noqa: BLE001
                    out = json.dumps({"error": str(e)[:300]})
                msgs.append({"role": "tool", "tool_name": fn.get("name", ""), "content": out[:20000]})
        else:
            error = f"no final answer after {max_turns} turns"
    return {"qid": q["id"], "tier": q["tier"], "arm": arm, "model": model, "effort": None,
            "backend": "ollama", "stop_reason": stop, "error": error, "refusal_category": None,
            "latency_s": round(time.monotonic() - t0, 3), "usage": usage, "cost_usd": 0.0,
            "answer": parse_answer(final_text), "final_text": final_text}
