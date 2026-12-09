
import pytest

from biotrack_mcp import analysis, sample_analysis
from biotrack_mcp.models import Sample


def test_protein_mass():

    result = analysis.calculate_protein_mass(2, 100)

    assert result == pytest.approx(200)


def test_protein_recovery():

    result = analysis.calculate_protein_recovery(200, 160)

    assert result == pytest.approx(80)


def test_fold_concentration():

    result = analysis.calculate_fold_concentration(2, 8)

    assert result == pytest.approx(4)


def test_molarity():

    result = analysis.calculate_molarity(
        5.844,
        58.44,
        1
    )

    assert result == pytest.approx(0.1)


@pytest.mark.parametrize(
    "function, arguments",
    [
        (analysis.calculate_protein_mass, (-2, 100)),
        (analysis.calculate_protein_mass, (float("nan"), 100)),
        (analysis.calculate_protein_recovery, (0, 160)),
        (analysis.calculate_fold_concentration, (0, 8)),
        (analysis.calculate_molarity, (5, 0, 1)),
        (analysis.calculate_molarity, (5, 58.44, 0))
    ]
)
def test_invalid_computations(function, arguments):

    with pytest.raises(ValueError):
        function(*arguments)


@pytest.fixture
def processing_samples():

    initial = Sample(
        sample_id="TEST-INITIAL",
        sample_type="Protein",
        project="Purification",
        collection_date="2026-12-08",
        status="Stored",
        concentration_mg_ml=2,
        volume_ml=100
    )

    final = Sample(
        sample_id="TEST-FINAL",
        sample_type="Protein",
        project="Purification",
        collection_date="2026-12-08",
        status="Processed",
        concentration_mg_ml=8,
        volume_ml=20
    )

    return initial, final


def test_compare_samples(processing_samples):

    initial, final = processing_samples

    result = sample_analysis.compare_samples(
        initial,
        final
    )

    assert result["initial_mass_mg"] == pytest.approx(200)

    assert result["final_mass_mg"] == pytest.approx(160)

    assert result["mass_change_mg"] == pytest.approx(-40)

    assert result["volume_change_ml"] == pytest.approx(-80)

    assert result["concentration_change_mg_ml"] == (
        pytest.approx(6)
    )

    incomplete = final.model_copy(
        update={"volume_ml": None}
    )

    missing_result = sample_analysis.compare_samples(
        initial,
        incomplete
    )

    assert missing_result["final_mass_mg"] is None


def test_summarize_project(processing_samples):

    samples = list(processing_samples)

    result = sample_analysis.summarize_project(
        "Purification",
        samples
    )

    assert result["total_samples"] == 2

    assert result["status_distribution"]["Stored"] == 1

    assert result["status_distribution"]["Processed"] == 1

    assert result["sample_type_distribution"]["Protein"] == 2

    assert result["quantified_samples"] == 2
