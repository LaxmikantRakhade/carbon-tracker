from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.database import get_db
from app.models.order import Order
from app.models.user import User, UserRole
from app.schemas.common import APIMessage, Location
from app.schemas.order import OrderCreate, OrderRead, OrderUpdate
from app.utils.dependencies import get_current_user, require_roles

router = APIRouter(prefix="/orders", tags=["Orders Management"])


def _serialize_order(order: Order) -> OrderRead:
    return OrderRead(
        id=order.id,
        customer_id=order.customer_id,
        driver_id=order.driver_id,
        vehicle_id=order.vehicle_id,
        status=order.status,
        pickup_address=order.pickup_address,
        dropoff_address=order.dropoff_address,
        pickup_location=Location(latitude=order.pickup_latitude, longitude=order.pickup_longitude),
        dropoff_location=Location(latitude=order.dropoff_latitude, longitude=order.dropoff_longitude),
        cargo_weight_kg=order.cargo_weight_kg,
        notes=order.notes,
        scheduled_at=order.scheduled_at,
        delivered_at=order.delivered_at,
        created_at=order.created_at,
        updated_at=order.updated_at,
    )


@router.get("", response_model=list[OrderRead])
def list_orders(
    skip: int = 0,
    limit: int = 100,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
) -> list[OrderRead]:
    statement = select(Order).order_by(Order.created_at.desc()).offset(skip).limit(limit)
    if current_user.role == UserRole.CUSTOMER:
        statement = statement.where(Order.customer_id == current_user.id)
    elif current_user.role == UserRole.DRIVER:
        statement = statement.where(Order.driver_id == current_user.id)

    orders = db.scalars(statement).all()
    return [_serialize_order(order) for order in orders]


@router.post("", response_model=OrderRead, status_code=status.HTTP_201_CREATED)
def create_order(
    payload: OrderCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_roles([UserRole.ADMIN, UserRole.CUSTOMER])),
) -> OrderRead:
    customer_id = payload.customer_id
    if current_user.role == UserRole.CUSTOMER or not customer_id:
        customer_id = current_user.id

    order = Order(
        customer_id=customer_id,
        driver_id=payload.driver_id,
        vehicle_id=payload.vehicle_id,
        status=payload.status,
        pickup_address=payload.pickup_address,
        dropoff_address=payload.dropoff_address,
        pickup_latitude=payload.pickup_location.latitude,
        pickup_longitude=payload.pickup_location.longitude,
        dropoff_latitude=payload.dropoff_location.latitude,
        dropoff_longitude=payload.dropoff_location.longitude,
        cargo_weight_kg=payload.cargo_weight_kg,
        notes=payload.notes,
        scheduled_at=payload.scheduled_at,
        delivered_at=payload.delivered_at,
    )
    db.add(order)
    db.commit()
    db.refresh(order)
    return _serialize_order(order)


@router.get("/{order_id}", response_model=OrderRead)
def get_order(
    order_id: UUID,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
) -> OrderRead:
    order = db.get(Order, order_id)
    if order is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Order not found")
    if current_user.role == UserRole.CUSTOMER and order.customer_id != current_user.id:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Insufficient permissions")
    if current_user.role == UserRole.DRIVER and order.driver_id != current_user.id:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Insufficient permissions")
    return _serialize_order(order)


@router.patch("/{order_id}", response_model=OrderRead)
def update_order(
    order_id: UUID,
    payload: OrderUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_roles([UserRole.ADMIN, UserRole.DRIVER])),
) -> OrderRead:
    order = db.get(Order, order_id)
    if order is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Order not found")
    if current_user.role == UserRole.DRIVER and order.driver_id != current_user.id:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Insufficient permissions")

    update_data = payload.model_dump(exclude_unset=True)
    pickup_location = update_data.pop("pickup_location", None)
    dropoff_location = update_data.pop("dropoff_location", None)
    if pickup_location is not None:
        if isinstance(pickup_location, dict):
            order.pickup_latitude = pickup_location.get("latitude", order.pickup_latitude)
            order.pickup_longitude = pickup_location.get("longitude", order.pickup_longitude)
        else:
            order.pickup_latitude = getattr(pickup_location, "latitude", order.pickup_latitude)
            order.pickup_longitude = getattr(pickup_location, "longitude", order.pickup_longitude)
    if dropoff_location is not None:
        if isinstance(dropoff_location, dict):
            order.dropoff_latitude = dropoff_location.get("latitude", order.dropoff_latitude)
            order.dropoff_longitude = dropoff_location.get("longitude", order.dropoff_longitude)
        else:
            order.dropoff_latitude = getattr(dropoff_location, "latitude", order.dropoff_latitude)
            order.dropoff_longitude = getattr(dropoff_location, "longitude", order.dropoff_longitude)

    for field, value in update_data.items():
        setattr(order, field, value)

    db.commit()
    db.refresh(order)
    return _serialize_order(order)


@router.delete("/{order_id}", response_model=APIMessage)
def delete_order(
    order_id: UUID,
    db: Session = Depends(get_db),
    _: User = Depends(require_roles([UserRole.ADMIN])),
) -> APIMessage:
    order = db.get(Order, order_id)
    if order is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Order not found")
    db.delete(order)
    db.commit()
    return APIMessage(message="Order deleted")
