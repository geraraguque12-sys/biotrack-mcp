
import pytest

from pydantic import ValidationError

from biotrack_mcp.models import Sample


VALID_SAMPLE = {
    "sample_id": "BIO-001",
    "sample_type": "Purified Antibody",
    "project": "mAb Development",
    "collection_date": "2026-12-08"
}


def test_valid_sample():

    sample = Sample(**VALID_SAMPLE)

    assert sample.sample_id == "BIO-001"
    assert sample.status == "Collected"
    assert sample.volume_ml is None


@pytest.mark.parametrize(
    "changes",
    [
        {"sample_id": ""},
        {"concentration_mg_ml": -5},
        {"volume_ml": -10},
        {"status": "Unknown"},
        {"storage_temperature_c": -300},
    ]
)
def test_invalid_sample(changes):

    data = VALID_SAMPLE.copy()
    data.update(changes)

    with pytest.raises(ValidationError):
        Sample(**data)
