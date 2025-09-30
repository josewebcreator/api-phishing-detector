from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from app.models.fraudulent_emails import FraudulentEmail, FraudulentEmailRecipient
from app.models.recipients import Recipient
from app.views.fraudulent_emails import FraudulentEmailRead, FraudulentEmailWithRecipients
from app.views.recipients import RecipientRead


async def create_email_from_ai(
    html_body: str,
    is_phishing: bool,
    score: float,
    reason: str,
    session: AsyncSession,
    *,
    subject: str | None = None,
    sender_email: str | None = None,
    message_id: str | None = None,
) -> FraudulentEmailRead:
    """
    Crea un registro de correo fraudulento a partir de la clasificación de IA.
    Recibe opcionalmente subject, sender_email y message_id para no guardar "unknown".
    """
    new_email = FraudulentEmail(
        subject=subject or "Clasificado por IA",
        sender_email=(sender_email or "unknown@mail.com").strip(),
        message_id=message_id,
        body=html_body,
        phishing_score=score,
        is_phishing=is_phishing
    )
    session.add(new_email)
    await session.commit()
    await session.refresh(new_email)

    return FraudulentEmailRead.model_validate(new_email)


async def get_email_with_recipients(
    email_id, session: AsyncSession
) -> FraudulentEmailWithRecipients | None:
    # Traemos el correo
    result = await session.execute(
        select(FraudulentEmail).where(FraudulentEmail.email_id == email_id)
    )
    email = result.scalars().first()
    if not email:
        return None

    # Traemos los recipients asociados
    result = await session.execute(
        select(Recipient)
        .join(
            FraudulentEmailRecipient,
            Recipient.recipient_id == FraudulentEmailRecipient.recipient_id,
        )
        .where(FraudulentEmailRecipient.email_id == email_id)
    )
    recipients = result.scalars().all()

    # Convertimos a esquemas Pydantic
    recipient_schemas = [RecipientRead.model_validate(r) for r in recipients]

    # Construimos el esquema de salida
    return FraudulentEmailWithRecipients(
        email_id=email.email_id,
        message_id=email.message_id,
        subject=email.subject,
        sender_email=email.sender_email,
        body=email.body,
        phishing_score=email.phishing_score,
        is_phishing=email.is_phishing,
        detected_at=email.detected_at,
        recipients=recipient_schemas,
    )


async def create_email_with_recipients(
    html_body: str,
    is_phishing: bool,
    score: float,
    reason: str,
    recipients: list[dict],
    session: AsyncSession,
    *,
    subject: str | None = None,
    sender_email: str | None = None,
    message_id: str | None = None,
) -> FraudulentEmailRead:
    """
    Crea un correo fraudulento y sus destinatarios asociados (M:M).
    Acepta opcionalmente subject, sender_email y message_id.
    """
    # 1. Crear el correo con los valores reales si se pasaron
    new_email = FraudulentEmail(
        subject=subject or "Clasificado por IA",
        sender_email=(sender_email or "unknown@mail.com").strip(),
        message_id=message_id,
        body=html_body,
        phishing_score=score,
        is_phishing=is_phishing
    )
    session.add(new_email)
    await session.flush()  # obtenemos el email_id antes de commit

    # 2. Procesar recipients
    for r in recipients:
        email_address = (r.get("email") or "").strip().lower()
        if not email_address:
            continue

        is_internal = r.get("is_internal", False)

        # Buscar si ya existe
        result = await session.execute(
            select(Recipient).where(Recipient.email_address == email_address)
        )
        recipient = result.scalars().first()

        # Si no existe, lo creamos
        if not recipient:
            recipient = Recipient(
                email_address=email_address,
                is_internal=is_internal
            )
            session.add(recipient)
            await session.flush()

        # Crear relación en FraudulentEmailRecipient
        link = FraudulentEmailRecipient(
            email_id=new_email.email_id,
            recipient_id=recipient.recipient_id
        )
        session.add(link)

    # 3. Guardar todo
    await session.commit()
    await session.refresh(new_email)

    return FraudulentEmailRead.model_validate(new_email)