from fastapi import APIRouter, Form, Request
from fastapi.templating import Jinja2Templates
from fastapi.responses import RedirectResponse

from app.config import settings
from app.deps import SESSION_COOKIE_NAME, create_session_cookie_value

router = APIRouter()
templates = Jinja2Templates(directory="app/templates")


@router.get("/login")
def login_form(request: Request, error: int = 0):
    return templates.TemplateResponse(request, "login.html", {"error": bool(error)})


@router.post("/login")
def login_submit(password: str = Form(...)):
    if password != settings.app_shared_secret:
        return RedirectResponse(url="/login?error=1", status_code=303)

    response = RedirectResponse(url="/", status_code=303)
    response.set_cookie(
        SESSION_COOKIE_NAME,
        create_session_cookie_value(),
        httponly=True,
        secure=True,
        samesite="lax",
        max_age=60 * 60 * 24 * 30,
    )
    return response


@router.post("/logout")
def logout():
    response = RedirectResponse(url="/login", status_code=303)
    response.delete_cookie(SESSION_COOKIE_NAME)
    return response
