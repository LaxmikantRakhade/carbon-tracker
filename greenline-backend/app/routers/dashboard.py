from fastapi import APIRouter, Depends
from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.database import Base, engine, get_db, seed_demo_data
from app.models.carbon_history import CarbonHistory
from app.models.order import Order, OrderStatus
from app.models.route_history import RouteHistory
from app.models.user import User, UserRole
from app.models.vehicle import Vehicle
from app.schemas.common import APIMessage
from app.schemas.dashboard import DashboardSummary
from app.utils.dependencies import get_current_user

router = APIRouter(prefix="/dashboard", tags=["Dashboard Analytics"])


def _count(db: Session, statement) -> int:
    return int(db.scalar(statement) or 0)


def _sum(db: Session, statement) -> float:
    val = db.scalar(statement)
    return round(float(val or 0.0), 2)


@router.get("/summary", response_model=DashboardSummary)
def get_dashboard_summary(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
) -> DashboardSummary:
    if current_user.role == UserRole.CUSTOMER:
        total_orders = _count(db, select(func.count(Order.id)).where(Order.customer_id == current_user.id))
        pending_orders = _count(
            db,
            select(func.count(Order.id)).where(
                Order.customer_id == current_user.id, Order.status == OrderStatus.PENDING
            ),
        )
        delivered_orders = _count(
            db,
            select(func.count(Order.id)).where(
                Order.customer_id == current_user.id, Order.status == OrderStatus.DELIVERED
            ),
        )
        saved_emission = _sum(
            db,
            select(func.sum(CarbonHistory.saved_emission_kg)).where(CarbonHistory.user_id == current_user.id),
        )
        total_emission = _sum(
            db,
            select(func.sum(CarbonHistory.total_emission_kg)).where(CarbonHistory.user_id == current_user.id),
        )
        total_distance = _sum(
            db,
            select(func.sum(CarbonHistory.distance_km)).where(CarbonHistory.user_id == current_user.id),
        )
    elif current_user.role == UserRole.DRIVER:
        total_orders = _count(db, select(func.count(Order.id)).where(Order.driver_id == current_user.id))
        pending_orders = _count(
            db,
            select(func.count(Order.id)).where(
                Order.driver_id == current_user.id, Order.status == OrderStatus.IN_TRANSIT
            ),
        )
        delivered_orders = _count(
            db,
            select(func.count(Order.id)).where(
                Order.driver_id == current_user.id, Order.status == OrderStatus.DELIVERED
            ),
        )
        total_distance = _sum(
            db,
            select(func.sum(RouteHistory.distance_km)).where(RouteHistory.driver_id == current_user.id),
        )
        total_emission = _sum(
            db,
            select(func.sum(CarbonHistory.total_emission_kg)).join(
                Order, Order.id == CarbonHistory.order_id
            ).where(Order.driver_id == current_user.id),
        )
        saved_emission = _sum(
            db,
            select(func.sum(CarbonHistory.saved_emission_kg)).join(
                Order, Order.id == CarbonHistory.order_id
            ).where(Order.driver_id == current_user.id),
        )
    else:
        # Admin - System-wide
        total_orders = _count(db, select(func.count(Order.id)))
        pending_orders = _count(db, select(func.count(Order.id)).where(Order.status == OrderStatus.PENDING))
        delivered_orders = _count(db, select(func.count(Order.id)).where(Order.status == OrderStatus.DELIVERED))
        total_distance = _sum(db, select(func.sum(RouteHistory.distance_km)))
        total_emission = _sum(db, select(func.sum(CarbonHistory.total_emission_kg)))
        saved_emission = _sum(db, select(func.sum(CarbonHistory.saved_emission_kg)))

    return DashboardSummary(
        total_users=_count(db, select(func.count(User.id))),
        total_drivers=_count(db, select(func.count(User.id)).where(User.role == UserRole.DRIVER)),
        total_customers=_count(db, select(func.count(User.id)).where(User.role == UserRole.CUSTOMER)),
        total_vehicles=_count(db, select(func.count(Vehicle.id))),
        total_orders=total_orders,
        pending_orders=pending_orders,
        delivered_orders=delivered_orders,
        total_distance_km=total_distance,
        total_emission_kg=total_emission,
        total_saved_emission_kg=saved_emission,
    )


@router.post("/reset-demo", response_model=APIMessage)
def reset_demo_database() -> APIMessage:
    Base.metadata.drop_all(bind=engine)
    Base.metadata.create_all(bind=engine)
    with Session(engine) as db:
        seed_demo_data(db)
    return APIMessage(message="Demo database has been successfully reset and seeded.")
