"""Prompt generation: randomize every unlocked field and assemble the prompt strings.

Pure functions over the curated data in ``data.py`` — no model call, no I/O — so every rule
is unit-testable. A lock is a field name mapped to the value the user froze; locked fields
keep their value, every other field is randomized. BPM is drawn from the final genre's
tempo range unless the user locked it.
"""

import random
from dataclasses import dataclass
from typing import Any

from .data import (
    BPM_MAX,
    BPM_MIN,
    GENRES,
    KEYS,
    LANGUAGES,
    LAYERS,
    MOOD_NAMES,
    MOODS,
    RAGAS,
    RASAS,
    REGION_NAMES,
    REGIONS,
    TALAS,
    TEXT,
    LANGUAGE_NAMES,
    Raga,
    Tala,
)

FIELD_NAMES = (
    "language",
    "raga",
    "tala",
    "bpm",
    "key",
    "region",
    "genre",
    "mood",
    "rasa",
    "rhythm",
    "lead",
    "bed",
)

_RAGA_BY_NAME = {raga.name: raga for raga in RAGAS}
_TALA_BY_NAME = {tala.name: tala for tala in TALAS}
_GENRE_BY_NAME = {genre.name: genre for genre in GENRES}


class LockError(ValueError):
    """A locked value is not a known field or not a valid value for that field."""


@dataclass(frozen=True)
class GeneratedResult:
    fields: dict[str, str | int]
    short_prompt: str
    enhanced_prompt: str


def validate_locks(locks: dict[str, Any]) -> dict[str, str | int]:
    """Check every locked field name and value; raise LockError on the first problem."""
    validated: dict[str, str | int] = {}
    for field, value in locks.items():
        if field not in FIELD_NAMES:
            raise LockError(f"unknown field: {field}")
        if field == "bpm":
            if isinstance(value, bool) or not isinstance(value, int) or not BPM_MIN <= value <= BPM_MAX:
                raise LockError(f"bpm must be an integer between {BPM_MIN} and {BPM_MAX}")
            validated[field] = value
            continue
        if not isinstance(value, str) or not value:
            raise LockError(f"{field} must be a non-empty string")
        choices: tuple[str, ...] | None = {
            "language": LANGUAGES,
            "raga": tuple(_RAGA_BY_NAME),
            "tala": tuple(_TALA_BY_NAME),
            "key": KEYS,
            "region": REGIONS,
            "genre": tuple(_GENRE_BY_NAME),
            "mood": MOODS,
            "rasa": RASAS,
        }.get(field)
        if choices is not None and value not in choices:
            raise LockError(f"{field} must be one of: {', '.join(choices)}")
        validated[field] = value
    return validated


def _render_short(fields: dict[str, str | int], raga: Raga, tala: Tala) -> str:
    language = str(fields["language"])
    text = TEXT[language]
    genre = str(fields["genre"])
    return " | ".join(
        [
            f"{REGION_NAMES[language][str(fields['region'])]} · {genre} {text['fusion_instrumental']}",
            f"{text['raga']} {raga.name} ({raga.tradition})",
            f"{text['tala']} {tala.name} ({tala.beats} {text['beats']})",
            f"{fields['bpm']} BPM · {fields['key']}",
            f"{text['rhythm']}: {fields['rhythm']}",
            f"{text['lead']}: {fields['lead']}",
            f"{text['bed']}: {fields['bed']}",
            f"{text['mood']}: {MOOD_NAMES[language][str(fields['mood'])]} · {text['rasa']}: {fields['rasa']}",
            f"{text['language']}: {LANGUAGE_NAMES[language][language]}",
        ]
    )


def _render_details(fields: dict[str, str | int], raga: Raga, tala: Tala) -> str:
    language = str(fields["language"])
    text = TEXT[language]
    return (
        f"{text['raga']} {raga.name} ({raga.tradition}): {text['arohana']} {raga.arohana}; "
        f"{text['avarohana']} {raga.avarohana}; {text['gamaka']}: {raga.gamaka}.\n"
        f"{text['tala']} {tala.name}: {tala.beats} {text['beats']} ({tala.pattern})."
    )


def generate(locks: dict[str, Any], rng: random.Random | None = None) -> GeneratedResult:
    """Randomize every field not present in ``locks`` and render both prompt strings."""
    locked = validate_locks(locks)
    rng = rng if rng is not None else random.Random()

    def pick(field: str, choices: tuple[Any, ...]) -> Any:
        return locked[field] if field in locked else rng.choice(choices)

    raga = _RAGA_BY_NAME[locked["raga"]] if "raga" in locked else rng.choice(RAGAS)
    tala = _TALA_BY_NAME[locked["tala"]] if "tala" in locked else rng.choice(TALAS)
    genre = _GENRE_BY_NAME[locked["genre"]] if "genre" in locked else rng.choice(GENRES)

    fields: dict[str, str | int] = {
        "language": pick("language", LANGUAGES),
        "raga": raga.name,
        "tala": tala.name,
        "key": pick("key", KEYS),
        "region": pick("region", REGIONS),
        "genre": genre.name,
        "mood": pick("mood", MOODS),
        "rasa": pick("rasa", RASAS),
    }
    for layer, (traditional, electronic) in LAYERS.items():
        fields[layer] = locked[layer] if layer in locked else f"{rng.choice(traditional)} + {rng.choice(electronic)}"
    fields["bpm"] = locked["bpm"] if "bpm" in locked else rng.randint(genre.bpm_min, genre.bpm_max)

    short = _render_short(fields, raga, tala)
    return GeneratedResult(
        fields=fields,
        short_prompt=short,
        enhanced_prompt=f"{short}\n\n{_render_details(fields, raga, tala)}",
    )
