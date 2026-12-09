
import sqlite3

from contextlib import closing
from pathlib import Path

from pydantic import TypeAdapter

from biotrack_mcp.models import Sample, SampleStatus


DEFAULT_DB_PATH = Path("data") / "biotrack.db"


class SampleDatabase:

    def __init__(
        self,
        db_path: str | Path = DEFAULT_DB_PATH
    ):
        self.db_path = Path(db_path)

        self.db_path.parent.mkdir(
            parents=True,
            exist_ok=True
        )

        self.initialize()

    def connect(self):
        connection = sqlite3.connect(self.db_path)
        connection.row_factory = sqlite3.Row

        return connection

    def initialize(self):

        with closing(self.connect()) as conn, conn:

            conn.execute("""
                CREATE TABLE IF NOT EXISTS samples (
                    sample_id TEXT PRIMARY KEY NOT NULL,
                    sample_type TEXT NOT NULL,
                    project TEXT NOT NULL,
                    collection_date TEXT NOT NULL,
                    status TEXT NOT NULL,
                    storage_temperature_c REAL,
                    concentration_mg_ml REAL,
                    volume_ml REAL,
                    notes TEXT,

                    CHECK (concentration_mg_ml >= 0),
                    CHECK (volume_ml >= 0),
                    CHECK (storage_temperature_c >= -273.15)
                )
            """)

    def register_sample(self, sample: Sample) -> Sample:

        with closing(self.connect()) as conn, conn:

            cursor = conn.execute("""
                INSERT INTO samples (
                    sample_id,
                    sample_type,
                    project,
                    collection_date,
                    status,
                    storage_temperature_c,
                    concentration_mg_ml,
                    volume_ml,
                    notes
                )
                VALUES (
                    :sample_id,
                    :sample_type,
                    :project,
                    :collection_date,
                    :status,
                    :storage_temperature_c,
                    :concentration_mg_ml,
                    :volume_ml,
                    :notes
                )
                ON CONFLICT(sample_id) DO NOTHING
            """, sample.model_dump(mode="json"))

            if cursor.rowcount == 0:
                raise ValueError(
                    f"Sample {sample.sample_id} already exists."
                )

        return sample

    def get_sample(self, sample_id: str) -> Sample | None:

        with closing(self.connect()) as conn:

            row = conn.execute("""
                SELECT *
                FROM samples
                WHERE sample_id = ?
            """, (sample_id,)).fetchone()

        if row is None:
            return None

        return Sample.model_validate(dict(row))

    
    def list_samples(
        self,
        project: str | None = None,
        sample_type: str | None = None,
        status: SampleStatus | None = None
    ) -> list[Sample]:

        conditions = []
        parameters = []

        filters = {
            "project": project,
            "sample_type": sample_type,
            "status": status
        }

        for field, value in filters.items():
            if value is not None:
                conditions.append(f"{field} = ?")
                parameters.append(value)

        query = "SELECT * FROM samples"

        if conditions:
            query += " WHERE " + " AND ".join(conditions)

        query += " ORDER BY sample_id"

        with closing(self.connect()) as conn:

            rows = conn.execute(
                query, parameters
            ).fetchall()

        return [
            Sample.model_validate(dict(row))
            for row in rows
        ]

    def update_status(
        self,
        sample_id: str,
        status: SampleStatus
    ) -> Sample:

        status = TypeAdapter(
            SampleStatus
        ).validate_python(status)

        with closing(self.connect()) as conn, conn:

            cursor = conn.execute("""
                UPDATE samples
                SET status = ?
                WHERE sample_id = ?
            """, (status, sample_id))

            if cursor.rowcount == 0:
                raise ValueError(
                    f"Sample {sample_id} does not exist."
                )

            row = conn.execute("""
                SELECT *
                FROM samples
                WHERE sample_id = ?
            """, (sample_id,)).fetchone()

            return Sample.model_validate(dict(row))

        
