"""Prompt history and favorites. The routers tree mounts this module at `/api/history`
(`internal` declares no URL segment)."""

import uuid
from datetime import datetime
from typing import Annotated, Any

from fastapi import APIRouter, HTTPException, Query
from pydantic import BaseModel

from api.deps import SessionDep
from db.accessors.prompt import list_prompts, set_favorite
from db.models.prompt import GeneratedPrompt

router = APIRouter()


class PromptRow(BaseModel):
    id: uuid.UUID
    created_at: datetime
    favorite: bool
    fields: dict[str, Any]
    short_prompt: str
    enhanced_prompt: str


class FavoriteRequest(BaseModel):
    favorite: bool


def _row(model: GeneratedPrompt) -> PromptRow:
    return PromptRow(
        id=model.id,
        created_at=model.created_at,
        favorite=model.favorite,
        fields=model.fields,
        short_prompt=model.short_prompt,
        enhanced_prompt=model.enhanced_prompt,
    )


@router.get("", operation_id="history_list", summary="Recent generated prompts, newest first")
async def history(
    session: SessionDep,
    limit: Annotated[int, Query(ge=1, le=100)] = 20,
) -> list[PromptRow]:
    return [_row(row) for row in await list_prompts(session, limit)]


@router.post("/{prompt_id}/favorite", operation_id="history_favorite", summary="Mark or unmark a prompt")
async def favorite(prompt_id: uuid.UUID, request: FavoriteRequest, session: SessionDep) -> PromptRow:
    row = await set_favorite(session, prompt_id, request.favorite)
    if row is None:
        raise HTTPException(status_code=404, detail="prompt not found")
    return _row(row)
