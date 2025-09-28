from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from app.models.recipients import Recipient
from app.views.recipients import RecipientCreate, RecipientRead

async def create_recipient(data: RecipientCreate, session: AsyncSession) -> RecipientRead:
    new_recipient = Recipient(email_address=data.email_address, is_internal=data.is_internal)
    session.add(new_recipient)
    await session.commit()
    await session.refresh(new_recipient)
    return RecipientRead.model_validate(new_recipient)

async def list_recipients(session: AsyncSession) -> list[RecipientRead]:
    result = await session.execute(select(Recipient))
    recipients = result.scalars().all()
    return [RecipientRead.model_validate(r) for r in recipients]