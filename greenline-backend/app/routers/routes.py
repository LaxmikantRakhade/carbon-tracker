from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.database import get_db
from app.models.route_history import RouteHistory
from app.models.user import User, UserRole
from app.schemas.common import APIMessage
from app.schemas.routing import RouteHistoryCreate, RouteHistoryRead, RouteOptimizationRequest, RouteOptimizationResponse
from app.services.routing_service import optimize_route
from app.utils.dependencies import get_current_user, require_roles

router = APIRouter(prefix="/routes", tags=["Route Optimization"])


@router.post("/optimize", response_model=RouteOptimizationResponse)
def optimize_delivery_route(payload: RouteOptimizationRequest) -> RouteOptimizationResponse:
    return optimize_route(payload)


@router.post("/history", response_model=RouteHistoryRead, status_code=status.HTTP_201_CREATED)
def create_route_history(
    payload: RouteHistoryCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_roles([UserRole.ADMIN, UserRole.DRIVER])),
) -> RouteHistory:
    driver_id = payload.driver_id or (current_user.id if current_user.role == UserRole.DRIVER else None)
    points_data = [p.model_dump() if hasattr(p, "model_dump") else p for p in payload.route_points]
    linestring_str = ", ".join(f"{p['longitude']} {p['latitude']}" for p in points_data if isinstance(p, dict) and "latitude" in p)

    route_history = RouteHistory(
        order_id=payload.order_id,
        driver_id=driver_id,
        route_geometry=f"LINESTRING({linestring_str})" if linestring_str else "",
        route_nodes=payload.route_nodes,
        route_points=points_data,
        distance_km=payload.distance_km,
        estimated_duration_minutes=payload.estimated_duration_minutes,
        actual_duration_minutes=payload.actual_duration_minutes,
        optimization_score=payload.optimization_score,
        started_at=payload.started_at,
        completed_at=payload.completed_at,
    )
    db.add(route_history)
    db.commit()
    db.refresh(route_history)
    return route_history


@router.get("/history", response_model=list[RouteHistoryRead])
def list_route_history(
    skip: int = 0,
    limit: int = 100,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
) -> list[RouteHistory]:
    statement = select(RouteHistory).order_by(RouteHistory.created_at.desc()).offset(skip).limit(limit)
    if current_user.role == UserRole.DRIVER:
        statement = statement.where(RouteHistory.driver_id == current_user.id)
    return list(db.scalars(statement))


@router.delete("/history/{route_history_id}", response_model=APIMessage)
def delete_route_history(
    route_history_id: UUID,
    db: Session = Depends(get_db),
    _: User = Depends(require_roles([UserRole.ADMIN])),
) -> APIMessage:
    route_history = db.get(RouteHistory, route_history_id)
    if route_history is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Route history not found")
    db.delete(route_history)
    db.commit()
    return APIMessage(message="Route history deleted")
