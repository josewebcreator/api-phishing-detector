from fastapi import FastAPI
from app.routers import health, users, recipients, fraudulent_emails, fraudulent_emails_recipients

app = FastAPI(title="PhishGuard API")

# routers
app.include_router(health.router)
app.include_router(users.router)
app.include_router(recipients.router)
app.include_router(fraudulent_emails.router)
app.include_router(fraudulent_emails_recipients.router)

