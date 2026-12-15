from fastapi import FastAPI

from app.middleware import AuthMiddleware
from app.routes import auth, cron, dashboard

app = FastAPI(title="Job Finder")

app.add_middleware(AuthMiddleware)

app.include_router(auth.router)
app.include_router(dashboard.router)
app.include_router(cron.router)
