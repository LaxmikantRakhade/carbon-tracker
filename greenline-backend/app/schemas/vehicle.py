from datetime import datetime
from uuid import UUID

from pydantic import BaseModel, ConfigDict, Field

from app.models.vehicle import FuelType


class VehicleBase(BaseModel):
    driver_id: UUID | None = None
    registration_number: str = Field(..., min_length=1, max_length=64)
    make: str = Field(..., min_length=1, max_length=100)
    model: str = Field(..., min_length=1, max_length=100)
    year: int | None = Field(default=None, ge=1900, le=2100)
    fuel_type: FuelType
    capacity_kg: float = Field(..., gt=0)
    emission_factor_kg_per_km: float = Field(..., ge=0)
    average_fuel_efficiency: float | None = Field(default=None, gt=0)


class VehicleCreate(VehicleBase):
    pass


class VehicleUpdate(BaseModel):
    driver_id: UUID | None = None
    registration_number: str | None = Field(default=None, min_length=1, max_length=64)
    make: str | None = Field(default=None, min_length=1, max_length=100)
    model: str | None = Field(default=None, min_length=1, max_length=100)
    year: int | None = Field(default=None, ge=1900, le=2100)
    fuel_type: FuelType | None = None
    capacity_kg: float | None = Field(default=None, gt=0)
    emission_factor_kg_per_km: float | None = Field(default=None, ge=0)
    average_fuel_efficiency: float | None = Field(default=None, gt=0)


class VehicleRead(VehicleBase):
    id: UUID
    created_at: datetime
    updated_at: datetime

    model_config = ConfigDict(from_attributes=True)
