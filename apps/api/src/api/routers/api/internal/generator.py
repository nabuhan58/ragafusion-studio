"""Prompt generation routes. The routers tree mounts this module at `/api/generator`
(`internal` declares no URL segment)."""

import logging

from fastapi import APIRouter, HTTPException

from api.deps import SessionDep
from api.generator import core
from api.generator.schemas import (
    GeneratedFields,
    GenreOption,
    LayerOption,
    OptionsResponse,
    RagaOption,
    RandomizeRequest,
    RandomizeResponse,
    TalaOption,
)
from api.generator.data import (
    BPM_MAX,
    BPM_MIN,
    GENRES,
    KEYS,
    LANGUAGES,
    LAYERS,
    MOODS,
    RAGAS,
    RASAS,
    REGIONS,
    TALAS,
)
from db.accessors.prompt import create_prompt

logger = logging.getLogger(__name__)

# The routers tree mounts this module at `/api/generator` (`internal` declares no URL segment).
router = APIRouter()


@router.get("/options", operation_id="generator_options", summary="Every field's curated options")
def options() -> OptionsResponse:
    return OptionsResponse(
        languages=list(LANGUAGES),
        ragas=[RagaOption(**vars(raga)) for raga in RAGAS],
        talas=[TalaOption(**vars(tala)) for tala in TALAS],
        genres=[GenreOption(**vars(genre)) for genre in GENRES],
        regions=list(REGIONS),
        moods=list(MOODS),
        rasas=list(RASAS),
        keys=list(KEYS),
        layers={
            layer: LayerOption(traditional=list(traditional), electronic=list(electronic))
            for layer, (traditional, electronic) in LAYERS.items()
        },
        bpm_min=BPM_MIN,
        bpm_max=BPM_MAX,
    )


@router.post("/randomize", operation_id="generator_randomize", summary="Randomize every unlocked field")
async def randomize(request: RandomizeRequest, session: SessionDep) -> RandomizeResponse:
    try:
        result = core.generate(request.locks)
    except core.LockError as error:
        raise HTTPException(status_code=422, detail=str(error)) from error
    history_id = None
    try:
        row = await create_prompt(
            session,
            fields=result.fields,
            short_prompt=result.short_prompt,
            enhanced_prompt=result.enhanced_prompt,
        )
        history_id = str(row.id)
    except Exception:
        # Generation is the core feature; the history database is best-effort.
        logger.warning("generated prompt was not saved to history (database unavailable)", exc_info=True)
    return RandomizeResponse(
        fields=GeneratedFields(**result.fields),
        short_prompt=result.short_prompt,
        enhanced_prompt=result.enhanced_prompt,
        history_id=history_id,
    )
