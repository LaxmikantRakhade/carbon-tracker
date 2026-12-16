# 🌿 Greenline — Carbon Analytics & Smart Logistics Platform

> **Full-Stack Enterprise Web Application** merging real-time carbon tracking, spatial route optimization (A* algorithm), machine learning traffic prediction (XGBoost), fleet management, and interactive multi-role dashboards (Admin, Customer, Dispatch Driver).

🔗 **Live demo (team deployment):** https://greenline-nagpur-portal-1.onrender.com
*The deployed version is our final year team project, [Greenline Nagpur Portal](https://github.com/SonalShukla-projects/Greenline-Nagpur-Portal). Hosted on Render's free tier, so the first load can take up to a minute.*

---

## 🚀 Quick Start (Single Command)

Launch the entire unified application with one command:

```bash
python3 run.py
```
*or on macOS / Linux:*
```bash
./start.sh
```

The application automatically initializes the database, seeds default accounts and logistics records, and serves both the frontend UI and REST APIs at **http://localhost:8000/**.

---

## 🔑 Demo Access Credentials

All demo roles are pre-seeded and ready to explore:

| Portal Role | Email | Password | Key Capabilities |
| :--- | :--- | :--- | :--- |
| **Admin** | `admin@greenline.app` | `greenline` | Full carbon cockpit, live fleet inventory, orders dispatch, ML traffic engine, What-If simulator, demo DB reset |
| **Customer** | `customer@greenline.app` | `greenline` | Personal carbon abatement tracking, green delivery booking, eco-rewards bank |
| **Dispatch Driver** | `driver-042@greenline.app` | `greenline` | Live navigation map, route optimization selector, status updater, eco-bonus tracking |

---

## 🛠️ Architecture & Tech Stack

### **Frontend**
- **Architecture**: Single-Page Application (SPA) with responsive Dark/Light themes.
- **Maps**: **Leaflet.js** with theme-adaptive CartoDB Voyager / Dark Matter tiles and real polyline route rendering from backend coordinates.
- **REST Client**: Embedded async client with JWT token management, automatic authentication, and responsive toast alerts.
- **Design**: Vanilla CSS with custom HSL tokens, glassmorphism, Google Fonts (`Inter` & `Outfit`), and SVG role animations.

### **Backend & AI/ML**
- **Framework**: **FastAPI** (Python 3.12+) with Uvicorn ASGI server.
- **Database**: **SQLAlchemy 2.0** ORM supporting SQLite (zero-config local default) and PostgreSQL/PostGIS.
- **Spatial Routing**: **NetworkX A*** graph search optimizing multi-node logistics corridors with speed, grade, and traffic multipliers.
- **Traffic Prediction**: **XGBoost Regressor** trained on temporal, distance, and environmental data for real-time congestion and duration estimation.
- **Carbon Accounting**: Exact formula models factoring vehicle emission factors, cargo weight mass, engine deterioration, and idle time penalties.

---

## 📍 API Reference & Documentation

Interactive Swagger API documentation is available at **[http://localhost:8000/docs](http://localhost:8000/docs)**.

### Key API Endpoints
- `POST /api/v1/auth/login-json` — JSON authentication returning JWT bearer token
- `GET /api/v1/auth/me` — Authenticated user profile
- `GET /api/v1/dashboard/summary` — Role-scoped KPIs and carbon metrics
- `GET /api/v1/orders` & `POST /api/v1/orders` — Orders management and booking
- `PATCH /api/v1/orders/{id}` — Order status updates (`in_transit`, `delivered`, etc.)
- `GET /api/v1/vehicles` & `POST /api/v1/vehicles` — Fleet inventory management
- `POST /api/v1/routes/optimize` — A* graph route optimization across Bangalore corridors
- `POST /api/v1/traffic/predict` — ML traffic delay prediction
- `POST /api/v1/carbon/calculate` — Carbon emission and baseline savings calculation
- `POST /api/v1/dashboard/reset-demo` — Reset demo database to initial state

---

## 🧪 Automated Testing

Run the automated test suite covering all API endpoints:

```bash
cd greenline-backend
./.venv/bin/pytest -v
```

---

## 📁 Repository Structure

```text
carbon-tracker/
├── run.py                 # Single-command full-stack launcher
├── start.sh               # Bash launcher script
├── README.md              # Project documentation
├── greenline-frontend/    # Frontend web application
│   └── index.html         # Rich interactive UI with Leaflet maps & API client
└── greenline-backend/     # FastAPI backend & ML engine
    ├── app/
    │   ├── main.py        # ASGI application & static serving
    │   ├── config.py      # App settings & CORS configuration
    │   ├── database.py    # DB engine, session & demo seeder
    │   ├── models/        # SQLAlchemy database models
    │   ├── schemas/       # Pydantic validation schemas
    │   ├── routers/       # FastAPI route controllers
    │   ├── services/      # Routing & carbon calculation logic
    │   ├── ml/            # XGBoost traffic prediction model
    │   └── utils/         # Auth, JWT, dependencies
    ├── tests/             # Pytest automated test suite
    ├── static/            # Synced static web assets
    └── requirements.txt   # Python dependencies
```
