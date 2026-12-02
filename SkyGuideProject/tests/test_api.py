"""/ask endpoint'inin sözleşmesi: C# tarafı (SkyGuideClient) bu alan adlarına güvenir."""
import pytest
from fastapi.testclient import TestClient

import main


class FakeGraph:
    """LangGraph'in stream() çıktısını taklit eder."""

    def __init__(self, steps=None, error=None):
        self.steps = steps or []
        self.error = error

    def stream(self, inputs, config=None):
        for step in self.steps:
            yield step
        if self.error:
            raise self.error


@pytest.fixture
def client():
    return TestClient(main.app)


def test_ask_returns_snake_case_contract(client, monkeypatch):
    monkeypatch.setattr(main, "skyguide_app", FakeGraph(steps=[
        {"retrieve": {"documents": []}},
        {"grade_documents": {"web_search": False}},
        {"generate": {"generation": "**V1** karar hızıdır.", "loop_step": 1}},
    ]))

    r = client.post("/ask", json={"question": "V1 nedir?"})

    assert r.status_code == 200
    assert r.json() == {
        "question": "V1 nedir?",
        "answer": "**V1** karar hızıdır.",
        "loop_step": 1,
        "visited_nodes": ["RETRIEVE", "GRADE_DOCUMENTS", "GENERATE"],
    }


def test_ask_without_generation_returns_500(client, monkeypatch):
    monkeypatch.setattr(main, "skyguide_app", FakeGraph(steps=[{"retrieve": {"documents": []}}]))

    r = client.post("/ask", json={"question": "x"})

    assert r.status_code == 500
    assert r.json()["detail"] == "Cevap oluşturulamadı."


def test_ask_hides_internal_error_details(client, monkeypatch):
    secret = "Incorrect API key provided: sk-abc123"
    monkeypatch.setattr(main, "skyguide_app", FakeGraph(error=RuntimeError(secret)))

    r = client.post("/ask", json={"question": "x"})

    assert r.status_code == 500
    assert "sk-abc123" not in r.text
    assert r.json()["detail"] == "Cevap üretilirken bir hata oluştu."


def test_ask_recursion_limit_message(client, monkeypatch):
    monkeypatch.setattr(main, "skyguide_app", FakeGraph(error=RuntimeError("Recursion limit of 10 reached")))

    r = client.post("/ask", json={"question": "x"})

    assert r.status_code == 500
    assert r.json()["detail"] == "Maksimum işlem sınırı aşıldı."


@pytest.mark.parametrize("question", ["", "a" * 2001])
def test_ask_validates_question_length(client, question):
    r = client.post("/ask", json={"question": question})
    assert r.status_code == 422


def test_health(client):
    r = client.get("/health")
    assert r.status_code == 200
    assert r.json()["status"] == "ok"
