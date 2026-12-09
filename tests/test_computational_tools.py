
import asyncio
import sys

import pytest

from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client

from biotrack_mcp.database import SampleDatabase
from biotrack_mcp.models import Sample


async def check_computational_tools(db_path):

    server_params = StdioServerParameters(
        command=sys.executable,
        args=["-m", "biotrack_mcp.server"],
        env={"BIOTRACK_DB_PATH": str(db_path)}
    )

    async with stdio_client(server_params) as (read, write):

        async with ClientSession(read, write) as session:

            await session.initialize()

            async def call(name, arguments):

                result = await session.call_tool(
                    name,
                    arguments=arguments
                )

                assert not result.isError, str(result.content)

                assert result.structuredContent is not None

                return result.structuredContent

            sample_pair = {
                "initial_sample_id": "TEST-INITIAL",
                "final_sample_id": "TEST-FINAL"
            }

            # Verify protein mass

            mass = await call(
                "calculate_protein_mass",
                {"sample_id": "TEST-INITIAL"}
            )

            assert mass["protein_mass_mg"] == pytest.approx(200)

            # Verify protein recovery

            recovery = await call(
                "calculate_protein_recovery",
                sample_pair
            )

            assert recovery["recovery_percent"] == (
                pytest.approx(80)
            )

            assert recovery["mass_loss_mg"] == pytest.approx(40)

            # Verify fold concentration

            fold = await call(
                "calculate_fold_concentration",
                sample_pair
            )

            assert fold["fold_concentration"] == pytest.approx(4)

            # Verify molarity

            molarity = await call(
                "calculate_molarity",
                {
                    "mass_g": 5.844,
                    "molecular_weight_g_mol": 58.44,
                    "volume_l": 1
                }
            )

            assert molarity["molarity_mol_l"] == pytest.approx(0.1)

            # Verify sample comparison

            comparison = await call(
                "compare_samples",
                sample_pair
            )

            assert comparison["mass_change_mg"] == (
                pytest.approx(-40)
            )

            # Verify project summary

            summary = await call(
                "summarize_project",
                {"project": "Purification"}
            )

            assert summary["total_samples"] == 2

            # Verify missing sample handling

            missing = await session.call_tool(
                "calculate_protein_mass",
                arguments={"sample_id": "NONEXISTENT"}
            )

            assert missing.isError


def test_computational_tools(tmp_path):

    db_path = tmp_path / "computations.db"

    db = SampleDatabase(db_path)

    db.register_sample(
        Sample(
            sample_id="TEST-INITIAL",
            sample_type="Protein",
            project="Purification",
            collection_date="2026-12-08",
            status="Stored",
            concentration_mg_ml=2,
            volume_ml=100
        )
    )

    db.register_sample(
        Sample(
            sample_id="TEST-FINAL",
            sample_type="Protein",
            project="Purification",
            collection_date="2026-12-08",
            status="Processed",
            concentration_mg_ml=8,
            volume_ml=20
        )
    )

    asyncio.run(check_computational_tools(db_path))
