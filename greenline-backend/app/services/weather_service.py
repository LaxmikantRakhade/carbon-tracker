import datetime
import time
from typing import Any

import httpx

from app.schemas.weather import WeatherCurrentData, WeatherImpact, WeatherResponse, WeatherUnits

OPEN_METEO_BASE_URL = "https://api.open-meteo.com/v1/forecast"
CACHE_TTL_SECONDS = 300  # 5 minutes TTL

# In-memory coordinate cache: {(lat_rounded, lon_rounded): {"timestamp": float, "data": WeatherResponse}}
_WEATHER_CACHE: dict[tuple[float, float], dict[str, Any]] = {}


def _get_cache_key(latitude: float, longitude: float) -> tuple[float, float]:
    return (round(latitude, 2), round(longitude, 2))


def calculate_weather_impact(
    temperature: float,
    humidity: float,
    precipitation: float,
    wind_speed: float,
) -> WeatherImpact:
    # 1. Precipitation score component (0 to 0.7)
    if precipitation <= 0.0:
        precip_score = 0.0
    elif precipitation <= 1.0:
        precip_score = 0.15 + (precipitation * 0.15)
    elif precipitation <= 5.0:
        precip_score = 0.30 + ((precipitation - 1.0) / 4.0) * 0.30
    else:
        precip_score = min(0.60 + ((precipitation - 5.0) / 10.0) * 0.35, 0.90)

    # 2. Wind speed score component (0 to 0.4)
    if wind_speed <= 15.0:
        wind_score = 0.0
    elif wind_speed <= 30.0:
        wind_score = ((wind_speed - 15.0) / 15.0) * 0.20
    else:
        wind_score = min(0.20 + ((wind_speed - 30.0) / 30.0) * 0.25, 0.45)

    # 3. Thermal strain component (0 to 0.15)
    temp_score = 0.0
    if temperature > 38.0:
        temp_score = min((temperature - 38.0) * 0.02, 0.12)
    elif temperature < 5.0:
        temp_score = min((5.0 - temperature) * 0.02, 0.12)

    total_score = min(max(precip_score + wind_score + temp_score, 0.0), 1.0)
    weather_score = round(total_score, 2)

    # Determine condition category & icon
    if precipitation > 5.0:
        condition_category = "Heavy Rain / Wet Surface"
        condition_icon = "⛈️"
        rec = "Wet road conditions: Caution advised, increased braking distance & rolling resistance."
    elif precipitation > 0.5:
        condition_category = "Rain / Showers"
        condition_icon = "🌧️"
        rec = "Light rain active: Moderate road slickness, minor speed reduction recommended."
    elif precipitation > 0.0:
        condition_category = "Passing Drizzle"
        condition_icon = "🌦️"
        rec = "Passing drizzle: Maintain standard eco-corridor speeds."
    elif wind_speed > 35.0:
        condition_category = "High Gusts / Wind Resistance"
        condition_icon = "💨"
        rec = "Strong crosswinds: Expect higher aerodynamic drag on cargo vehicles."
    elif humidity > 85.0:
        condition_category = "High Humidity / Mist"
        condition_icon = "🌫️"
        rec = "High ambient humidity: Mild thermal load, stable rolling dynamics."
    elif temperature > 38.0:
        condition_category = "Extreme Heat"
        condition_icon = "☀️🔥"
        rec = "High ambient temperature: Active battery thermal management active for EVs."
    else:
        condition_category = "Clear & Optimal Flow"
        condition_icon = "☀️"
        rec = "Optimal weather conditions: Maximum EV powertrain efficiency and lowest carbon intensity."

    eta_delay_percent = round(weather_score * 32.0, 1)
    carbon_emission_modifier = round(1.0 + (weather_score * 0.16), 3)
    ev_range_efficiency = round(max(100.0 - (weather_score * 18.0 + max(abs(temperature - 25.0) - 5, 0) * 0.9), 65.0), 1)

    return WeatherImpact(
        weather_score=weather_score,
        condition_category=condition_category,
        condition_icon=condition_icon,
        eta_delay_percent=eta_delay_percent,
        carbon_emission_modifier=carbon_emission_modifier,
        ev_range_efficiency_percent=ev_range_efficiency,
        recommendation=rec,
    )


def _build_fallback_weather(latitude: float, longitude: float) -> WeatherResponse:
    now_iso = datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M")
    current_data = WeatherCurrentData(
        time=now_iso,
        interval=900,
        temperature_2m=28.4,
        relative_humidity_2m=65.0,
        precipitation=0.0,
        wind_speed_10m=12.5,
    )
    impact = calculate_weather_impact(28.4, 65.0, 0.0, 12.5)
    return WeatherResponse(
        latitude=latitude,
        longitude=longitude,
        timezone="GMT",
        elevation=310.0,
        current_units=WeatherUnits(),
        current=current_data,
        impact=impact,
        cached=False,
        source="Open-Meteo (Offline Fallback)",
    )


def get_current_weather_sync(
    latitude: float = 21.1458,
    longitude: float = 79.0882,
    force_refresh: bool = False,
) -> WeatherResponse:
    cache_key = _get_cache_key(latitude, longitude)
    now = time.time()

    if not force_refresh and cache_key in _WEATHER_CACHE:
        entry = _WEATHER_CACHE[cache_key]
        if now - entry["timestamp"] < CACHE_TTL_SECONDS:
            res: WeatherResponse = entry["data"]
            res.cached = True
            return res

    params = {
        "latitude": latitude,
        "longitude": longitude,
        "current": "temperature_2m,relative_humidity_2m,precipitation,wind_speed_10m",
    }

    try:
        with httpx.Client(timeout=4.5) as client:
            response = client.get(OPEN_METEO_BASE_URL, params=params)
            response.raise_for_status()
            data = response.json()

            current_raw = data.get("current", {})
            temp = float(current_raw.get("temperature_2m", 25.0))
            hum = float(current_raw.get("relative_humidity_2m", 50.0))
            precip = float(current_raw.get("precipitation", 0.0))
            wind = float(current_raw.get("wind_speed_10m", 10.0))

            impact = calculate_weather_impact(temp, hum, precip, wind)

            weather_res = WeatherResponse(
                latitude=float(data.get("latitude", latitude)),
                longitude=float(data.get("longitude", longitude)),
                timezone=str(data.get("timezone", "GMT")),
                elevation=float(data.get("elevation", 0.0)) if data.get("elevation") is not None else None,
                current_units=WeatherUnits(
                    time=data.get("current_units", {}).get("time", "iso8601"),
                    interval=data.get("current_units", {}).get("interval", "seconds"),
                    temperature_2m=data.get("current_units", {}).get("temperature_2m", "°C"),
                    relative_humidity_2m=data.get("current_units", {}).get("relative_humidity_2m", "%"),
                    precipitation=data.get("current_units", {}).get("precipitation", "mm"),
                    wind_speed_10m=data.get("current_units", {}).get("wind_speed_10m", "km/h"),
                ),
                current=WeatherCurrentData(
                    time=str(current_raw.get("time", datetime.datetime.now(datetime.timezone.utc).isoformat())),
                    interval=current_raw.get("interval"),
                    temperature_2m=temp,
                    relative_humidity_2m=hum,
                    precipitation=precip,
                    wind_speed_10m=wind,
                ),
                impact=impact,
                cached=False,
                source="Open-Meteo API (No Key Required)",
            )

            _WEATHER_CACHE[cache_key] = {"timestamp": now, "data": weather_res}
            return weather_res

    except Exception:
        fallback = _build_fallback_weather(latitude, longitude)
        return fallback


async def get_current_weather_async(
    latitude: float = 21.1458,
    longitude: float = 79.0882,
    force_refresh: bool = False,
) -> WeatherResponse:
    cache_key = _get_cache_key(latitude, longitude)
    now = time.time()

    if not force_refresh and cache_key in _WEATHER_CACHE:
        entry = _WEATHER_CACHE[cache_key]
        if now - entry["timestamp"] < CACHE_TTL_SECONDS:
            res: WeatherResponse = entry["data"]
            res.cached = True
            return res

    params = {
        "latitude": latitude,
        "longitude": longitude,
        "current": "temperature_2m,relative_humidity_2m,precipitation,wind_speed_10m",
    }

    try:
        async with httpx.AsyncClient(timeout=4.5) as client:
            response = await client.get(OPEN_METEO_BASE_URL, params=params)
            response.raise_for_status()
            data = response.json()

            current_raw = data.get("current", {})
            temp = float(current_raw.get("temperature_2m", 25.0))
            hum = float(current_raw.get("relative_humidity_2m", 50.0))
            precip = float(current_raw.get("precipitation", 0.0))
            wind = float(current_raw.get("wind_speed_10m", 10.0))

            impact = calculate_weather_impact(temp, hum, precip, wind)

            weather_res = WeatherResponse(
                latitude=float(data.get("latitude", latitude)),
                longitude=float(data.get("longitude", longitude)),
                timezone=str(data.get("timezone", "GMT")),
                elevation=float(data.get("elevation", 0.0)) if data.get("elevation") is not None else None,
                current_units=WeatherUnits(
                    time=data.get("current_units", {}).get("time", "iso8601"),
                    interval=data.get("current_units", {}).get("interval", "seconds"),
                    temperature_2m=data.get("current_units", {}).get("temperature_2m", "°C"),
                    relative_humidity_2m=data.get("current_units", {}).get("relative_humidity_2m", "%"),
                    precipitation=data.get("current_units", {}).get("precipitation", "mm"),
                    wind_speed_10m=data.get("current_units", {}).get("wind_speed_10m", "km/h"),
                ),
                current=WeatherCurrentData(
                    time=str(current_raw.get("time", datetime.datetime.now(datetime.timezone.utc).isoformat())),
                    interval=current_raw.get("interval"),
                    temperature_2m=temp,
                    relative_humidity_2m=hum,
                    precipitation=precip,
                    wind_speed_10m=wind,
                ),
                impact=impact,
                cached=False,
                source="Open-Meteo API (No Key Required)",
            )

            _WEATHER_CACHE[cache_key] = {"timestamp": now, "data": weather_res}
            return weather_res

    except Exception:
        fallback = _build_fallback_weather(latitude, longitude)
        return fallback
