from datetime import date
from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.database import get_db
from app.models.carbon_history import CarbonHistory
from app.models.user import User, UserRole
from app.schemas.carbon import (
    CarbonEstimateRequest,
    CarbonEstimateResponse,
    CarbonHistoryCreate,
    CarbonHistoryRead,
)
from app.schemas.common import APIMessage
from app.services.carbon_service import calculate_emission
from app.utils.dependencies import get_current_user, require_roles

router = APIRouter(prefix="/carbon", tags=["Carbon Emissions"])


@router.post("/calculate", response_model=CarbonEstimateResponse)
def calculate_carbon(payload: CarbonEstimateRequest) -> CarbonEstimateResponse:
    return calculate_emission(
        payload.distance_km,
        payload.emission_factor_kg_per_km,
        payload.baseline_emission_factor_kg_per_km,
    )


@router.post("/history", response_model=CarbonHistoryRead, status_code=status.HTTP_201_CREATED)
def create_carbon_history(
    payload: CarbonHistoryCreate,
    db: Session = Depends(get_db),
    _: User = Depends(require_roles([UserRole.ADMIN, UserRole.DRIVER])),
) -> CarbonHistory:
    estimate = calculate_emission(
        payload.distance_km,
        payload.emission_factor_kg_per_km,
        payload.baseline_emission_factor_kg_per_km,
    )
    carbon_history = CarbonHistory(
        order_id=payload.order_id,
        user_id=payload.user_id,
        distance_km=estimate.distance_km,
        emission_factor_kg_per_km=estimate.emission_factor_kg_per_km,
        total_emission_kg=estimate.total_emission_kg,
        saved_emission_kg=estimate.saved_emission_kg,
        calculation_date=payload.calculation_date or date.today(),
    )
    db.add(carbon_history)
    db.commit()
    db.refresh(carbon_history)
    return carbon_history


@router.get("/history", response_model=list[CarbonHistoryRead])
def list_carbon_history(
    skip: int = 0,
    limit: int = 100,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
) -> list[CarbonHistory]:
    statement = select(CarbonHistory).offset(skip).limit(limit)
    if current_user.role != UserRole.ADMIN:
        statement = statement.where(CarbonHistory.user_id == current_user.id)
    return list(db.scalars(statement))


@router.delete("/history/{carbon_history_id}", response_model=APIMessage)
def delete_carbon_history(
    carbon_history_id: UUID,
    db: Session = Depends(get_db),
    _: User = Depends(require_roles([UserRole.ADMIN])),
) -> APIMessage:
    carbon_history = db.get(CarbonHistory, carbon_history_id)
    if carbon_history is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Carbon history not found")
    db.delete(carbon_history)
    db.commit()
    return APIMessage(message="Carbon history deleted")
