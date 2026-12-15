from itsdangerous import BadSignature, SignatureExpired, URLSafeTimedSerializer

from app.config import settings

SESSION_COOKIE_NAME = "session"
SESSION_MAX_AGE_SECONDS = 60 * 60 * 24 * 30  # 30 days


def _serializer() -> URLSafeTimedSerializer:
    return URLSafeTimedSerializer(settings.app_shared_secret, salt="job-finder-session")


def create_session_cookie_value() -> str:
    return _serializer().dumps({"authenticated": True})


def verify_session_cookie(value: str | None) -> bool:
    if not value:
        return False
    try:
        _serializer().loads(value, max_age=SESSION_MAX_AGE_SECONDS)
        return True
    except (BadSignature, SignatureExpired):
        return False
