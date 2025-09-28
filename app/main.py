from fastapi import FastAPI
from app.routers import health, users

app = FastAPI(title="PhishGuard API")

# routers
app.include_router(health.router)
app.include_router(users.router)
