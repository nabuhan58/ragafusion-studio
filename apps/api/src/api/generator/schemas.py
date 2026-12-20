"""Request and response models for the generator routes."""

from pydantic import BaseModel, Field


class RandomizeRequest(BaseModel):
    # Field name -> the value the user froze with the lock. Missing fields are randomized.
    locks: dict[str, str | int] = Field(default_factory=dict)


class RagaOption(BaseModel):
    name: str
    tradition: str
    arohana: str
    avarohana: str
    gamaka: str


class TalaOption(BaseModel):
    name: str
    beats: int
    pattern: str


class GenreOption(BaseModel):
    name: str
    bpm_min: int
    bpm_max: int


class LayerOption(BaseModel):
    traditional: list[str]
    electronic: list[str]


class OptionsResponse(BaseModel):
    languages: list[str]
    ragas: list[RagaOption]
    talas: list[TalaOption]
    genres: list[GenreOption]
    regions: list[str]
    moods: list[str]
    rasas: list[str]
    keys: list[str]
    layers: dict[str, LayerOption]
    bpm_min: int
    bpm_max: int


class GeneratedFields(BaseModel):
    language: str
    raga: str
    tala: str
    bpm: int
    key: str
    region: str
    genre: str
    mood: str
    rasa: str
    rhythm: str
    lead: str
    bed: str


class RandomizeResponse(BaseModel):
    fields: GeneratedFields
    short_prompt: str
    enhanced_prompt: str
    # Null when the history database is unavailable; generation still succeeds.
    history_id: str | None = None
