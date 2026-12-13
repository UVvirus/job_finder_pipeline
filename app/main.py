from fastapi import FastAPI

from app.routes import cron, dashboard

app = FastAPI(title="Job Finder")

app.include_router(dashboard.router)
app.include_router(cron.router)
