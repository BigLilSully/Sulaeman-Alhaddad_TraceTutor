from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app import database
from app.routes import attempts, concepts, dashboard, exercises, health, sessions
from app.seed import seed_database

def initialize_database() -> None:
    database.create_tables()
    with database.SessionLocal() as db:
        seed_database(db)


@asynccontextmanager
async def lifespan(app: FastAPI):
    initialize_database()
    yield


app = FastAPI(title="TraceTutor API", version="0.2.0", lifespan=lifespan)

app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:5173",
        "http://127.0.0.1:5173",
        "http://localhost:3000",
        "http://127.0.0.1:3000",
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(health.router)
app.include_router(concepts.router)
app.include_router(exercises.router)
app.include_router(sessions.router)
app.include_router(attempts.router)
app.include_router(dashboard.router)


@app.get("/")
def root():
    return {
        "name": "TraceTutor API",
        "status": "ok",
        "description": "Backend for transparent adaptive Python tracing and debugging practice.",
    }
