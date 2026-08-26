from datetime import datetime
from uuid import UUID

from pydantic import BaseModel, ConfigDict, Field

from app.schemas.common import Location


class RouteNode(BaseModel):
    id: str
    location: Location
    name: str | None = None


class RouteEdge(BaseModel):
    source: str
    target: str
    distance_km: float = Field(..., gt=0)
    average_speed_kmph: float = Field(default=40, gt=0)
    traffic_multiplier: float = Field(default=1, gt=0)


class RouteOptimizationRequest(BaseModel):
    start_node_id: str = "hub_koramangala"
    end_node_id: str = "hub_indiranagar"
    start_location: Location | None = None
    end_location: Location | None = None
    nodes: list[RouteNode] = Field(default_factory=list)
    edges: list[RouteEdge] = Field(default_factory=list)
    route_preference: str = Field(default="high", description="high (Dark Green), medium (Green), low (Light Green), or shortest")


class RouteOptimizationResponse(BaseModel):
    path: list[str]
    path_names: list[str] = Field(default_factory=list)
    coordinates: list[Location] = Field(default_factory=list)
    distance_km: float
    estimated_duration_minutes: int
    eco_savings_percent: float = 36.8
    traffic_level: str = "Clear flow"
    recommendation: str = "Dark Green Route - High clear-flow bypass"


class RouteHistoryCreate(BaseModel):
    order_id: UUID
    driver_id: UUID | None = None
    route_points: list[Location] = Field(default_factory=list)
    route_nodes: list[dict] = Field(default_factory=list)
    distance_km: float = Field(..., gt=0)
    estimated_duration_minutes: int = Field(..., gt=0)
    actual_duration_minutes: int | None = Field(default=None, gt=0)
    optimization_score: float | None = None
    started_at: datetime | None = None
    completed_at: datetime | None = None


class RouteHistoryRead(BaseModel):
    id: UUID
    order_id: UUID
    driver_id: UUID | None
    route_nodes: list[dict]
    route_points: list[dict] = Field(default_factory=list)
    distance_km: float
    estimated_duration_minutes: int
    actual_duration_minutes: int | None
    optimization_score: float | None
    started_at: datetime | None
    completed_at: datetime | None
    created_at: datetime
    updated_at: datetime

    model_config = ConfigDict(from_attributes=True)
