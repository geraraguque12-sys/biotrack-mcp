
import os

from mcp.server.fastmcp import FastMCP
from pydantic import BaseModel

from biotrack_mcp.analysis import calculate_dilution as dilution
from biotrack_mcp.database import SampleDatabase, DEFAULT_DB_PATH
from biotrack_mcp.models import Sample, SampleStatus

from typing import Any
from biotrack_mcp import analysis, sample_analysis

mcp = FastMCP("BioTrack")


def get_database() -> SampleDatabase:

    db_path = os.environ.get(
        "BIOTRACK_DB_PATH",
        str(DEFAULT_DB_PATH)
    )

    return SampleDatabase(db_path)


class SampleList(BaseModel):

    count: int
    samples: list[Sample]


# ==========================================
# Scientific computation tools
# ==========================================

@mcp.tool()
def calculate_dilution(
    stock_concentration: float,
    target_concentration: float,
    final_volume_ml: float
) -> dict[str, float]:
    """
    Calculate the stock and diluent volumes required
    to prepare a laboratory solution.

    Both concentrations must use the same units.
    All volumes are expressed in milliliters.
    """

    return dilution(
        stock_concentration,
        target_concentration,
        final_volume_ml
    )


# ==========================================
# Biomedical sample management tools
# ==========================================

@mcp.tool()
def register_sample(sample: Sample) -> Sample:
    """
    Register a new biomedical sample in the database.

    Each sample must have a unique sample ID.
    Collection dates must use YYYY-MM-DD format.
    """

    return get_database().register_sample(sample)


@mcp.tool()
def get_sample(sample_id: str) -> Sample:
    """
    Retrieve a biomedical sample using its unique ID.
    """

    sample = get_database().get_sample(sample_id)

    if sample is None:
        raise ValueError(
            f"Sample {sample_id} does not exist."
        )

    return sample


@mcp.tool()
def list_samples(
    project: str | None = None,
    sample_type: str | None = None,
    status: SampleStatus | None = None
) -> SampleList:
    """
    Retrieve biomedical samples.

    Optionally filter by project, sample type,
    or processing status using exact matches.

    If no filters are provided, return all samples.
    """

    samples = get_database().list_samples(
        project=project,
        sample_type=sample_type,
        status=status
    )

    return SampleList(
        count=len(samples),
        samples=samples
    )


@mcp.tool()
def update_status(
    sample_id: str,
    status: SampleStatus
) -> Sample:
    """
    Update the processing status of an existing sample.

    Allowed statuses:
    Collected, Stored, Processing, Processed, Discarded.
    """

    return get_database().update_status(
        sample_id,
        status
    )


# ==========================================
# Advanced scientific computation tools
# ==========================================

@mcp.tool()
def calculate_protein_mass(
    sample_id: str
) -> dict[str, Any]:
    """
    Calculate protein mass in mg using a registered
    sample's protein concentration and volume.

    The concentration must represent protein.
    """

    sample = get_sample(sample_id)

    mass = sample_analysis.get_protein_mass(sample)

    return {
        "sample_id": sample_id,
        "concentration_mg_ml": sample.concentration_mg_ml,
        "volume_ml": sample.volume_ml,
        "protein_mass_mg": mass
    }


@mcp.tool()
def calculate_protein_recovery(
    initial_sample_id: str,
    final_sample_id: str
) -> dict[str, Any]:
    """
    Calculate protein recovery between two samples
    representing the same protein before and after
    a related processing operation.
    """

    initial = get_sample(initial_sample_id)
    final = get_sample(final_sample_id)

    initial_mass = sample_analysis.get_protein_mass(initial)
    final_mass = sample_analysis.get_protein_mass(final)

    recovery = analysis.calculate_protein_recovery(
        initial_mass,
        final_mass
    )

    return {
        "initial_sample_id": initial_sample_id,
        "final_sample_id": final_sample_id,
        "initial_mass_mg": initial_mass,
        "final_mass_mg": final_mass,
        "recovery_percent": recovery,
        "mass_loss_mg": initial_mass - final_mass
    }


@mcp.tool()
def calculate_fold_concentration(
    initial_sample_id: str,
    final_sample_id: str
) -> dict[str, Any]:
    """
    Calculate the concentration factor between two
    registered samples of the same analyte.
    """

    initial = get_sample(initial_sample_id)
    final = get_sample(final_sample_id)

    if (
        initial.concentration_mg_ml is None
        or final.concentration_mg_ml is None
    ):
        raise ValueError(
            "Both samples require concentration data."
        )

    fold = analysis.calculate_fold_concentration(
        initial.concentration_mg_ml,
        final.concentration_mg_ml
    )

    return {
        "initial_sample_id": initial_sample_id,
        "final_sample_id": final_sample_id,
        "fold_concentration": fold
    }


@mcp.tool()
def calculate_molarity(
    mass_g: float,
    molecular_weight_g_mol: float,
    volume_l: float
) -> dict[str, float]:
    """
    Calculate molarity in mol/L from solute mass in
    grams, molecular weight in g/mol, and final
    solution volume in liters.
    """

    molarity = analysis.calculate_molarity(
        mass_g,
        molecular_weight_g_mol,
        volume_l
    )

    return {
        "mass_g": mass_g,
        "molecular_weight_g_mol": molecular_weight_g_mol,
        "volume_l": volume_l,
        "molarity_mol_l": molarity
    }


@mcp.tool()
def compare_samples(
    initial_sample_id: str,
    final_sample_id: str
) -> dict[str, Any]:
    """
    Compare two registered samples quantitatively.

    Changes are calculated as final minus initial.
    Compare measurements of the same analyte.
    Missing measurements are returned as null.
    """

    initial = get_sample(initial_sample_id)
    final = get_sample(final_sample_id)

    return sample_analysis.compare_samples(
        initial,
        final
    )


@mcp.tool()
def summarize_project(
    project: str
) -> dict[str, Any]:
    """
    Summarize registered samples within a project,
    including sample types, statuses, and the number
    containing both concentration and volume data.
    """

    samples = get_database().list_samples(
        project=project
    )

    return sample_analysis.summarize_project(
        project,
        samples
    )

# ==========================================
# Server entry point
# ==========================================

if __name__ == "__main__":
    mcp.run(transport="stdio")

