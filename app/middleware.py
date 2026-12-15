from starlette.middleware.base import BaseHTTPMiddleware
from starlette.requests import Request
from starlette.responses import RedirectResponse

from app.config import settings
from app.deps import SESSION_COOKIE_NAME, verify_session_cookie

EXEMPT_PATHS = {"/login"}
EXEMPT_PREFIXES = ("/api/cron",)


class AuthMiddleware(BaseHTTPMiddleware):
    """Gate every route except /login and the cron endpoint behind a shared
    secret, since this dashboard shows personal job-search activity and
    tailored resumes with contact info. No-op if APP_SHARED_SECRET isn't
    configured (local dev convenience, same pattern as the cron secret).
    """

    async def dispatch(self, request: Request, call_next):
        if not settings.app_shared_secret:
            return await call_next(request)

        if request.url.path in EXEMPT_PATHS or request.url.path.startswith(EXEMPT_PREFIXES):
            return await call_next(request)

        cookie = request.cookies.get(SESSION_COOKIE_NAME)
        if verify_session_cookie(cookie):
            return await call_next(request)

        return RedirectResponse(url="/login")
