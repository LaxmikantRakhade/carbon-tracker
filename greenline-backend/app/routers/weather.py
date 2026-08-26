from fastapi import APIRouter, Query

from app.schemas.weather import WeatherResponse
from app.services.weather_service import get_current_weather_async

router = APIRouter(prefix="/weather", tags=["Live Weather Telemetry (Open-Meteo)"])


@router.get("/current", response_model=WeatherResponse)
async def get_current_weather(
    latitude: float = Query(default=21.1458, description="Latitude (e.g. 21.1458 for Nagpur, 12.9716 for Bangalore)"),
    longitude: float = Query(default=79.0882, description="Longitude (e.g. 79.0882 for Nagpur, 77.5946 for Bangalore)"),
    force_refresh: bool = Query(default=False, description="Bypass cache and fetch fresh Open-Meteo data"),
) -> WeatherResponse:
    """
    Fetch real-time weather directly from the free keyless Open-Meteo API.
    Provides temperature (°C), relative humidity (%), precipitation (mm), wind speed (km/h),
    and computed eco & traffic impact metrics.
    """
    return await get_current_weather_async(
        latitude=latitude,
        longitude=longitude,
        force_refresh=force_refresh,
    )


@router.get("/impact")
async def get_weather_impact(
    latitude: float = Query(default=21.1458, description="Latitude for weather evaluation"),
    longitude: float = Query(default=79.0882, description="Longitude for weather evaluation"),
    distance_km: float = Query(default=15.0, gt=0, description="Route distance in km to calculate weather impact"),
) -> dict:
    """
    Calculates detailed weather friction impact on delivery transit time and fleet emissions.
    """
    weather = await get_current_weather_async(latitude=latitude, longitude=longitude)
    impact = weather.impact

    baseline_speed_kmph = 35.0
    baseline_duration_mins = (distance_km / baseline_speed_kmph) * 60.0
    weather_delay_mins = baseline_duration_mins * (impact.eta_delay_percent / 100.0)
    adjusted_duration_mins = baseline_duration_mins + weather_delay_mins

    baseline_emission_kg = distance_km * 0.12  # Standard fleet avg kg CO2/km
    weather_adjusted_emission_kg = baseline_emission_kg * impact.carbon_emission_modifier
    extra_emission_kg = weather_adjusted_emission_kg - baseline_emission_kg

    return {
        "location": {"latitude": weather.latitude, "longitude": weather.longitude},
        "current_weather": {
            "temperature_2m": weather.current.temperature_2m,
            "relative_humidity_2m": weather.current.relative_humidity_2m,
            "precipitation": weather.current.precipitation,
            "wind_speed_10m": weather.current.wind_speed_10m,
            "condition": impact.condition_category,
            "icon": impact.condition_icon,
        },
        "weather_score": impact.weather_score,
        "eta_impact": {
            "distance_km": round(distance_km, 2),
            "baseline_duration_minutes": round(baseline_duration_mins, 1),
            "weather_delay_minutes": round(weather_delay_mins, 1),
            "adjusted_duration_minutes": round(adjusted_duration_mins, 1),
            "delay_percentage": impact.eta_delay_percent,
        },
        "carbon_impact": {
            "emission_modifier": impact.carbon_emission_modifier,
            "baseline_emission_kg": round(baseline_emission_kg, 3),
            "weather_adjusted_emission_kg": round(weather_adjusted_emission_kg, 3),
            "extra_emission_kg": round(extra_emission_kg, 3),
            "ev_battery_efficiency_percent": impact.ev_range_efficiency_percent,
        },
        "recommendation": impact.recommendation,
        "cached": weather.cached,
        "source": weather.source,
    }
