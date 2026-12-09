
from collections import Counter
from typing import Any

from biotrack_mcp.models import Sample
from biotrack_mcp import analysis


def get_protein_mass(sample: Sample) -> float:

    if sample.concentration_mg_ml is None:
        raise ValueError(
            f"Sample {sample.sample_id} has no "
            "concentration measurement."
        )

    if sample.volume_ml is None:
        raise ValueError(
            f"Sample {sample.sample_id} has no "
            "volume measurement."
        )

    return analysis.calculate_protein_mass(
        sample.concentration_mg_ml,
        sample.volume_ml
    )


def optional_mass(sample: Sample) -> float | None:

    if (
        sample.concentration_mg_ml is None
        or sample.volume_ml is None
    ):
        return None

    return get_protein_mass(sample)


def difference(
    initial: float | None,
    final: float | None
) -> float | None:

    if initial is None or final is None:
        return None

    return final - initial


def compare_samples(
    initial: Sample,
    final: Sample
) -> dict[str, Any]:

    initial_mass = optional_mass(initial)
    final_mass = optional_mass(final)

    return {
        "initial_sample": initial.sample_id,
        "final_sample": final.sample_id,

        "concentration_change_mg_ml": difference(
            initial.concentration_mg_ml,
            final.concentration_mg_ml
        ),

        "volume_change_ml": difference(
            initial.volume_ml,
            final.volume_ml
        ),

        "initial_mass_mg": initial_mass,
        "final_mass_mg": final_mass,

        "mass_change_mg": difference(
            initial_mass,
            final_mass
        )
    }


def summarize_project(
    project: str,
    samples: list[Sample]
) -> dict[str, Any]:

    return {
        "project": project,

        "total_samples": len(samples),

        "status_distribution": dict(
            Counter(s.status for s in samples)
        ),

        "sample_type_distribution": dict(
            Counter(s.sample_type for s in samples)
        ),

        "quantified_samples": sum(
            s.concentration_mg_ml is not None
            and s.volume_ml is not None
            for s in samples
        )
    }
