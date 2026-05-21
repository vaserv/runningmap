from pathlib import Path

from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles

from app.database import init_db
from app.routes import router as auth_router
from app.saved_routes import router as saved_routes_router

app = FastAPI(title="Running Planner")

# Initialize database
init_db()

# Include auth routes BEFORE mounting static files
app.include_router(auth_router)
app.include_router(saved_routes_router)

# Health check endpoint
@app.get("/api/health")
async def health_check():
    return {"status": "healthy"}

# Mount static files last (catch-all)
static_dir = Path(__file__).parent / "static"
app.mount("/", StaticFiles(directory=static_dir, html=True), name="static")
