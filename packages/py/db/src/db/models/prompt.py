"""The app-owned generated-prompts history table.

Dropped into ``db/models`` so the loader registers it on ``SQLModel.metadata`` for Alembic,
exactly like a capability-owned table. The migration is the app's own ``db:revision`` branch
(a hex id naming no capability branch).
"""

import uuid
from datetime import datetime
from typing import Any

from sqlalchemy import JSON, Column, DateTime, Text, func
from sqlmodel import Field, SQLModel


class GeneratedPrompt(SQLModel, table=True):
    __tablename__ = "generated_prompts"

    id: uuid.UUID = Field(primary_key=True, default_factory=uuid.uuid4)
    created_at: datetime = Field(
        sa_column=Column(DateTime(timezone=True), server_default=func.now(), nullable=False)
    )
    favorite: bool = Field(default=False, nullable=False)
    fields: dict[str, Any] = Field(sa_column=Column(JSON, nullable=False))
    short_prompt: str = Field(sa_column=Column(Text, nullable=False))
    enhanced_prompt: str = Field(sa_column=Column(Text, nullable=False))
