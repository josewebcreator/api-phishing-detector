import uuid
from sqlalchemy import String, Text, Boolean, TIMESTAMP, Numeric, ForeignKey, text, UniqueConstraint
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship
from app.models.base import Base

class FraudulentEmail(Base):
    __tablename__ = "fraudulent_emails"

    email_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        primary_key=True,
        server_default=text("uuid_generate_v4()")
    )
    message_id: Mapped[str | None] = mapped_column(String(255), unique=True)
    subject: Mapped[str] = mapped_column(Text, nullable=False)
    sender_email: Mapped[str] = mapped_column(String(255), nullable=False)
    body: Mapped[str | None] = mapped_column(Text)
    phishing_score: Mapped[float | None] = mapped_column(Numeric(5, 2))
    is_phishing: Mapped[bool] = mapped_column(Boolean, default=True)
    detected_at: Mapped[str] = mapped_column(TIMESTAMP(timezone=True), server_default=text("CURRENT_TIMESTAMP"))

    recipients: Mapped[list["FraudulentEmailRecipient"]] = relationship(back_populates="fraudulent_email")

class FraudulentEmailRecipient(Base):
    __tablename__ = "fraudulent_email_recipients"
    __table_args__ = (UniqueConstraint("email_id", "recipient_id", name="uq_email_recipient"),)

    id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        primary_key=True,
        server_default=text("uuid_generate_v4()")
    )
    email_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("fraudulent_emails.email_id", ondelete="CASCADE"),
        nullable=False
    )
    recipient_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("recipients.recipient_id", ondelete="CASCADE"),
        nullable=False
    )
    delivered_at: Mapped[str] = mapped_column(TIMESTAMP(timezone=True), server_default=text("CURRENT_TIMESTAMP"))

    fraudulent_email: Mapped["FraudulentEmail"] = relationship(back_populates="recipients")