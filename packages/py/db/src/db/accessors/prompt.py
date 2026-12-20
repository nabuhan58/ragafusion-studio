"""Queries against the generated_prompts table; the only place its ORM queries live."""

import uuid
from typing import Any

from sqlalchemy.ext.asyncio import AsyncSession
from sqlmodel import select

from db.models.prompt import GeneratedPrompt


async def create_prompt(
    session: AsyncSession,
    *,
    fields: dict[str, Any],
    short_prompt: str,
    enhanced_prompt: str,
) -> GeneratedPrompt:
    row = GeneratedPrompt(fields=fields, short_prompt=short_prompt, enhanced_prompt=enhanced_prompt)
    session.add(row)
    await session.commit()
    # created_at carries a server default, so load it back before the row is serialized.
    await session.refresh(row)
    return row


async def list_prompts(session: AsyncSession, limit: int) -> list[GeneratedPrompt]:
    result = await session.execute(
        select(GeneratedPrompt).order_by(GeneratedPrompt.created_at.desc()).limit(limit)
    )
    return list(result.scalars().all())


async def set_favorite(session: AsyncSession, prompt_id: uuid.UUID, favorite: bool) -> GeneratedPrompt | None:
    row = await session.get(GeneratedPrompt, prompt_id)
    if row is None:
        return None
    row.favorite = favorite
    await session.commit()
    return row
