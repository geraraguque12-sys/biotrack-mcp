
import pytest

from biotrack_mcp.database import SampleDatabase
from biotrack_mcp.models import Sample


@pytest.fixture
def sample():

    return Sample(
        sample_id="TEST-001",
        sample_type="Purified Antibody",
        project="Test Project",
        collection_date="2026-12-08",
        status="Stored",
        concentration_mg_ml=2.5,
        volume_ml=10
    )


def test_register_and_retrieve(tmp_path, sample):

    db = SampleDatabase(tmp_path / "test.db")

    db.register_sample(sample)

    retrieved = db.get_sample("TEST-001")

    assert retrieved == sample
    assert db.list_samples() == [sample]


def test_database_persistence(tmp_path, sample):

    path = tmp_path / "test.db"

    first_db = SampleDatabase(path)
    first_db.register_sample(sample)

    second_db = SampleDatabase(path)

    assert second_db.get_sample("TEST-001") == sample


def test_duplicate_sample(tmp_path, sample):

    db = SampleDatabase(tmp_path / "test.db")

    db.register_sample(sample)

    with pytest.raises(ValueError):
        db.register_sample(sample)


def test_missing_sample(tmp_path):

    db = SampleDatabase(tmp_path / "test.db")

    assert db.get_sample("NONEXISTENT") is None
    assert db.list_samples() == []

def test_filter_samples(tmp_path, sample):

    db = SampleDatabase(tmp_path / "test.db")

    db.register_sample(sample)

    second_sample = Sample(
        sample_id="TEST-002",
        sample_type="Plasmid DNA",
        project="Gene Expression",
        collection_date="2026-12-08",
        status="Processing"
    )

    db.register_sample(second_sample)

    assert db.list_samples() == [
        sample, second_sample
    ]

    assert db.list_samples(
        project="Test Project"
    ) == [sample]

    assert db.list_samples(
        sample_type="Plasmid DNA"
    ) == [second_sample]

    assert db.list_samples(
        status="Stored"
    ) == [sample]

    assert db.list_samples(
        project="Test Project",
        status="Processing"
    ) == []


def test_update_sample_status(tmp_path, sample):

    db = SampleDatabase(tmp_path / "test.db")

    db.register_sample(sample)

    updated = db.update_status(
        "TEST-001",
        "Processed"
    )

    assert updated.status == "Processed"

    retrieved = db.get_sample("TEST-001")

    assert retrieved.status == "Processed"

    assert retrieved.sample_id == sample.sample_id

    assert retrieved.concentration_mg_ml == (
        sample.concentration_mg_ml
    )

    with pytest.raises(ValueError):
        db.update_status(
            "NONEXISTENT",
            "Processed"
        )

    with pytest.raises(ValueError):
        db.update_status(
            "TEST-001",
            "Unknown"
        )

    assert db.get_sample(
        "TEST-001"
    ).status == "Processed"
