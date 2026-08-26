from datetime import datetime
from uuid import UUID

from pydantic import BaseModel, ConfigDict, Field


class APIMessage(BaseModel):
    message: str


class Location(BaseModel):
    latitude: float = Field(..., ge=-90, le=90)
    longitude: float = Field(..., ge=-180, le=180)


class TimestampedSchema(BaseModel):
    created_at: datetime
    updated_at: datetime

    model_config = ConfigDict(from_attributes=True)


class IDSchema(BaseModel):
    id: UUID

    model_config = ConfigDict(from_attributes=True)
