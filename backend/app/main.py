import os
from pathlib import Path

from fastapi import FastAPI, Response
from fastapi.staticfiles import StaticFiles

app = FastAPI(title="Running Planner")

@app.get("/api/health")
async def health_check():
    return {"status": "healthy"}


@app.get("/api/providers")
async def provider_config(response: Response):
    response.headers["Cache-Control"] = "no-store"
    return {
        "geocoding_base_url": os.getenv(
            "GEOCODING_BASE_URL", "https://nominatim.openstreetmap.org"
        ).rstrip("/"),
        "routing_base_url": os.getenv(
            "ROUTING_BASE_URL", "https://router.project-osrm.org/route/v1/foot"
        ).rstrip("/"),
    }


static_dir = Path(__file__).parent / "static"
app.mount("/", StaticFiles(directory=static_dir, html=True), name="static")
