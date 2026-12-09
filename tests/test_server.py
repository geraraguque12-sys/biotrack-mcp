
import asyncio
import sys

import pytest

from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client


async def check_mcp_server():

    server_params = StdioServerParameters(
        command=sys.executable,
        args=["-m", "biotrack_mcp.server"]
    )

    async with stdio_client(server_params) as (read, write):

        async with ClientSession(read, write) as session:

            await session.initialize()

            # Verify tool discovery
            tools = await session.list_tools()

            tool_names = [
                tool.name for tool in tools.tools
            ]

            assert "calculate_dilution" in tool_names

            # Verify tool execution
            result = await session.call_tool(
                "calculate_dilution",
                arguments={
                    "stock_concentration": 100,
                    "target_concentration": 20,
                    "final_volume_ml": 50
                }
            )

            assert not result.isError

            # Verify structured response
            data = result.structuredContent

            assert data is not None

            assert data["stock_volume_ml"] == pytest.approx(10)

            assert data["diluent_volume_ml"] == pytest.approx(40)

            # Verify handling of invalid requests
            invalid_result = await session.call_tool(
                "calculate_dilution",
                arguments={
                    "stock_concentration": 100,
                    "target_concentration": 200,
                    "final_volume_ml": 50
                }
            )

            assert invalid_result.isError


def test_mcp_server():

    asyncio.run(check_mcp_server())
