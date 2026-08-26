from pydantic import BaseModel, Field


class TrafficPredictionRequest(BaseModel):
    hour_of_day: int = Field(..., ge=0, le=23)
    day_of_week: int = Field(..., ge=0, le=6)
    distance_km: float = Field(..., gt=0)
    weather_score: float = Field(default=0, ge=0, le=1)
    incident_score: float = Field(default=0, ge=0, le=1)
    latitude: float | None = Field(default=None, description="Optional latitude to auto-fetch live Open-Meteo weather score")
    longitude: float | None = Field(default=None, description="Optional longitude to auto-fetch live Open-Meteo weather score")


class TrafficPredictionResponse(BaseModel):
    predicted_duration_minutes: float
    congestion_level: str
    model_version: str
    weather_score_used: float = 0.0
    weather_condition: str | None = None
