import numpy as np

from app.schemas.traffic import TrafficPredictionRequest, TrafficPredictionResponse


class TrafficPredictor:
    def __init__(self) -> None:
        self._model = None
        self.model_version = "formula-fallback-v1"
        try:
            from xgboost import XGBRegressor

            self._model = XGBRegressor(
                n_estimators=30,
                max_depth=3,
                learning_rate=0.1,
                objective="reg:squarederror",
                random_state=42,
            )
            self._train_baseline_model()
            self.model_version = "xgboost-baseline-v1"
        except Exception:
            self._model = None

    def _train_baseline_model(self) -> None:
        training_rows: list[list[float]] = []
        training_targets: list[float] = []

        for hour in range(24):
            for day in range(7):
                for distance in (2, 5, 10, 25, 50, 100):
                    rush_hour_multiplier = 1.45 if hour in {8, 9, 17, 18, 19} else 1.0
                    weekend_multiplier = 0.9 if day in {5, 6} else 1.0
                    weather_score = 0.2 if hour % 3 else 0.6
                    incident_score = 0.1 if day % 2 else 0.3
                    duration = (
                        (distance / 38) * 60
                        * rush_hour_multiplier
                        * weekend_multiplier
                        * (1 + weather_score * 0.35)
                        * (1 + incident_score * 0.5)
                    )
                    training_rows.append([hour, day, distance, weather_score, incident_score])
                    training_targets.append(duration)

        if self._model is not None:
            self._model.fit(np.array(training_rows), np.array(training_targets))

    def predict(self, payload: TrafficPredictionRequest) -> TrafficPredictionResponse:
        if self._model is None:
            predicted_duration = self._predict_with_formula(payload)
        else:
            features = np.array(
                [
                    [
                        payload.hour_of_day,
                        payload.day_of_week,
                        payload.distance_km,
                        payload.weather_score,
                        payload.incident_score,
                    ]
                ]
            )
            predicted_duration = max(float(self._model.predict(features)[0]), 1.0)

        if predicted_duration / payload.distance_km < 2:
            congestion_level = "low"
        elif predicted_duration / payload.distance_km < 4:
            congestion_level = "medium"
        else:
            congestion_level = "high"

        return TrafficPredictionResponse(
            predicted_duration_minutes=round(predicted_duration, 2),
            congestion_level=congestion_level,
            model_version=self.model_version,
        )

    def _predict_with_formula(self, payload: TrafficPredictionRequest) -> float:
        rush_hour_multiplier = 1.45 if payload.hour_of_day in {8, 9, 17, 18, 19} else 1.0
        weekend_multiplier = 0.9 if payload.day_of_week in {5, 6} else 1.0
        return max(
            (payload.distance_km / 38)
            * 60
            * rush_hour_multiplier
            * weekend_multiplier
            * (1 + payload.weather_score * 0.35)
            * (1 + payload.incident_score * 0.5),
            1.0,
        )


traffic_predictor = TrafficPredictor()
