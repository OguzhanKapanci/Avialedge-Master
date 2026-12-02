"""Graf karar fonksiyonları (kenarlar): LLM puanlayıcıları sahteleriyle değiştirilir."""
from types import SimpleNamespace

import pytest

import config
from graph import graph as g
from graph.node_constants import GENERATE, RETRIEVE, WEB_SEARCH


class FakeChain:
    def __init__(self, **result):
        self.result = SimpleNamespace(**result)
        self.calls = 0

    def invoke(self, _inputs):
        self.calls += 1
        return self.result


def state(step=1):
    return {"question": "q", "documents": [], "generation": "cevap", "loop_step": step}


@pytest.mark.parametrize("datasource, expected", [("websearch", WEB_SEARCH), ("vectorstore", RETRIEVE)])
def test_route_question(monkeypatch, datasource, expected):
    monkeypatch.setattr(g, "question_router", FakeChain(datasource=datasource))
    assert g.route_question({"question": "q"}) == expected


@pytest.mark.parametrize("web_search, expected", [(True, WEB_SEARCH), (False, GENERATE), (None, GENERATE)])
def test_decide_to_generate(web_search, expected):
    assert g.decide_to_generate({"web_search": web_search}) == expected


def test_grounded_and_useful_ends(monkeypatch):
    monkeypatch.setattr(g, "hallucination_grader", FakeChain(binary_score="yes"))
    monkeypatch.setattr(g, "answer_grader", FakeChain(binary_score="YES"))
    assert g.grade_generation_grounded_in_documents_and_question(state()) == g.USEFUL


def test_grounded_but_not_useful_goes_to_web(monkeypatch):
    monkeypatch.setattr(g, "hallucination_grader", FakeChain(binary_score="yes"))
    monkeypatch.setattr(g, "answer_grader", FakeChain(binary_score="no"))
    assert g.grade_generation_grounded_in_documents_and_question(state()) == g.NOT_USEFUL


def test_hallucination_retries_until_limit(monkeypatch):
    answer = FakeChain(binary_score="yes")
    monkeypatch.setattr(g, "hallucination_grader", FakeChain(binary_score="no"))
    monkeypatch.setattr(g, "answer_grader", answer)

    limit = config.MAX_GENERATION_RETRIES
    assert g.grade_generation_grounded_in_documents_and_question(state(limit - 1)) == g.NOT_SUPPORTED
    assert g.grade_generation_grounded_in_documents_and_question(state(limit)) == g.LIMIT_REACHED
    # Halüsinasyon varken faydalılık kontrolüne hiç geçilmemeli (gereksiz LLM çağrısı)
    assert answer.calls == 0


def test_every_condition_label_is_wired():
    """Koşullu kenarlardaki her etiketin grafta bir hedefi olmalı."""
    edges = {(e.source, e.target) for e in g.app.get_graph().edges}
    assert (GENERATE, GENERATE) in edges
    assert (GENERATE, WEB_SEARCH) in edges
    assert (GENERATE, "__end__") in edges
    assert (WEB_SEARCH, GENERATE) in edges
