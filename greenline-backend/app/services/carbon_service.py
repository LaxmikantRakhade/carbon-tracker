from app.schemas.carbon import CarbonEstimateResponse


def calculate_emission(
    distance_km: float,
    emission_factor_kg_per_km: float,
    baseline_emission_factor_kg_per_km: float | None = None,
) -> CarbonEstimateResponse:
    total_emission_kg = distance_km * emission_factor_kg_per_km
    baseline_emission_kg = (
        distance_km * baseline_emission_factor_kg_per_km
        if baseline_emission_factor_kg_per_km is not None
        else total_emission_kg
    )
    saved_emission_kg = max(baseline_emission_kg - total_emission_kg, 0)

    return CarbonEstimateResponse(
        distance_km=round(distance_km, 3),
        emission_factor_kg_per_km=round(emission_factor_kg_per_km, 5),
        total_emission_kg=round(total_emission_kg, 3),
        saved_emission_kg=round(saved_emission_kg, 3),
    )
