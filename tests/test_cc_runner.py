"""Subscription backend, offline: command construction, isolation, stream parsing."""
import json
import os
from pathlib import Path

from bench.harness.cc_runner import build_cmd, child_env, parse_stream


def test_isolation_flags(tmp_path: Path):
    cmd = build_cmd("Q?", "A", "claude-opus-5-5", "high", tmp_path)
    for flag in ("--system-prompt", "--strict-mcp-config", "--no-session-persistence"):
        assert flag in cmd
    assert cmd[cmd.index("--setting-sources") + 1] == "project"
    assert "--safe-mode" not in cmd                      # it blocks --mcp-config
    assert cmd[cmd.index("--tools") + 1] == ""          # no built-in tools in arm A
    assert "--mcp-config" not in cmd


def test_arm_tools(tmp_path: Path):
    b = build_cmd("Q?", "B", "m", "high", tmp_path)
    assert b[b.index("--tools") + 1] == "WebSearch,WebFetch" and "--mcp-config" not in b
    c = build_cmd("Q?", "C", "m", "high", tmp_path)
    assert c[c.index("--tools") + 1] == "" and "mcp__chemdata" in c[c.index("--allowedTools") + 1]
    cfg = json.loads(Path(c[c.index("--mcp-config") + 1]).read_text())
    assert cfg["mcpServers"]["chemdata"]["args"] == ["-m", "chemdata_mcp.server"]
    d = build_cmd("Q?", "D", "m", "high", tmp_path)
    assert "WebSearch" in d[d.index("--allowedTools") + 1] and "--mcp-config" in d


def test_api_key_removed_from_child(monkeypatch):
    monkeypatch.setenv("ANTHROPIC_API_KEY", "x")
    assert "ANTHROPIC_API_KEY" not in child_env()


def test_parse_stream():
    lines = [
        json.dumps({"type": "system", "subtype": "init", "tools": ["mcp__chemdata__get_property"]}),
        json.dumps({"type": "assistant", "message": {"content": [
            {"type": "tool_use", "name": "mcp__chemdata__get_property", "input": {}}]}}),
        json.dumps({"type": "assistant", "message": {"content": [
            {"type": "tool_use", "name": "WebSearch", "input": {}}]}}),
        "not json",
        json.dumps({"type": "result", "result": 'x\nANSWER: {"value": 1, "units": "K", "abstain": false, "sources": []}',
                    "usage": {"input_tokens": 10}, "total_cost_usd": 0.01, "num_turns": 3}),
    ]
    p = parse_stream(lines)
    assert p["init"]["tools"] == ["mcp__chemdata__get_property"]
    assert p["tool_calls"] == ["mcp__chemdata__get_property", "WebSearch"]
    assert p["result"]["num_turns"] == 3
