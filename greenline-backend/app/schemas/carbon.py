from datetime import date, datetime
from uuid import UUID

from pydantic import BaseModel, ConfigDict, Field


class CarbonEstimateRequest(BaseModel):
    distance_km: float = Field(..., gt=0)
    emission_factor_kg_per_km: float = Field(..., ge=0)
    baseline_emission_factor_kg_per_km: float | None = Field(default=None, ge=0)


class CarbonEstimateResponse(BaseModel):
    distance_km: float
    emission_factor_kg_per_km: float
    total_emission_kg: float
    saved_emission_kg: float


class CarbonHistoryCreate(CarbonEstimateRequest):
    order_id: UUID
    user_id: UUID | None = None
    calculation_date: date | None = None


class CarbonHistoryRead(BaseModel):
    id: UUID
    order_id: UUID
    user_id: UUID | None
    distance_km: float
    emission_factor_kg_per_km: float
    total_emission_kg: float
    saved_emission_kg: float
    calculation_date: date
    created_at: datetime
    updated_at: datetime

    model_config = ConfigDict(from_attributes=True)
