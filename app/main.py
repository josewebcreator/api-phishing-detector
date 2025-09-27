from fastapi import FastAPI
from app.routers import health

app = FastAPI(title="PhishGuard API")

# routers
app.include_router(health.router)