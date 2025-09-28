from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from app.models.fraudulent_emails import FraudulentEmail, FraudulentEmailRecipient
from app.models.recipients import Recipient
from app.views.fraudulent_emails import FraudulentEmailWithRecipients

async def get_email_with_recipients(email_id, session: AsyncSession) -> FraudulentEmailWithRecipients | None:
    stmt = (
        select(FraudulentEmail, Recipient)
        .join(FraudulentEmailRecipient, FraudulentEmail.email_id == FraudulentEmailRecipient.email_id)
        .join(Recipient, Recipient.recipient_id == FraudulentEmailRecipient.recipient_id)
        .where(FraudulentEmail.email_id == email_id)
    )
    result = await session.execute(stmt)
    rows = result.all()

    if not rows:
        return None

    # El primer elemento es el email, los demás son recipients
    email = rows[0][0]
    recipients = [row[1] for row in rows]

    return FraudulentEmailWithRecipients.model_validate(
        {**email.__dict__, "recipients": recipients}
    )