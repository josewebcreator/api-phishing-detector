from fastapi import FastAPI
from app.routers import users, recipients, fraudulent_emails, fraudulent_emails_recipients, auth, emails_html
from app.core.middleware import AuthMiddleware

app = FastAPI(title="PhishGuard API")

# Middleware
app.add_middleware(AuthMiddleware)

# Routers
app.include_router(auth.router)
app.include_router(users.router)
app.include_router(recipients.router)
app.include_router(fraudulent_emails.router)
app.include_router(fraudulent_emails_recipients.router)
app.include_router(emails_html.router)