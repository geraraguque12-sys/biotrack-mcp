
import asyncio
import sys

from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client

from biotrack_mcp.database import SampleDatabase


async def check_sample_tools(db_path):

    server_params = StdioServerParameters(
        command=sys.executable,
        args=["-m", "biotrack_mcp.server"],
        env={
            "BIOTRACK_DB_PATH": str(db_path)
        }
    )

    async with stdio_client(server_params) as (read, write):

        async with ClientSession(read, write) as session:

            await session.initialize()

            # 1. Verify tool discovery

            tools = await session.list_tools()

            tool_names = {
                tool.name for tool in tools.tools
            }

            expected_tools = {
                "calculate_dilution",
                "register_sample",
                "get_sample",
                "list_samples",
                "update_status"
            }

            assert expected_tools.issubset(tool_names)

            # 2. Register a synthetic sample

            sample_data = {
                "sample_id": "MCP-001",
                "sample_type": "Purified Antibody",
                "project": "MCP Test Project",
                "collection_date": "2026-12-08",
                "status": "Stored",
                "concentration_mg_ml": 2.5,
                "volume_ml": 10
            }

            registration = await session.call_tool(
                "register_sample",
                arguments={"sample": sample_data}
            )

            assert not registration.isError
            assert registration.structuredContent[
                "sample_id"
            ] == "MCP-001"

            # 3. Retrieve the registered sample

            retrieval = await session.call_tool(
                "get_sample",
                arguments={"sample_id": "MCP-001"}
            )

            assert not retrieval.isError
            assert retrieval.structuredContent[
                "status"
            ] == "Stored"

            # 4. Filter samples

            results = await session.call_tool(
                "list_samples",
                arguments={"status": "Stored"}
            )

            assert not results.isError
            assert results.structuredContent[
                "count"
            ] == 1

            assert results.structuredContent[
                "samples"
            ][0]["sample_id"] == "MCP-001"

            # 5. Update the sample status

            update = await session.call_tool(
                "update_status",
                arguments={
                    "sample_id": "MCP-001",
                    "status": "Processed"
                }
            )

            assert not update.isError
            assert update.structuredContent[
                "status"
            ] == "Processed"

            # 6. Verify the updated record

            updated = await session.call_tool(
                "get_sample",
                arguments={"sample_id": "MCP-001"}
            )

            assert not updated.isError
            assert updated.structuredContent[
                "status"
            ] == "Processed"

            # 7. Verify duplicate rejection

            duplicate = await session.call_tool(
                "register_sample",
                arguments={"sample": sample_data}
            )

            assert duplicate.isError

            # 8. Verify missing sample handling

            missing = await session.call_tool(
                "get_sample",
                arguments={"sample_id": "NONEXISTENT"}
            )

            assert missing.isError

            # 9. Verify that old status is no longer listed

            old_status = await session.call_tool(
                "list_samples",
                arguments={"status": "Stored"}
            )

            assert not old_status.isError
            assert old_status.structuredContent[
                "count"
            ] == 0


def test_mcp_sample_workflow(tmp_path):

    db_path = tmp_path / "mcp_test.db"

    asyncio.run(check_sample_tools(db_path))

    # Verify persistence after the MCP server closes

    db = SampleDatabase(db_path)

    sample = db.get_sample("MCP-001")

    assert sample is not None
    assert sample.status == "Processed"
    assert len(db.list_samples()) == 1
