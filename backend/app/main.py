from fastapi import FastAPI
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel
from pathlib import Path

# Import all models to ensure relationships are registered
from app.models.users import Users
from app.models.pools import Pools
from app.models.pool_memberships import PoolMemberships
from app.models.pool_picks import PoolPicks
from app.models.pool_leaderboards import PoolLeaderboards
from app.models.tournaments import Tournaments
from app.models.schedules import Schedules
from app.models.earnings import Earnings
from app.models.player import Players
from app.models.tournament_leaderboard import TournamentLeaderboard

from app.routes.auth import auth_router
from app.routes.account import account_router

app = FastAPI()
frontend_dir = Path(__file__).resolve().parents[2] / "frontend"
app.mount("/assets", StaticFiles(directory=frontend_dir), name="assets")

app.include_router(auth_router)
app.include_router(account_router, prefix="/api")


@app.get("/login", response_class=FileResponse, include_in_schema=False)
def login_page() -> FileResponse:
    return FileResponse(frontend_dir / "login.html")


@app.get("/account", response_class=FileResponse, include_in_schema=False)
def account_page() -> FileResponse:
    return FileResponse(frontend_dir / "account.html")

@app.get("/")
def read_root():
    return {"Hello": "World"}


@app.get("/health")
def health() -> dict[str, str]:
    """Liveness probe for deployment validation; deliberately does not touch the database."""
    return {"status": "ok"}