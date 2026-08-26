from datetime import date
from typing import TYPE_CHECKING
from uuid import UUID, uuid4

from sqlalchemy import Date, Float, ForeignKey, Uuid
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database import Base
from app.models.base import TimestampMixin

if TYPE_CHECKING:
    from app.models.order import Order
    from app.models.user import User


class CarbonHistory(TimestampMixin, Base):
    __tablename__ = "carbon_histories"

    id: Mapped[UUID] = mapped_column(Uuid(as_uuid=True), primary_key=True, default=uuid4)
    order_id: Mapped[UUID] = mapped_column(
        Uuid(as_uuid=True),
        ForeignKey("orders.id", ondelete="CASCADE"),
        unique=True,
        nullable=False,
        index=True,
    )
    user_id: Mapped[UUID | None] = mapped_column(
        Uuid(as_uuid=True),
        ForeignKey("users.id", ondelete="SET NULL"),
        nullable=True,
        index=True,
    )
    distance_km: Mapped[float] = mapped_column(Float, nullable=False)
    emission_factor_kg_per_km: Mapped[float] = mapped_column(Float, nullable=False)
    total_emission_kg: Mapped[float] = mapped_column(Float, nullable=False)
    saved_emission_kg: Mapped[float] = mapped_column(Float, nullable=False, default=0.0)
    calculation_date: Mapped[date] = mapped_column(Date, nullable=False)

    order: Mapped["Order"] = relationship(back_populates="carbon_history")
    user: Mapped["User | None"] = relationship(back_populates="carbon_histories")
