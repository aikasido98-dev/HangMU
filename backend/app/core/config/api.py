"""Public configuration for clients (P-F F.5): evaluated flags at ``GET /api/v1/config`` (spec 03
§3.7, HM-API-213) and the app version policy at ``GET /api/v1/app/version-policy`` (10 §10.6,
DEC-062).
"""

from __future__ import annotations

import hashlib
import json
import logging
import re
from typing import Annotated, Literal

from fastapi import APIRouter, Query, Request, Response

from app.core.ratelimit import LimitClass, limit_class_of

from .service import ConfigService

router = APIRouter(prefix="/api/v1")
_log = logging.getLogger("hangmu.config")
APP_VERSION = r"^[0-9]{1,4}(\.[0-9]{1,4}){0,2}([-+][0-9A-Za-z.-]{1,32})?$"
_NUMBERS = re.compile(r"[0-9]+")


def version_key(version: str) -> tuple[int, int, int] | None:
    """``1.4`` → (1, 4, 0); pre-release and build parts are ignored (DEC-062)."""
    if re.fullmatch(APP_VERSION, version) is None:
        return None
    core = re.split(r"[-+]", version, maxsplit=1)[0]
    major, minor, patch = ([int(n) for n in _NUMBERS.findall(core)] + [0, 0])[:3]
    return (major, minor, patch)


@router.get("/config", openapi_extra=limit_class_of(LimitClass.READ))
async def get_config(request: Request) -> Response:
    config: ConfigService = request.app.state.config
    payload = json.dumps(config.client_config(), sort_keys=True, separators=(",", ":"))
    etag = '"' + hashlib.sha256(payload.encode()).hexdigest()[:32] + '"'
    headers = {"ETag": etag, "Cache-Control": "no-cache"}
    if request.headers.get("if-none-match") == etag:
        return Response(status_code=304, headers=headers)
    return Response(payload, media_type="application/json", headers=headers)


@router.get("/app/version-policy", openapi_extra=limit_class_of(LimitClass.READ))
async def version_policy(
    request: Request,
    platform: Annotated[Literal["ios", "android"], Query()],
    app_version: Annotated[str, Query(max_length=48, pattern=APP_VERSION)],
) -> dict[str, object]:
    """NAV-03: an installed version below ``min_supported`` must update before anything else."""
    config: ConfigService = request.app.state.config
    minimum = str(config.value(f"app.min_supported_version.{platform}"))
    latest = str(config.value(f"app.latest_version.{platform}"))
    floor, installed = version_key(minimum), version_key(app_version)
    if floor is None:  # forcing on a bad value would lock everyone out (DEC-062 mục 3)
        _log.error("app.min_supported_version is unreadable", extra={"platform": platform})
    force = floor is not None and installed is not None and installed < floor
    return {"min_supported": minimum, "latest": latest, "force_update": force}
