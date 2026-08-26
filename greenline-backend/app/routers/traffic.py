from fastapi import APIRouter

from app.ml.traffic_model import traffic_predictor
from app.schemas.traffic import TrafficPredictionRequest, TrafficPredictionResponse
from app.services.weather_service import get_current_weather_sync

router = APIRouter(prefix="/traffic", tags=["Traffic Prediction"])


@router.post("/predict", response_model=TrafficPredictionResponse)
def predict_traffic(payload: TrafficPredictionRequest) -> TrafficPredictionResponse:
    weather_score = payload.weather_score
    condition_desc = None

    # If coordinates are provided and weather_score was not explicitly overridden (> 0)
    if payload.latitude is not None and payload.longitude is not None and weather_score == 0:
        weather = get_current_weather_sync(latitude=payload.latitude, longitude=payload.longitude)
        weather_score = weather.impact.weather_score
        condition_desc = f"{weather.impact.condition_icon} {weather.impact.condition_category}"
        # Update payload's weather score
        payload.weather_score = weather_score

    response = traffic_predictor.predict(payload)
    response.weather_score_used = weather_score
    response.weather_condition = condition_desc
    return response
