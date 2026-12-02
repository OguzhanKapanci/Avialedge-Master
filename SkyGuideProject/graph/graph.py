"""
SkyGuide LangGraph akışı (Adaptive / Corrective RAG).

    ROUTER ─┬─> RETRIEVE ─> GRADE_DOCUMENTS ─┬─> GENERATE ─┬─> END (faydalı)
            │                                │             ├─> GENERATE (halüsinasyon, yeniden dene)
            └─> WEB_SEARCH <─────────────────┘             └─> WEB_SEARCH (faydasız / deneme sınırı)
                    └──────────────> GENERATE

Şemayı PNG olarak yeniden çizmek için:  python -m graph.graph
"""
from langgraph.graph import END, StateGraph

import config
from graph.chains.answer_grader import answer_grader
from graph.chains.hallucination_grader import hallucination_grader
from graph.chains.router import question_router
from graph.node_constants import GENERATE, GRADE_DOCUMENTS, RETRIEVE, WEB_SEARCH
from graph.nodes import generate, grade_documents, retrieve, web_search
from graph.state import GraphState

# Kalite kontrol sonuçları (koşullu kenar etiketleri)
USEFUL = "useful"
NOT_USEFUL = "not useful"
NOT_SUPPORTED = "not supported"
LIMIT_REACHED = "limit_reached"


# --- KARAR FONKSİYONLARI (EDGES) ---

def route_question(state: GraphState) -> str:
    """Gelen soruyu ilk başta nereye göndereceğine karar verir."""
    print("---ROUTER: SORU İLK GİRİŞ NOKTASI---")
    source = question_router.invoke({"question": state["question"]})

    if source.datasource == "websearch":
        print("---YÖNLENDİRME: WEB SEARCH---")
        return WEB_SEARCH

    print("---YÖNLENDİRME: VECTORSTORE (HAVACILIK DÖKÜMANLARI)---")
    return RETRIEVE


def decide_to_generate(state: GraphState) -> str:
    """Dökümanlar alakasızsa Web Search'e, alakalıysa Generate'e yönlendirir."""
    print("---DÖKÜMAN DEĞERLENDİRMESİNE GÖRE YÖNLENDİRME---")
    if state.get("web_search") is True:
        print("---KARAR: YEREL DÖKÜMANLAR YETERSİZ, WEB SEARCH'E GİDİLİYOR---")
        return WEB_SEARCH
    return GENERATE


def grade_generation_grounded_in_documents_and_question(state: GraphState) -> str:
    """Üretilen cevabı önce halüsinasyon, sonra faydalılık açısından denetler."""
    print("---KALİTE KONTROL: HALÜSİNASYON VE CEVAP ANALİZİ---")

    question = state["question"]
    documents = state["documents"]
    generation = state["generation"]
    step = state.get("loop_step", 0)
    max_retries = config.MAX_GENERATION_RETRIES

    # 1. Halüsinasyon (dökümanlara dayanma) kontrolü
    score = hallucination_grader.invoke({"documents": documents, "generation": generation})

    if score.binary_score.lower() != "yes":
        print(f"---KONTROL 1: CEVAP UYDURMA İÇERİYOR (Deneme: {step}/{max_retries}) ❌---")
        if step >= max_retries:
            print(f"---KRİTİK: {max_retries} DENEME DOLDU, WEB SEARCH'E YÖNLENDİRİLİYOR---")
            return LIMIT_REACHED
        print("---DÖKÜMANLARA SADIK KALARAK TEKRAR ÜRETİLİYOR---")
        return NOT_SUPPORTED

    print("---KONTROL 1: CEVAP DÖKÜMANLARA DAYANIYOR ✅---")

    # 2. Faydalılık (soruyu karşılama) kontrolü
    answer_score = answer_grader.invoke({"question": question, "generation": generation})
    if answer_score.binary_score.lower() == "yes":
        print("---KONTROL 2: CEVAP FAYDALI ✅---")
        return USEFUL

    print("---KONTROL 2: CEVAP YETERSİZ/ALAKASIZ ❌---")
    return NOT_USEFUL


# --- GRAF YAPILANDIRMASI ---

workflow = StateGraph(GraphState)

workflow.add_node(RETRIEVE, retrieve)
workflow.add_node(GRADE_DOCUMENTS, grade_documents)
workflow.add_node(GENERATE, generate)
workflow.add_node(WEB_SEARCH, web_search)

workflow.set_conditional_entry_point(
    route_question,
    {WEB_SEARCH: WEB_SEARCH, RETRIEVE: RETRIEVE},
)

workflow.add_edge(RETRIEVE, GRADE_DOCUMENTS)

workflow.add_conditional_edges(
    GRADE_DOCUMENTS,
    decide_to_generate,
    {WEB_SEARCH: WEB_SEARCH, GENERATE: GENERATE},
)

workflow.add_conditional_edges(
    GENERATE,
    grade_generation_grounded_in_documents_and_question,
    {
        NOT_SUPPORTED: GENERATE,    # Tekrar dene
        LIMIT_REACHED: WEB_SEARCH,  # Deneme sınırı doldu, internetten destek al
        USEFUL: END,                # İyi cevap
        NOT_USEFUL: WEB_SEARCH,     # Cevap soruyu karşılamıyor, internetten destek al
    },
)

# Web aramasından gelen bilgi tekrar sentez için Generate'e gider
workflow.add_edge(WEB_SEARCH, GENERATE)

app = workflow.compile()


def draw_graph(output_path: str = str(config.BASE_DIR / "graph.png")) -> None:
    """Graf şemasını PNG olarak kaydeder (mermaid.ink servisine istek atar)."""
    app.get_graph().draw_mermaid_png(output_file_path=output_path)
    print(f"--- GRAF ŞEMASI '{output_path}' OLARAK KAYDEDİLDİ ---")


if __name__ == "__main__":
    draw_graph()
