import time

import httpx

from app.config import settings

BASE_URL = "https://jobsinblr.in"

_last_request_at: float = 0.0


def _throttle() -> None:
    global _last_request_at
    elapsed = time.monotonic() - _last_request_at
    wait = settings.scraper_request_delay_seconds - elapsed
    if wait > 0:
        time.sleep(wait)
    _last_request_at = time.monotonic()


def get(path: str, raise_on_error: bool = True) -> httpx.Response:
    """Fetch a public page or API endpoint on jobsinblr.in.

    Note: /api/ is disallowed in robots.txt for bots in general, but is used
    here deliberately (confirmed with the user) because it's the only source
    for real employer apply links and career-site URLs. Still rate-limited
    and identified with a descriptive User-Agent like any other request here.
    """
    url = path if path.startswith("http") else f"{BASE_URL}{path}"
    _throttle()
    response = httpx.get(
        url,
        headers={"User-Agent": settings.scraper_user_agent},
        timeout=15.0,
        follow_redirects=True,
    )
    if raise_on_error and response.status_code not in (404, 410):
        response.raise_for_status()
    return response
