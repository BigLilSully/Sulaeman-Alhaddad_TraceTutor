# TraceTutor

TraceTutor is a locally runnable adaptive Python-practice prototype for adult beginners. It uses a React/TypeScript frontend, FastAPI backend, SQLite persistence, 24 curated exercises, progressive hints, and transparent session-based estimates and recommendations.

The estimates are simple practice heuristics, not validated measurements of knowledge.

## Requirements

- Python 3.11 or 3.12
- Node.js 18 or newer with npm
- A current browser

## Windows quick start

1. Double-click `start_backend.bat`.
2. Double-click `start_frontend.bat` in a second window.
3. Open `http://127.0.0.1:5173/`.

The launchers install dependencies on first run. Keep both windows open while using the application.

## Manual setup

Backend:

```powershell
cd backend
sudo python -m venv .venv
pip install -r requirements.txt
uvicorn app.main:app --host 127.0.0.1 --port 8000
```

Frontend, in a second terminal:

```powershell
cd frontend
npm install
npm run dev -- --host 127.0.0.1 --port 5173
```

On macOS/Linux, use `python3`, `.venv/bin/python`, and the same npm commands.

## Test and build

```powershell
cd backend
pytest -v
```

```powershell
cd frontend
npm run build
```

The item bank is implemented in `backend/app/seed.py`. The local SQLite database is created and seeded when the backend starts.

