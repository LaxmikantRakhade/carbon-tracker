import enum
from typing import TYPE_CHECKING
from uuid import UUID, uuid4

from sqlalchemy import Boolean, Enum, String, Uuid
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database import Base
from app.models.base import TimestampMixin

if TYPE_CHECKING:
    from app.models.carbon_history import CarbonHistory
    from app.models.order import Order
    from app.models.route_history import RouteHistory
    from app.models.vehicle import Vehicle


class UserRole(str, enum.Enum):
    ADMIN = "admin"
    CUSTOMER = "customer"
    DRIVER = "driver"


class User(TimestampMixin, Base):
    __tablename__ = "users"

    id: Mapped[UUID] = mapped_column(Uuid(as_uuid=True), primary_key=True, default=uuid4)
    email: Mapped[str] = mapped_column(String(255), unique=True, index=True, nullable=False)
    full_name: Mapped[str] = mapped_column(String(255), nullable=False)
    hashed_password: Mapped[str] = mapped_column(String(255), nullable=False)
    role: Mapped[UserRole] = mapped_column(
        Enum(UserRole, name="user_role", native_enum=False),
        nullable=False,
        default=UserRole.CUSTOMER,
    )
    phone_number: Mapped[str | None] = mapped_column(String(32), nullable=True)
    is_active: Mapped[bool] = mapped_column(Boolean, nullable=False, default=True)

    customer_orders: Mapped[list["Order"]] = relationship(
        back_populates="customer",
        foreign_keys="Order.customer_id",
    )
    driver_orders: Mapped[list["Order"]] = relationship(
        back_populates="driver",
        foreign_keys="Order.driver_id",
    )
    vehicles: Mapped[list["Vehicle"]] = relationship(back_populates="driver")
    route_histories: Mapped[list["RouteHistory"]] = relationship(back_populates="driver")
    carbon_histories: Mapped[list["CarbonHistory"]] = relationship(back_populates="user")
