from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from app.models.fraudulent_emails import FraudulentEmailRecipient, FraudulentEmail
from app.views.fraudulent_emails_recipients import (
    FraudulentEmailRecipientCreate,
    FraudulentEmailRecipientRead,
)


async def link_email_recipient(
    data: FraudulentEmailRecipientCreate, session: AsyncSession
) -> FraudulentEmailRecipientRead:
    link = FraudulentEmailRecipient(
        email_id=data.email_id,
        recipient_id=data.recipient_id,
    )
    session.add(link)
    await session.commit()
    await session.refresh(link)
    return FraudulentEmailRecipientRead.model_validate(link)

async def list_links(session: AsyncSession) -> list[FraudulentEmailRecipientRead]:
    result = await session.execute(select(FraudulentEmailRecipient))
    links = result.scalars().all()
    return [FraudulentEmailRecipientRead.model_validate(l) for l in links]


