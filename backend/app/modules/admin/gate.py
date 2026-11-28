"""The gate of every ``/api/v1/admin`` route (spec 19 S3, 19.6; DEC-067 item 3, v2 item 15).

Before anything else runs (reading the body, the app version check, the rate limiter), a request
must carry the BFF's key and come from inside ``adm.network.allowlist``. Otherwise it gets the
router's own 404, the answer a path that does not exist gets, headers included: nothing tells an
outsider that the portal is there.

Past the gate, the rate limit of the class ``adm`` (``ratelimit.admin.per_minute``) counts each
staff member once their session is known (19.6: "mỗi nhân sự"), and before a session the browser the
BFF names in ``X-Hm-Client-Id`` together with its address, as P-F F.4 counts an app before login.
"""

from __future__ import annotations

from collections.abc import Callable, Coroutine
from datetime import timedelta
from typing import Any

from fastapi import Request, Response
from fastapi.routing import APIRoute
from starlette.exceptions import HTTPException as StarletteHTTPException

from app.core.ratelimit import STATE_KEY, Bucket, LimitClass, RateLimiter, Rule

from .staff import StaffGuard

ADMIN_RULE = Rule("ratelimit.admin.per_minute", timedelta(minutes=1))


async def _count(request: Request, guard: StaffGuard) -> None:
    limiter: RateLimiter | None = request.app.state.rate_limiter
    if limiter is None:
        return
    bucket = Bucket(ADMIN_RULE, await guard.subject(request))
    decision = await limiter.check(LimitClass.ADMIN, [bucket])
    if decision is not None:
        setattr(request.state, STATE_KEY, decision)


class AdminRoute(APIRoute):
    """``APIRouter(route_class=AdminRoute)`` for every router under ``/api/v1/admin``."""

    def get_route_handler(self) -> Callable[[Request], Coroutine[Any, Any, Response]]:
        handler = super().get_route_handler()

        async def gated(request: Request) -> Response:
            guard: StaffGuard | None = getattr(request.app.state, "staff_guard", None)
            if guard is None or not guard.admit(request):
                raise StarletteHTTPException(status_code=404)
            await _count(request, guard)
            return await handler(request)

        return gated
