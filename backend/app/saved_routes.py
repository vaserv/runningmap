"""Saved route API for authenticated users."""

import json
from datetime import datetime
from typing import Optional, List

from fastapi import APIRouter, Depends, Header, HTTPException
from pydantic import BaseModel, Field

from app.auth import extract_token_from_header, verify_token
from app.database import get_db_session, get_saved_route_repository, get_user_repository, SavedRoute


router = APIRouter(prefix="/api/saved-routes", tags=["saved-routes"])


def require_user_id(authorization: Optional[str] = Header(None)) -> int:
    token = extract_token_from_header(authorization)
    if not token:
        raise HTTPException(status_code=401, detail="Missing or invalid authorization header")

    token_data = verify_token(token)
    if not token_data:
        raise HTTPException(status_code=401, detail="Invalid or expired token")

    session = get_db_session()
    try:
        user_repo = get_user_repository(session)
        user = user_repo.get_by_id(token_data.user_id)
        if not user:
            raise HTTPException(status_code=404, detail="User not found")
        if not user.is_active:
            raise HTTPException(status_code=403, detail="User account is inactive")
        return user.id
    finally:
        session.close()


class SavedRouteCreateRequest(BaseModel):
    name: str = Field(min_length=1, max_length=255)
    route_data: dict
    distance_km: float = Field(gt=0)
    route_type: str = Field(min_length=1, max_length=20)


class SavedRouteResponse(BaseModel):
    id: int
    name: str
    route_data: dict
    distance_km: float
    route_type: str
    created_at: datetime


def _to_response(model: SavedRoute) -> SavedRouteResponse:
    return SavedRouteResponse(
        id=model.id,
        name=model.name,
        route_data=json.loads(model.route_data),
        distance_km=float(model.distance_km),
        route_type=model.route_type,
        created_at=model.created_at,
    )


@router.get("", response_model=List[SavedRouteResponse])
async def list_saved_routes(user_id: int = Depends(require_user_id)):
    session = get_db_session()
    try:
        repo = get_saved_route_repository(session)
        routes = repo.list_for_user(user_id)
        return [_to_response(r) for r in routes]
    finally:
        session.close()


@router.post("", response_model=SavedRouteResponse, status_code=201)
async def create_saved_route(payload: SavedRouteCreateRequest, user_id: int = Depends(require_user_id)):
    # Ensure route_data is JSON-serializable
    try:
        route_json = json.dumps(payload.route_data)
    except TypeError:
        raise HTTPException(status_code=400, detail="route_data must be JSON-serializable")

    session = get_db_session()
    try:
        repo = get_saved_route_repository(session)
        saved = repo.create(
            user_id=user_id,
            name=payload.name.strip(),
            route_data=route_json,
            distance_km=float(payload.distance_km),
            route_type=payload.route_type,
        )
        return _to_response(saved)
    finally:
        session.close()


@router.delete("/{route_id}", status_code=204)
async def delete_saved_route(route_id: int, user_id: int = Depends(require_user_id)):
    session = get_db_session()
    try:
        repo = get_saved_route_repository(session)
        ok = repo.delete_for_user(user_id, route_id)
        if not ok:
            raise HTTPException(status_code=404, detail="Saved route not found")
        return None
    finally:
        session.close()

