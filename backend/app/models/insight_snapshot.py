import uuid
from datetime import datetime, timezone
from sqlalchemy import Column, String, DateTime, ForeignKey
import os
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.types import JSON as SQLiteJSON
try:
    if os.getenv("DATABASE_URL", "").startswith("sqlite"):
        raise ImportError
    from sqlalchemy.dialects.postgresql import JSONB
except ImportError:
    JSONB = SQLiteJSON  # type: ignore
from sqlalchemy.orm import relationship
from app.database import Base


class InsightSnapshot(Base):
    __tablename__ = "insight_snapshots"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    user_id = Column(UUID(as_uuid=True), ForeignKey("users.id"), nullable=False, index=True)
    month_year = Column(String, nullable=False)
    insights = Column(JSONB, default=list)
    computed_at = Column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc))
    created_at = Column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc))
    updated_at = Column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc), onupdate=lambda: datetime.now(timezone.utc))

    user = relationship("User", back_populates="insight_snapshots")
