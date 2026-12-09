
import json
import os
import subprocess
import sys

import pytest


def run_cli(*arguments, env=None):

    return subprocess.run(
        [
            sys.executable,
            "-m",
            "biotrack_mcp.client",
            *arguments
        ],
        capture_output=True,
        text=True,
        encoding="utf-8",
        env=env,
        timeout=30
    )


def test_cli_help():

    result = run_cli("--help")

    assert result.returncode == 0
    assert "dilution" in result.stdout
    assert "recovery" in result.stdout
    assert "summary" in result.stdout


def test_cli_dilution():

    result = run_cli(
        "dilution", "100", "20", "50"
    )

    assert result.returncode == 0, result.stderr

    data = json.loads(result.stdout)

    assert data["stock_volume_ml"] == pytest.approx(10)
    assert data["diluent_volume_ml"] == pytest.approx(40)


def test_cli_sample_workflow(tmp_path):

    env = os.environ.copy()

    env["BIOTRACK_DB_PATH"] = str(
        tmp_path / "cli_test.db"
    )

    sample_file = tmp_path / "sample.json"

    sample_file.write_text(
        json.dumps({
            "sample_id": "CLI-001",
            "sample_type": "Protein",
            "project": "CLI Test",
            "collection_date": "2026-12-08",
            "concentration_mg_ml": 2,
            "volume_ml": 100
        }),
        encoding="utf-8"
    )

    registration = run_cli(
        "register",
        str(sample_file),
        env=env
    )

    assert registration.returncode == 0, registration.stderr

    retrieval = run_cli(
        "get",
        "CLI-001",
        env=env
    )

    assert retrieval.returncode == 0, retrieval.stderr

    sample = json.loads(retrieval.stdout)

    assert sample["sample_id"] == "CLI-001"

    mass = run_cli(
        "mass",
        "CLI-001",
        env=env
    )

    assert mass.returncode == 0, mass.stderr

    data = json.loads(mass.stdout)

    assert data["protein_mass_mg"] == pytest.approx(200)
