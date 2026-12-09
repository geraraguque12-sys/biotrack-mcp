
from datetime import date
from typing import Literal

from pydantic import BaseModel, Field, ConfigDict


SampleStatus = Literal[
    "Collected",
    "Stored",
    "Processing",
    "Processed",
    "Discarded"
]


class Sample(BaseModel):

    model_config = ConfigDict(
        str_strip_whitespace=True,
        extra="forbid",
        allow_inf_nan=False
    )

    sample_id: str = Field(min_length=1)
    sample_type: str = Field(min_length=1)
    project: str = Field(min_length=1)

    collection_date: date

    status: SampleStatus = "Collected"

    storage_temperature_c: float | None = Field(
        default=None,
        ge=-273.15
    )

    concentration_mg_ml: float | None = Field(
        default=None,
        ge=0
    )

    volume_ml: float | None = Field(
        default=None,
        ge=0
    )

    notes: str | None = None
