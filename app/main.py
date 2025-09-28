from fastapi import FastAPI
from app.routers import health, users, recipients

app = FastAPI(title="PhishGuard API")

# routers
app.include_router(health.router)
app.include_router(users.router)
app.include_router(recipients.router)
