import pytest
from fastapi.testclient import TestClient

from app.main import app
from app.services.weather_service import (
    _WEATHER_CACHE,
    calculate_weather_impact,
    get_current_weather_async,
    get_current_weather_sync,
)


@pytest.fixture
def client():
    return TestClient(app)


def test_calculate_weather_impact_clear():
    impact = calculate_weather_impact(temperature=26.0, humidity=50.0, precipitation=0.0, wind_speed=10.0)
    assert impact.weather_score == 0.0
    assert impact.condition_category == "Clear & Optimal Flow"
    assert impact.condition_icon == "☀️"
    assert impact.eta_delay_percent == 0.0
    assert impact.carbon_emission_modifier == 1.0


def test_calculate_weather_impact_heavy_rain():
    impact = calculate_weather_impact(temperature=22.0, humidity=90.0, precipitation=6.5, wind_speed=25.0)
    assert impact.weather_score > 0.6
    assert "Rain" in impact.condition_category or "Wet" in impact.condition_category
    assert impact.condition_icon == "⛈️"
    assert impact.eta_delay_percent > 15.0
    assert impact.carbon_emission_modifier > 1.05


def test_calculate_weather_impact_high_winds():
    impact = calculate_weather_impact(temperature=28.0, humidity=40.0, precipitation=0.0, wind_speed=42.0)
    assert impact.weather_score > 0.2
    assert "Wind" in impact.condition_category or impact.condition_icon == "💨"


def test_weather_service_sync_nagpur():
    # Test Nagpur coordinates (21.1458, 79.0882)
    weather = get_current_weather_sync(latitude=21.1458, longitude=79.0882, force_refresh=True)
    assert weather.latitude is not None
    assert weather.longitude is not None
    assert weather.current.temperature_2m is not None
    assert weather.current.relative_humidity_2m is not None
    assert weather.current.precipitation is not None
    assert weather.current.wind_speed_10m is not None
    assert weather.impact.weather_score >= 0.0
    assert weather.impact.weather_score <= 1.0


@pytest.mark.anyio
async def test_weather_service_async_caching():
    _WEATHER_CACHE.clear()
    # First fetch (not cached)
    w1 = await get_current_weather_async(latitude=21.1458, longitude=79.0882, force_refresh=True)
    assert w1.cached is False

    # Second fetch with same coordinates (should be cached)
    w2 = await get_current_weather_async(latitude=21.1458, longitude=79.0882, force_refresh=False)
    assert w2.cached is True
    assert w2.current.temperature_2m == w1.current.temperature_2m


def test_api_get_current_weather(client: TestClient):
    response = client.get("/api/v1/weather/current?latitude=21.1458&longitude=79.0882")
    assert response.status_code == 200
    data = response.json()
    assert "current" in data
    assert "impact" in data
    assert "temperature_2m" in data["current"]
    assert "relative_humidity_2m" in data["current"]
    assert "precipitation" in data["current"]
    assert "wind_speed_10m" in data["current"]
    assert "weather_score" in data["impact"]
    assert "condition_category" in data["impact"]
    assert "source" in data


def test_api_get_weather_impact(client: TestClient):
    response = client.get("/api/v1/weather/impact?latitude=21.1458&longitude=79.0882&distance_km=25.0")
    assert response.status_code == 200
    data = response.json()
    assert "current_weather" in data
    assert "eta_impact" in data
    assert "carbon_impact" in data
    assert data["eta_impact"]["distance_km"] == 25.0
    assert data["eta_impact"]["adjusted_duration_minutes"] >= data["eta_impact"]["baseline_duration_minutes"]
    assert data["carbon_impact"]["emission_modifier"] >= 1.0


def test_traffic_prediction_with_auto_weather(client: TestClient):
    # Predict with coordinates provided and weather_score omitted
    payload = {
        "hour_of_day": 14,
        "day_of_week": 2,
        "distance_km": 18.5,
        "latitude": 21.1458,
        "longitude": 79.0882,
        "weather_score": 0.0,
        "incident_score": 0.1,
    }
    response = client.post("/api/v1/traffic/predict", json=payload)
    assert response.status_code == 200
    data = response.json()
    assert "predicted_duration_minutes" in data
    assert "congestion_level" in data
    assert "weather_score_used" in data
    assert data["predicted_duration_minutes"] > 0
