#!/usr/bin/env python3
"""
Greenline Full-Stack Application Launcher
Single-command startup for Greenline Carbon Analytics & Smart Logistics Platform.
"""

import os
import sys
from pathlib import Path

# Paths
ROOT_DIR = Path(__file__).resolve().parent
BACKEND_DIR = ROOT_DIR / "greenline-backend"
VENV_PYTHON = BACKEND_DIR / ".venv" / "bin" / "python"

# Re-exec with virtualenv python if needed
if VENV_PYTHON.exists() and sys.executable != str(VENV_PYTHON):
    os.execv(str(VENV_PYTHON), [str(VENV_PYTHON), str(Path(__file__).resolve())] + sys.argv[1:])

# Ensure backend directory is on sys.path
sys.path.insert(0, str(BACKEND_DIR))

try:
    import uvicorn
    from app.database import init_db
    from app.config import settings
except ImportError as exc:
    print(f"[-] Dependency error: {exc}")
    print(f"[-] Please install requirements: pip install -r greenline-backend/requirements.txt")
    sys.exit(1)


def main():
    print("\n" + "=" * 68)
    print("  🌿 GREENLINE — Carbon Analytics & Smart Logistics Platform")
    print("=" * 68)
    print("  • Environment   : Production-Ready Local Full-Stack")
    print("  • Web UI        : http://localhost:8000/")
    print("  • API Docs      : http://localhost:8000/docs")
    print("  • Health Check  : http://localhost:8000/health")
    print("  • Demo Accounts :")
    print("      - Admin    : admin@greenline.app      (Password: greenline)")
    print("      - Customer : customer@greenline.app   (Password: greenline)")
    print("      - Driver   : driver-042@greenline.app (Password: greenline)")
    print("=" * 68 + "\n")

    # Initialize DB tables & seed demo records
    print("[*] Initializing Greenline spatial database & seeding demo records...")
    init_db()
    print("[✓] Database is ready!\n")

    print("[*] Starting ASGI web server at http://0.0.0.0:8000 ...\n")
    uvicorn.run(
        "app.main:app",
        host="0.0.0.0",
        port=8000,
        reload=True,
        app_dir=str(BACKEND_DIR),
    )


if __name__ == "__main__":
    main()
