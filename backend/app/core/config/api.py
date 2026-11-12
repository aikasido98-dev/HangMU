"""GET /api/v1/config: evaluated flags for clients, public (spec 03 §3.7, P-F F.5, HM-API-213)."""

from __future__ import annotations

import hashlib
import json

from fastapi import APIRouter, Request, Response

from app.core.ratelimit import LimitClass, limit_class_of

from .service import ConfigService

router = APIRouter(prefix="/api/v1")


@router.get("/config", openapi_extra=limit_class_of(LimitClass.READ))
async def get_config(request: Request) -> Response:
    config: ConfigService = request.app.state.config
    payload = json.dumps(config.client_config(), sort_keys=True, separators=(",", ":"))
    etag = '"' + hashlib.sha256(payload.encode()).hexdigest()[:32] + '"'
    headers = {"ETag": etag, "Cache-Control": "no-cache"}
    if request.headers.get("if-none-match") == etag:
        return Response(status_code=304, headers=headers)
    return Response(payload, media_type="application/json", headers=headers)
