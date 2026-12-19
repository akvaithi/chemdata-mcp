"""End-to-end over stdio: the server starts, lists its tools, and answers a call."""
import json
import sys

import anyio
import pytest

from mcp.client.session import ClientSession
from mcp.client.stdio import StdioServerParameters, stdio_client

EXPECTED = {
    "resolve_compound", "get_property", "list_methods", "state_properties",
    "saturation_properties", "cubic_eos", "mixture_properties", "convert_units",
    "interpolate_table", "interpolate_table_2d", "list_sources",
}


async def _roundtrip():
    params = StdioServerParameters(command=sys.executable, args=["-m", "chemdata_mcp.server"])
    async with stdio_client(params) as (r, w):
        async with ClientSession(r, w) as session:
            await session.initialize()
            tools = {t.name for t in (await session.list_tools()).tools}
            res = await session.call_tool("get_property", {"compound": "water", "property": "Tc"})
            return tools, res


def test_stdio_roundtrip():
    tools, res = anyio.run(_roundtrip)
    assert tools == EXPECTED
    payload = res.structured_content or json.loads(res.content[0].text)
    payload = payload.get("result", payload)
    assert abs(payload["value"] - 647.096) < 0.01
