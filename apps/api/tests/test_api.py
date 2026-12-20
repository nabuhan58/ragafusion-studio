"""HTTP-level checks for the generator, options and history routes.

The history database is mocked per test, so the suite behaves the same with or without a live
Postgres: the generator's save is best-effort and the history routes are checked through their
accessors."""

import uuid
from types import SimpleNamespace

import pytest
from fastapi.testclient import TestClient

from api.routers.api.internal import generator as generator_module
from api.routers.api.internal import history as history_module


@pytest.fixture
def no_database(monkeypatch: pytest.MonkeyPatch) -> None:
    async def fail(*args: object, **kwargs: object) -> None:
        raise RuntimeError("no database in tests")

    monkeypatch.setattr(generator_module, "create_prompt", fail)


def test_options_route_lists_curated_data(client: TestClient) -> None:
    response = client.get("/api/generator/options")
    assert response.status_code == 200
    body = response.json()
    assert len(body["ragas"]) == 11
    assert {tala["name"]: tala["beats"] for tala in body["talas"]}["Adi"] == 8
    assert set(body["layers"]) == {"rhythm", "lead", "bed"}
    assert body["languages"] == ["English", "Malayalam", "Hindi"]


def test_randomize_route_returns_both_prompts(client: TestClient, no_database: None) -> None:
    response = client.post("/api/generator/randomize", json={"locks": {"language": "English"}})
    assert response.status_code == 200
    body = response.json()
    assert len(body["fields"]) == 12
    assert body["fields"]["language"] == "English"
    assert "Raga " in body["short_prompt"]
    assert "Arohana" in body["enhanced_prompt"]
    # The save failed, so generation still answers with no history id.
    assert body["history_id"] is None


def test_randomize_route_keeps_locked_fields(client: TestClient, no_database: None) -> None:
    response = client.post(
        "/api/generator/randomize",
        json={"locks": {"raga": "Kalyani", "tala": "Adi", "bpm": 120}},
    )
    assert response.status_code == 200
    fields = response.json()["fields"]
    assert fields["raga"] == "Kalyani"
    assert fields["tala"] == "Adi"
    assert fields["bpm"] == 120


def test_randomize_route_reports_history_id_when_the_save_succeeds(
    client: TestClient, monkeypatch: pytest.MonkeyPatch
) -> None:
    row = SimpleNamespace(id=uuid.uuid4())

    async def fake_create(session: object, *, fields: object, short_prompt: object, enhanced_prompt: object) -> object:
        return row

    monkeypatch.setattr(generator_module, "create_prompt", fake_create)
    response = client.post("/api/generator/randomize", json={"locks": {}})
    assert response.status_code == 200
    assert response.json()["history_id"] == str(row.id)


def test_randomize_route_rejects_an_unknown_lock_value(client: TestClient) -> None:
    response = client.post("/api/generator/randomize", json={"locks": {"raga": "NotARaga"}})
    assert response.status_code == 422


def test_randomize_route_rejects_an_unknown_field(client: TestClient) -> None:
    response = client.post("/api/generator/randomize", json={"locks": {"trrumpet": "yes"}})
    assert response.status_code == 422


def test_history_route_lists_prompts(client: TestClient, monkeypatch: pytest.MonkeyPatch) -> None:
    async def fake_list(session: object, limit: int) -> list[object]:
        return []

    monkeypatch.setattr(history_module, "list_prompts", fake_list)
    response = client.get("/api/history")
    assert response.status_code == 200
    assert response.json() == []


def test_history_favorite_route_marks_a_prompt(client: TestClient, monkeypatch: pytest.MonkeyPatch) -> None:
    prompt_id = uuid.uuid4()
    row = SimpleNamespace(
        id=prompt_id,
        created_at="2026-12-20T06:55:00+00:00",
        favorite=True,
        fields={},
        short_prompt="short",
        enhanced_prompt="enhanced",
    )

    async def fake_set_favorite(session: object, given_id: uuid.UUID, favorite: bool) -> object:
        assert given_id == prompt_id
        assert favorite is True
        return row

    monkeypatch.setattr(history_module, "set_favorite", fake_set_favorite)
    response = client.post(f"/api/history/{prompt_id}/favorite", json={"favorite": True})
    assert response.status_code == 200
    assert response.json()["favorite"] is True


def test_history_favorite_route_answers_404_for_an_unknown_prompt(
    client: TestClient, monkeypatch: pytest.MonkeyPatch
) -> None:
    async def fake_set_favorite(session: object, given_id: uuid.UUID, favorite: bool) -> None:
        return None

    monkeypatch.setattr(history_module, "set_favorite", fake_set_favorite)
    response = client.post(f"/api/history/{uuid.uuid4()}/favorite", json={"favorite": True})
    assert response.status_code == 404
