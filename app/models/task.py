import uuid
from sqlalchemy import String, Text, DateTime, func, Boolean
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import Mapped, mapped_column
from app.core.db import Base

class Task(Base):
    __tablename__ = "tasks"

    id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)

    lead_id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), nullable=False, index=True)

    task_type: Mapped[str] = mapped_column(String, nullable=False)  # call, follow_up, inspection, send_matches
    status: Mapped[str] = mapped_column(String, nullable=False, default="open")  # open, done, cancelled

    due_at: Mapped[str | None] = mapped_column(DateTime(timezone=True), nullable=True)
    note: Mapped[str | None] = mapped_column(Text, nullable=True)

    created_at: Mapped[str] = mapped_column(DateTime(timezone=True), server_default=func.now())
    replied: Mapped[bool | None] = mapped_column(Boolean, nullable=True)
    inspection_booked: Mapped[bool | None] = mapped_column(Boolean, nullable=True)
    offer_made: Mapped[bool | None] = mapped_column(Boolean, nullable=True)
    won: Mapped[bool | None] = mapped_column(Boolean, nullable=True)

    completed_at: Mapped[str | None] = mapped_column(DateTime(timezone=True), nullable=True)
    outcome_note: Mapped[str | None] = mapped_column(Text, nullable=True)

