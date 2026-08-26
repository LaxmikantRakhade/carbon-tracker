# Greenline Backend

Backend-only FastAPI service for Greenline, focused on authentication, fleet operations, route optimization, carbon tracking, traffic prediction, and analytics APIs.

This backend includes:

- JWT authentication with bcrypt password hashing
- Role-aware APIs for Admin, Customer, and Driver users
- User, vehicle, and order management
- Route optimization using NetworkX A*
- Carbon emission calculation and history
- Traffic prediction using XGBoost
- Dashboard analytics APIs
- PostgreSQL/PostGIS SQLAlchemy models
- Alembic migrations

All APIs are backend-only and testable through Swagger or Postman.

## Tech Stack

- Python 3.12+
- FastAPI
- PostgreSQL + PostGIS
- SQLAlchemy
- Pydantic
- JWT authentication
- bcrypt
- Alembic
- NetworkX
- XGBoost
- Uvicorn

## Setup

```bash
cd greenline-backend
python3.12 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
```

Update `DATABASE_URL` in `.env` for your local PostgreSQL/PostGIS database.

## Database

Create a PostgreSQL database with the PostGIS extension enabled:

```sql
CREATE DATABASE greenline;
\c greenline
CREATE EXTENSION IF NOT EXISTS postgis;
```

Generate the first migration after database connectivity is configured:

```bash
alembic upgrade head
```

## Run

```bash
uvicorn app.main:app --reload
```

Swagger docs will be available at:

```text
http://127.0.0.1:8000/docs
```

## API Groups

- `POST /api/v1/auth/register`
- `POST /api/v1/auth/login`
- `GET /api/v1/auth/me`
- `/api/v1/users`
- `/api/v1/vehicles`
- `/api/v1/orders`
- `/api/v1/routes/optimize`
- `/api/v1/routes/history`
- `/api/v1/carbon/calculate`
- `/api/v1/carbon/history`
- `/api/v1/traffic/predict`
- `/api/v1/dashboard/summary`

## Authentication

Use `POST /api/v1/auth/register` to create a user, then use `POST /api/v1/auth/login` with form fields:

- `username`: user email
- `password`: user password

Copy the returned bearer token into Swagger's `Authorize` dialog.

## Current Structure

```text
greenline-backend/
app/
    main.py
    config.py
    database.py
    models/
    schemas/
    routers/
    services/
    ml/
    utils/
alembic/
    env.py
    script.py.mako
    versions/
requirements.txt
.env.example
README.md
```
