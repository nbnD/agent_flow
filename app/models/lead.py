import uuid
from sqlalchemy import String, Text, Integer, DateTime, func
from sqlalchemy.dialects.postgresql import UUID, ARRAY, JSONB
from sqlalchemy.orm import Mapped, mapped_column
from app.core.db import Base

class Lead(Base):
    __tablename__ = "leads"

    id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)

    lead_type: Mapped[str] = mapped_column(String, nullable=False)  # buyer/seller
    full_name: Mapped[str] = mapped_column(String, nullable=False)
    phone: Mapped[str | None] = mapped_column(String, nullable=True)
    email: Mapped[str | None] = mapped_column(String, nullable=True)

    stage: Mapped[str] = mapped_column(String, nullable=False, default="new")
    score: Mapped[str | None] = mapped_column(String, nullable=True)

    timeline: Mapped[str | None] = mapped_column(String, nullable=True)
    finance_status: Mapped[str | None] = mapped_column(String, nullable=True)
    budget_min: Mapped[int | None] = mapped_column(Integer, nullable=True)
    budget_max: Mapped[int | None] = mapped_column(Integer, nullable=True)
    suburbs: Mapped[list[str] | None] = mapped_column(ARRAY(String), nullable=True)

    notes: Mapped[str | None] = mapped_column(Text, nullable=True)
    summary: Mapped[str | None] = mapped_column(Text, nullable=True)
    next_action: Mapped[str | None] = mapped_column(Text, nullable=True)

    created_at: Mapped[str] = mapped_column(DateTime(timezone=True), server_default=func.now())
    updated_at: Mapped[str] = mapped_column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now())
    buyer_answers: Mapped[dict | None] = mapped_column(JSONB, nullable=True)
