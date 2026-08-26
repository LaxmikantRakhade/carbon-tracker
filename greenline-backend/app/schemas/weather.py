from pydantic import BaseModel, Field


class WeatherCurrentData(BaseModel):
    time: str
    interval: int | None = None
    temperature_2m: float = Field(..., description="Temperature at 2m above ground in °C")
    relative_humidity_2m: float = Field(..., description="Relative humidity at 2m in %")
    precipitation: float = Field(..., description="Precipitation in mm")
    wind_speed_10m: float = Field(..., description="Wind speed at 10m above ground in km/h")


class WeatherUnits(BaseModel):
    time: str = "iso8601"
    interval: str = "seconds"
    temperature_2m: str = "°C"
    relative_humidity_2m: str = "%"
    precipitation: str = "mm"
    wind_speed_10m: str = "km/h"


class WeatherImpact(BaseModel):
    weather_score: float = Field(..., ge=0.0, le=1.0, description="Normalized weather friction factor (0=optimal, 1=severe)")
    condition_category: str = Field(..., description="Weather category description")
    condition_icon: str = Field(..., description="Emoji/icon representing condition")
    eta_delay_percent: float = Field(..., description="Estimated delivery duration increase percentage")
    carbon_emission_modifier: float = Field(..., description="Carbon emission multiplier factor based on road & air drag")
    ev_range_efficiency_percent: float = Field(..., description="Estimated EV battery efficiency under current temperature & humidity")
    recommendation: str = Field(..., description="Smart routing recommendation")


class WeatherResponse(BaseModel):
    latitude: float
    longitude: float
    timezone: str = "GMT"
    elevation: float | None = None
    current_units: WeatherUnits
    current: WeatherCurrentData
    impact: WeatherImpact
    cached: bool = False
    source: str = "Open-Meteo API (No Key Required)"
