import logging
from collections.abc import Generator
from datetime import date, datetime, timezone
from uuid import uuid4

from sqlalchemy import MetaData, create_engine, select, text
from sqlalchemy.orm import DeclarativeBase, Session, sessionmaker

from app.config import settings

logger = logging.getLogger("greenline.database")

POSTGRES_NAMING_CONVENTION = {
    "ix": "ix_%(column_0_label)s",
    "uq": "uq_%(table_name)s_%(column_0_name)s",
    "ck": "ck_%(table_name)s_%(constraint_name)s",
    "fk": "fk_%(table_name)s_%(column_0_name)s_%(referred_table_name)s",
    "pk": "pk_%(table_name)s",
}


class Base(DeclarativeBase):
    metadata = MetaData(naming_convention=POSTGRES_NAMING_CONVENTION)


def _build_engine(database_url: str):
    if database_url.startswith("sqlite"):
        return create_engine(
            database_url,
            connect_args={"check_same_thread": False},
            pool_pre_ping=True,
        )
    try:
        eng = create_engine(database_url, pool_pre_ping=True)
        # Test connection
        with eng.connect() as conn:
            conn.execute(text("SELECT 1"))
        return eng
    except Exception as exc:
        logger.warning(
            "Could not connect to PostgreSQL database (%s). Falling back to local SQLite database (greenline.db).",
            exc,
        )
        return create_engine(
            "sqlite:///./greenline.db",
            connect_args={"check_same_thread": False},
            pool_pre_ping=True,
        )


engine = _build_engine(settings.DATABASE_URL)

SessionLocal = sessionmaker(
    autocommit=False,
    autoflush=False,
    bind=engine,
    class_=Session,
)


def get_db() -> Generator[Session, None, None]:
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


def seed_demo_data(db: Session) -> None:
    """Seed comprehensive initial data for Admin, Customer, and Driver roles."""
    from app.models.carbon_history import CarbonHistory
    from app.models.order import Order, OrderStatus
    from app.models.route_history import RouteHistory
    from app.models.user import User, UserRole
    from app.models.vehicle import FuelType, Vehicle
    from app.utils.security import hash_password

    # Check if users exist
    admin_user = db.scalar(select(User).where(User.email == "admin@greenline.app"))
    if admin_user:
        return  # already seeded

    logger.info("Seeding Greenline demo database...")

    password_hash = hash_password("greenline")

    # 1. Users
    admin = User(
        id=uuid4(),
        email="admin@greenline.app",
        full_name="Fleet Administrator",
        hashed_password=password_hash,
        role=UserRole.ADMIN,
        phone_number="+91-98765-43210",
        is_active=True,
    )
    customer = User(
        id=uuid4(),
        email="customer@greenline.app",
        full_name="Priya Sharma (Earth Guardian)",
        hashed_password=password_hash,
        role=UserRole.CUSTOMER,
        phone_number="+91-98765-43211",
        is_active=True,
    )
    driver = User(
        id=uuid4(),
        email="driver-042@greenline.app",
        full_name="Rajesh Kumar (Driver 042)",
        hashed_password=password_hash,
        role=UserRole.DRIVER,
        phone_number="+91-98765-43212",
        is_active=True,
    )
    db.add_all([admin, customer, driver])
    db.flush()

    # 2. Vehicles
    v1 = Vehicle(
        id=uuid4(),
        driver_id=driver.id,
        registration_number="KA-01-EV-2024",
        make="Tata",
        model="Ace EV Commercial",
        year=2024,
        fuel_type=FuelType.ELECTRIC,
        capacity_kg=1000.0,
        emission_factor_kg_per_km=0.020,
        average_fuel_efficiency=18.5,
    )
    v2 = Vehicle(
        id=uuid4(),
        driver_id=None,
        registration_number="KA-04-EV-8831",
        make="Mahindra",
        model="Treo Zor Cargo",
        year=2023,
        fuel_type=FuelType.ELECTRIC,
        capacity_kg=550.0,
        emission_factor_kg_per_km=0.015,
        average_fuel_efficiency=22.0,
    )
    v3 = Vehicle(
        id=uuid4(),
        driver_id=None,
        registration_number="KA-03-CN-1102",
        make="Eicher",
        model="Pro 2049 CNG",
        year=2022,
        fuel_type=FuelType.CNG,
        capacity_kg=2500.0,
        emission_factor_kg_per_km=0.095,
        average_fuel_efficiency=12.0,
    )
    v4 = Vehicle(
        id=uuid4(),
        driver_id=None,
        registration_number="KA-02-HB-9090",
        make="Toyota",
        model="Urban Hyryder Cargo Fleet",
        year=2024,
        fuel_type=FuelType.HYBRID,
        capacity_kg=800.0,
        emission_factor_kg_per_km=0.075,
        average_fuel_efficiency=24.5,
    )
    v5 = Vehicle(
        id=uuid4(),
        driver_id=None,
        registration_number="KA-05-DL-4920",
        make="Ashok Leyland",
        model="Bada Dost i4",
        year=2021,
        fuel_type=FuelType.DIESEL,
        capacity_kg=1800.0,
        emission_factor_kg_per_km=0.184,
        average_fuel_efficiency=9.5,
    )
    db.add_all([v1, v2, v3, v4, v5])
    db.flush()

    # 3. Orders (Bangalore logistics corridors)
    order1 = Order(
        id=uuid4(),
        customer_id=customer.id,
        driver_id=driver.id,
        vehicle_id=v1.id,
        status=OrderStatus.DELIVERED,
        pickup_address="Indiranagar 100ft Road Hub, Bangalore",
        dropoff_address="Koramangala 4th Block Delivery Hub, Bangalore",
        pickup_latitude=12.9784,
        pickup_longitude=77.6408,
        dropoff_latitude=12.9352,
        dropoff_longitude=77.6245,
        cargo_weight_kg=2400.0,
        notes="Eco-certified low carbon packaging dispatch.",
        scheduled_at=datetime.now(timezone.utc),
        delivered_at=datetime.now(timezone.utc),
    )
    order2 = Order(
        id=uuid4(),
        customer_id=customer.id,
        driver_id=driver.id,
        vehicle_id=v1.id,
        status=OrderStatus.IN_TRANSIT,
        pickup_address="Whitefield Tech Park, Bangalore",
        dropoff_address="HSR Layout Sector 2, Bangalore",
        pickup_latitude=12.9698,
        pickup_longitude=77.7500,
        dropoff_latitude=12.9121,
        dropoff_longitude=77.6446,
        cargo_weight_kg=1500.0,
        notes="Solar panels and inverter installation components.",
        scheduled_at=datetime.now(timezone.utc),
    )
    order3 = Order(
        id=uuid4(),
        customer_id=customer.id,
        driver_id=None,
        vehicle_id=None,
        status=OrderStatus.PENDING,
        pickup_address="MG Road Commercial Corridor, Bangalore",
        dropoff_address="Electronic City Phase 1, Bangalore",
        pickup_latitude=12.9756,
        pickup_longitude=77.6066,
        dropoff_latitude=12.8399,
        dropoff_longitude=77.6770,
        cargo_weight_kg=850.0,
        notes="Scheduled for off-peak green window dispatch.",
        scheduled_at=datetime.now(timezone.utc),
    )
    order4 = Order(
        id=uuid4(),
        customer_id=customer.id,
        driver_id=driver.id,
        vehicle_id=v4.id,
        status=OrderStatus.DELIVERED,
        pickup_address="Jayanagar 4th Block Market, Bangalore",
        dropoff_address="Marathahalli Bridge Junction, Bangalore",
        pickup_latitude=12.9250,
        pickup_longitude=77.5938,
        dropoff_latitude=12.9591,
        dropoff_longitude=77.6974,
        cargo_weight_kg=1200.0,
        notes="Organic farm produce consolidated route.",
        scheduled_at=datetime.now(timezone.utc),
        delivered_at=datetime.now(timezone.utc),
    )
    order5 = Order(
        id=uuid4(),
        customer_id=customer.id,
        driver_id=None,
        vehicle_id=None,
        status=OrderStatus.PENDING,
        pickup_address="Hebbal Flyover Logistics Center, Bangalore",
        dropoff_address="Rajajinagar Industrial Area, Bangalore",
        pickup_latitude=13.0358,
        pickup_longitude=77.5970,
        dropoff_latitude=12.9982,
        dropoff_longitude=77.5530,
        cargo_weight_kg=3100.0,
        notes="Heavy cargo requiring CNG or multi-stop batching.",
        scheduled_at=datetime.now(timezone.utc),
    )
    db.add_all([order1, order2, order3, order4, order5])
    db.flush()

    # 4. Route Histories
    rh1 = RouteHistory(
        id=uuid4(),
        order_id=order1.id,
        driver_id=driver.id,
        route_geometry="LINESTRING(77.6408 12.9784, 77.6512 12.9688, 77.6554 12.9512, 77.6472 12.9348, 77.6245 12.9352)",
        route_nodes=[
            {"name": "Indiranagar Hub", "lat": 12.9784, "lon": 77.6408},
            {"name": "Inner Ring Bypass", "lat": 12.9688, "lon": 77.6512},
            {"name": "Domlur Green Link", "lat": 12.9512, "lon": 77.6554},
            {"name": "Koramangala 80ft Road", "lat": 12.9348, "lon": 77.6472},
            {"name": "Koramangala Hub", "lat": 12.9352, "lon": 77.6245},
        ],
        route_points=[
            {"lat": 12.9784, "lon": 77.6408},
            {"lat": 12.9688, "lon": 77.6512},
            {"lat": 12.9512, "lon": 77.6554},
            {"lat": 12.9348, "lon": 77.6472},
            {"lat": 12.9352, "lon": 77.6245},
        ],
        distance_km=6.8,
        estimated_duration_minutes=22,
        actual_duration_minutes=21,
        optimization_score=94.5,
        started_at=datetime.now(timezone.utc),
        completed_at=datetime.now(timezone.utc),
    )
    rh4 = RouteHistory(
        id=uuid4(),
        order_id=order4.id,
        driver_id=driver.id,
        route_geometry="LINESTRING(77.5938 12.9250, 77.6200 12.9300, 77.6600 12.9450, 77.6974 12.9591)",
        route_nodes=[
            {"name": "Jayanagar", "lat": 12.9250, "lon": 77.5938},
            {"name": "BTM Corridor", "lat": 12.9300, "lon": 77.6200},
            {"name": "Bellandur Eco Flyover", "lat": 12.9450, "lon": 77.6600},
            {"name": "Marathahalli", "lat": 12.9591, "lon": 77.6974},
        ],
        route_points=[
            {"lat": 12.9250, "lon": 77.5938},
            {"lat": 12.9300, "lon": 77.6200},
            {"lat": 12.9450, "lon": 77.6600},
            {"lat": 12.9591, "lon": 77.6974},
        ],
        distance_km=14.2,
        estimated_duration_minutes=35,
        actual_duration_minutes=34,
        optimization_score=91.0,
        started_at=datetime.now(timezone.utc),
        completed_at=datetime.now(timezone.utc),
    )
    db.add_all([rh1, rh4])

    # 5. Carbon Histories
    ch1 = CarbonHistory(
        id=uuid4(),
        order_id=order1.id,
        user_id=customer.id,
        distance_km=6.8,
        emission_factor_kg_per_km=0.020,
        total_emission_kg=0.136,
        saved_emission_kg=1.115,  # vs 1.251 baseline diesel
        calculation_date=date.today(),
    )
    ch4 = CarbonHistory(
        id=uuid4(),
        order_id=order4.id,
        user_id=customer.id,
        distance_km=14.2,
        emission_factor_kg_per_km=0.075,
        total_emission_kg=1.065,
        saved_emission_kg=1.547,
        calculation_date=date.today(),
    )
    db.add_all([ch1, ch4])

    db.commit()
    logger.info("Demo database seeded successfully with Admin, Customer, Driver, Vehicles, and Orders.")


def init_db() -> None:
    """Initialize database tables and seed sample records if empty."""
    from app.models import CarbonHistory, Order, RouteHistory, User, Vehicle
    Base.metadata.create_all(bind=engine)
    with SessionLocal() as db:
        seed_demo_data(db)
