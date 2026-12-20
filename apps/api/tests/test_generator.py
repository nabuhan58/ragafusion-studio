"""Quality-check test cases for the generator: curated theory data, locks, layers, languages."""

import random

import pytest

from api.generator import core
from api.generator.data import (
    GENRES,
    LANGUAGES,
    LAYERS,
    RAGAS,
    TALAS,
    TEXT,
)


def test_generate_returns_all_twelve_fields():
    result = core.generate({}, random.Random(1))
    assert set(result.fields) == set(core.FIELD_NAMES)
    assert len(result.fields) == 12


def test_locked_raga_keeps_its_value():
    for seed in range(20):
        result = core.generate({"raga": "Mohanam"}, random.Random(seed))
        assert result.fields["raga"] == "Mohanam"


def test_several_locks_all_respected():
    locks = {"language": "English", "genre": "Lo-Fi", "key": "D Minor", "mood": "dreamy"}
    for seed in range(20):
        fields = core.generate(locks, random.Random(seed)).fields
        for field, value in locks.items():
            assert fields[field] == value


def test_unlocked_fields_vary_between_rolls():
    ragas = {core.generate({}, random.Random(seed)).fields["raga"] for seed in range(50)}
    assert len(ragas) > 1


@pytest.mark.parametrize("genre", GENRES, ids=lambda genre: genre.name)
def test_bpm_stays_in_the_genres_tempo_range(genre):
    for seed in range(10):
        fields = core.generate({"genre": genre.name}, random.Random(seed)).fields
        assert genre.bpm_min <= fields["bpm"] <= genre.bpm_max


def test_locked_bpm_wins_over_the_genre_range():
    fields = core.generate({"genre": "House", "bpm": 100}, random.Random(1)).fields
    assert fields["bpm"] == 100


def test_rule_of_three_layers_always_present():
    for seed in range(20):
        fields = core.generate({}, random.Random(seed)).fields
        for layer in ("rhythm", "lead", "bed"):
            assert " + " in fields[layer]


def test_layer_combines_traditional_and_electronic_voices():
    fields = core.generate({}, random.Random(7)).fields
    for layer, (traditional, electronic) in LAYERS.items():
        first, second = fields[layer].split(" + ")
        assert first in traditional
        assert second in electronic


def test_short_prompt_contains_every_segment():
    locks = {
        "language": "English",
        "raga": "Mohanam",
        "tala": "Adi",
        "bpm": 96,
        "key": "D Minor",
        "region": "Kerala",
        "genre": "House",
        "mood": "peaceful",
        "rasa": "Shanta",
        "rhythm": "Chenda + 808",
        "lead": "Veena + Synth Lead",
        "bed": "Tanpura + Ambient Pads",
    }
    short = core.generate(locks, random.Random(1)).short_prompt
    for segment in (
        "Kerala",
        "House",
        "Raga Mohanam (Carnatic)",
        "Tala Adi (8 beats)",
        "96 BPM",
        "D Minor",
        "Rhythm: Chenda + 808",
        "Lead: Veena + Synth Lead",
        "Bed: Tanpura + Ambient Pads",
        "Mood: peaceful",
        "Rasa: Shanta",
        "Language: English",
    ):
        assert segment in short


def test_enhanced_prompt_includes_arohana_avarohana_and_gamaka():
    enhanced = core.generate({"language": "English", "raga": "Mohanam"}, random.Random(1)).enhanced_prompt
    assert "Arohana S R2 G3 P S" in enhanced
    assert "Avarohana S P G3 R2 S" in enhanced
    assert "Gamaka: R2, G3" in enhanced


def test_enhanced_prompt_includes_tala_beat_cycle():
    enhanced = core.generate({"language": "English", "tala": "Misra Chapu"}, random.Random(1)).enhanced_prompt
    assert "Tala Misra Chapu: 7 beats (3 + 4)" in enhanced


def test_malayalam_prompt_uses_native_labels_and_names():
    locks = {"language": "Malayalam", "region": "Kerala", "raga": "Mohanam"}
    short = core.generate(locks, random.Random(1)).short_prompt
    assert "രാഗം Mohanam (Carnatic)" in short
    assert "താളം" in short
    assert "കേരളം" in short
    assert "ഭാഷ: മലയാളം" in short


def test_hindi_prompt_uses_native_labels_and_names():
    locks = {"language": "Hindi", "region": "Kerala", "mood": "peaceful"}
    short = core.generate(locks, random.Random(1)).short_prompt
    assert "राग" in short
    assert "ताल" in short
    assert "केरल" in short
    assert "मूड: शांत" in short


def test_english_prompt_uses_english_labels():
    short = core.generate({"language": "English"}, random.Random(1)).short_prompt
    assert "Raga " in short
    assert "Tala " in short
    assert "Rhythm: " in short
    assert "Lead: " in short
    assert "Bed: " in short


def test_enhanced_prompt_translates_theory_labels():
    enhanced = core.generate({"language": "Hindi", "raga": "Yaman"}, random.Random(1)).enhanced_prompt
    assert "आरोहण Sa Re Ga Ma(tivra) Pa Dha Ni Sa" in enhanced
    assert "अवरोहण" in enhanced
    assert "गमक:" in enhanced


def test_seeded_rng_is_deterministic():
    first = core.generate({}, random.Random(42))
    second = core.generate({}, random.Random(42))
    assert first == second


def test_unknown_field_is_rejected():
    with pytest.raises(core.LockError, match="unknown field"):
        core.generate({"trrumpet": "yes"})


def test_unknown_raga_is_rejected():
    with pytest.raises(core.LockError, match="raga"):
        core.generate({"raga": "NotARaga"})


@pytest.mark.parametrize("bpm", [10, 201, "fast", True, 96.5])
def test_invalid_bpm_is_rejected(bpm):
    with pytest.raises(core.LockError, match="bpm"):
        core.generate({"bpm": bpm})


def test_unknown_genre_is_rejected():
    with pytest.raises(core.LockError, match="genre"):
        core.generate({"genre": "Polka"})


def test_empty_lock_value_is_rejected():
    with pytest.raises(core.LockError, match="raga"):
        core.generate({"raga": ""})


def test_every_raga_has_complete_theory():
    for raga in RAGAS:
        assert raga.arohana.startswith(("S", "Sa"))
        assert raga.arohana.endswith(" S") or raga.arohana.endswith("Sa")
        assert raga.avarohana.startswith(("S", "Sa"))
        assert raga.gamaka
        assert raga.tradition in ("Carnatic", "Hindustani")


def test_tala_beat_counts_match_the_spec():
    beats = {tala.name: tala.beats for tala in TALAS}
    assert beats["Adi"] == 8
    assert beats["Misra Chapu"] == 7
    assert beats["Panchari"] == 6


def test_every_language_has_the_full_label_set():
    reference = set(TEXT["English"])
    for language in LANGUAGES:
        assert set(TEXT[language]) == reference
        assert all(TEXT[language][label] for label in reference)
