from datetime import datetime
from uuid import UUID

from pydantic import BaseModel, Field

from app.models.order import OrderStatus
from app.schemas.common import Location


class OrderBase(BaseModel):
    customer_id: UUID | None = None
    driver_id: UUID | None = None
    vehicle_id: UUID | None = None
    status: OrderStatus = OrderStatus.PENDING
    pickup_address: str = Field(..., min_length=1, max_length=500)
    dropoff_address: str = Field(..., min_length=1, max_length=500)
    pickup_location: Location
    dropoff_location: Location
    cargo_weight_kg: float = Field(..., gt=0)
    notes: str | None = None
    scheduled_at: datetime | None = None
    delivered_at: datetime | None = None


class OrderCreate(OrderBase):
    pass


class OrderUpdate(BaseModel):
    customer_id: UUID | None = None
    driver_id: UUID | None = None
    vehicle_id: UUID | None = None
    status: OrderStatus | None = None
    pickup_address: str | None = Field(default=None, min_length=1, max_length=500)
    dropoff_address: str | None = Field(default=None, min_length=1, max_length=500)
    pickup_location: Location | None = None
    dropoff_location: Location | None = None
    cargo_weight_kg: float | None = Field(default=None, gt=0)
    notes: str | None = None
    scheduled_at: datetime | None = None
    delivered_at: datetime | None = None


class OrderRead(OrderBase):
    id: UUID
    created_at: datetime
    updated_at: datetime
