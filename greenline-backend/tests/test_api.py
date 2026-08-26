import pytest
from fastapi.testclient import TestClient

from app.main import app
from app.database import init_db

client = TestClient(app)


@pytest.fixture(scope="session", autouse=True)
def setup_database():
    init_db()


def test_health_check():
    res = client.get("/health")
    assert res.status_code == 200
    data = res.json()
    assert data["status"] == "ok"
    assert "Greenline API" in data["service"]


def test_serve_frontend_root():
    res = client.get("/")
    assert res.status_code == 200
    assert "Greenline" in res.text
    assert "<html" in res.text


def test_auth_login_and_me():
    # 1. Admin login
    res = client.post(
        "/api/v1/auth/login-json",
        json={"email": "admin@greenline.app", "password": "greenline"},
    )
    assert res.status_code == 200
    data = res.json()
    assert "access_token" in data
    assert data["user"]["email"] == "admin@greenline.app"
    token = data["access_token"]

    # 2. Get Me
    res_me = client.get(
        "/api/v1/auth/me",
        headers={"Authorization": f"Bearer {token}"},
    )
    assert res_me.status_code == 200
    me = res_me.json()
    assert me["email"] == "admin@greenline.app"
    assert me["role"] == "admin"


def test_auth_register_and_strict_password():
    from secrets import token_hex
    test_email = f"user_{token_hex(4)}@greenline.app"
    test_password = "StrictPassword@123"

    # 1. Register new user with strong password (letters, digits, special characters)
    res = client.post(
        "/api/v1/auth/register",
        json={
            "email": test_email,
            "password": test_password,
            "full_name": "New Logistics Partner",
            "role": "customer",
            "phone_number": "+91-99999-88888",
        },
    )
    assert res.status_code == 201
    data = res.json()
    assert "access_token" in data
    assert data["user"]["email"] == test_email
    assert data["user"]["full_name"] == "New Logistics Partner"
    assert data["user"]["role"] == "customer"

    # 2. Strict password check: WRONG password MUST FAIL (401)
    res_wrong = client.post(
        "/api/v1/auth/login-json",
        json={"email": test_email, "password": "WrongPassword@999"},
    )
    assert res_wrong.status_code == 401
    assert "Invalid email or password" in res_wrong.json()["detail"]

    # 3. Correct password MUST SUCCEED (200)
    res_correct = client.post(
        "/api/v1/auth/login-json",
        json={"email": test_email, "password": test_password},
    )
    assert res_correct.status_code == 200
    assert "access_token" in res_correct.json()


def test_password_complexity_rejection():
    # 1. No special character (letters + numbers only) -> MUST FAIL (400)
    res1 = client.post(
        "/api/v1/auth/register",
        json={
            "email": "user_nospecial@greenline.app",
            "password": "NoSpecialChar123",
            "full_name": "Test User",
            "role": "customer",
        },
    )
    assert res1.status_code == 400
    assert "special character" in res1.json()["detail"].lower()

    # 2. No numbers (letters + special char only) -> MUST FAIL (400)
    res2 = client.post(
        "/api/v1/auth/register",
        json={
            "email": "user_nonumber@greenline.app",
            "password": "NoNumbersHere@!",
            "full_name": "Test User",
            "role": "customer",
        },
    )
    assert res2.status_code == 400
    assert "number/digit" in res2.json()["detail"].lower()


def test_fake_email_rejection():
    # 1. Block disposable fake domain
    res_fake = client.post(
        "/api/v1/auth/register",
        json={
            "email": "user123@tempmail.com",
            "password": "ValidPassword@123",
            "full_name": "Fake User",
            "role": "customer",
        },
    )
    assert res_fake.status_code == 400
    assert "disposable" in res_fake.json()["detail"].lower()

    # 2. Block garbage user or domain
    res_garbage = client.post(
        "/api/v1/auth/register",
        json={
            "email": "aaaa@asdf.com",
            "password": "ValidPassword@123",
            "full_name": "Garbage User",
            "role": "customer",
        },
    )
    assert res_garbage.status_code == 400


def test_social_login_google_and_github():
    # 1. Google Social Auth
    res_google = client.post(
        "/api/v1/auth/social-login",
        json={
            "provider": "google",
            "email": "sarah.connor@gmail.com",
            "full_name": "Sarah Connor",
            "role": "customer",
        },
    )
    assert res_google.status_code == 200
    g_data = res_google.json()
    assert "access_token" in g_data
    assert g_data["user"]["email"] == "sarah.connor@gmail.com"

    # 2. GitHub Social Auth
    res_github = client.post(
        "/api/v1/auth/social-login",
        json={
            "provider": "github",
            "email": "dev-driver@github.com",
            "full_name": "Dev Driver",
            "role": "driver",
        },
    )
    assert res_github.status_code == 200
    gh_data = res_github.json()
    assert "access_token" in gh_data
    assert gh_data["user"]["email"] == "dev-driver@github.com"
    assert gh_data["user"]["role"] == "driver"


def test_demo_accounts_endpoint():
    res = client.get("/api/v1/auth/demo-accounts")
    assert res.status_code == 200
    accounts = res.json()
    assert len(accounts) >= 3
    assert any(a["role"] == "admin" for a in accounts)
    assert any(a["role"] == "customer" for a in accounts)
    assert any(a["role"] == "driver" for a in accounts)


def test_dashboard_summary():
    res_login = client.post(
        "/api/v1/auth/login-json",
        json={"email": "admin@greenline.app", "password": "greenline"},
    )
    token = res_login.json()["access_token"]

    res = client.get(
        "/api/v1/dashboard/summary",
        headers={"Authorization": f"Bearer {token}"},
    )
    assert res.status_code == 200
    data = res.json()
    assert data["total_vehicles"] >= 1
    assert data["total_orders"] >= 1


def test_orders_crud():
    # Login as Customer
    res_login = client.post(
        "/api/v1/auth/login-json",
        json={"email": "customer@greenline.app", "password": "greenline"},
    )
    cust_token = res_login.json()["access_token"]

    # 1. List customer orders
    res_orders = client.get(
        "/api/v1/orders",
        headers={"Authorization": f"Bearer {cust_token}"},
    )
    assert res_orders.status_code == 200
    orders = res_orders.json()
    assert isinstance(orders, list)

    # 2. Create a new Order
    res_create = client.post(
        "/api/v1/orders",
        headers={"Authorization": f"Bearer {cust_token}"},
        json={
            "pickup_address": "MG Road Logistics Hub",
            "dropoff_address": "Whitefield IT Park",
            "pickup_location": {"latitude": 12.9756, "longitude": 77.6066},
            "dropoff_location": {"latitude": 12.9698, "longitude": 77.7500},
            "cargo_weight_kg": 650.0,
            "notes": "Fragile organic produce",
            "status": "pending",
        },
    )
    assert res_create.status_code == 201
    created_order = res_create.json()
    assert created_order["pickup_address"] == "MG Road Logistics Hub"
    assert created_order["cargo_weight_kg"] == 650.0

    # 3. Update order as Admin
    res_admin = client.post(
        "/api/v1/auth/login-json",
        json={"email": "admin@greenline.app", "password": "greenline"},
    )
    admin_token = res_admin.json()["access_token"]

    res_patch = client.patch(
        f"/api/v1/orders/{created_order['id']}",
        headers={"Authorization": f"Bearer {admin_token}"},
        json={"status": "in_transit"},
    )
    assert res_patch.status_code == 200
    assert res_patch.json()["status"] == "in_transit"


def test_vehicles_list():
    res_login = client.post(
        "/api/v1/auth/login-json",
        json={"email": "admin@greenline.app", "password": "greenline"},
    )
    token = res_login.json()["access_token"]

    res = client.get(
        "/api/v1/vehicles",
        headers={"Authorization": f"Bearer {token}"},
    )
    assert res.status_code == 200
    vehicles = res.json()
    assert len(vehicles) >= 1
    assert any("EV" in v["registration_number"] or v["fuel_type"] == "electric" for v in vehicles)


def test_route_optimization():
    res = client.post(
        "/api/v1/routes/optimize",
        json={
            "start_node_id": "hub_koramangala",
            "end_node_id": "hub_indiranagar",
            "route_preference": "high",
        },
    )
    assert res.status_code == 200
    data = res.json()
    assert len(data["coordinates"]) >= 2
    assert data["distance_km"] > 0
    assert data["eco_savings_percent"] > 0


def test_traffic_prediction():
    res = client.post(
        "/api/v1/traffic/predict",
        json={
            "hour_of_day": 18,
            "day_of_week": 4,
            "distance_km": 15.0,
            "weather_score": 0.5,
            "incident_score": 0.2,
        },
    )
    assert res.status_code == 200
    data = res.json()
    assert data["predicted_duration_minutes"] > 0
    assert data["congestion_level"] in ["low", "medium", "high"]


def test_carbon_calculation():
    res = client.post(
        "/api/v1/carbon/calculate",
        json={
            "distance_km": 25.0,
            "emission_factor_kg_per_km": 0.020,  # EV
            "baseline_emission_factor_kg_per_km": 0.184,  # Diesel baseline
        },
    )
    assert res.status_code == 200
    data = res.json()
    assert data["distance_km"] == 25.0
    assert data["total_emission_kg"] == 0.5
    assert data["saved_emission_kg"] == 4.1
