from dotenv import load_dotenv
from langgraph.graph import END, StateGraph
from graph.node_constants import RETRIEVE, GENERATE, WEB_SEARCH, GRADE_DOCUMENTS
from graph.nodes import generate, grade_documents, retrieve, web_search
from graph.chains.router import question_router
from graph.chains.hallucination_grader import hallucination_grader
from graph.chains.answer_grader import answer_grader
from graph.state import GraphState

load_dotenv()


# --- KARAR FONKSİYONLARI (EDGES) ---

def decide_to_generate(state: GraphState):
    """Dökümanlar alakasızsa Web Search'e, alakalıysa Generate'e yönlendirir."""
    print("---DÖKÜMAN DEĞERLENDİRMESİNE GÖRE YÖNLENDİRME---")
    if state.get("web_search") is True:
        print("---KARAR: YEREL DÖKÜMANLAR YETERSİZ, WEB SEARCH'E GİDİLİYOR---")
        return WEB_SEARCH
    return GENERATE


def grade_generation_grounded_in_documents_and_question(state: GraphState) -> str:
    """Üretilen cevabı kalite kontrolünden geçirir."""
    print("---KALİTE KONTROL: HALÜSİNASYON VE CEVAP ANALİZİ---")

    # State'den verileri al
    question = state["question"]
    documents = state["documents"]
    generation = state["generation"]
    step = state.get("loop_step", 0)

    # 1. Adım: Halüsinasyon (Groundedness) Kontrolü
    # Prompt'unda {documents} yazıyorsa burası doğru.
    # Eğer {context} yazıyorsa anahtarı "context": documents yapmalısın.
    score = hallucination_grader.invoke({
        "documents": documents,
        "generation": generation
    })

    if score.binary_score.lower() == "yes":
        print("---KONTROL 1: CEVAP DÖKÜMANLARA DAYANIYOR ✅---")

        # 2. Adım: Faydalılık Kontrolü
        # DİKKAT: answer_grader promptunu düzelttiysen sadece bunları gönder:
        answer_score = answer_grader.invoke({
            "question": question,
            "generation": generation
        })

        if answer_score.binary_score.lower() == "yes":
            print("---KONTROL 2: CEVAP FAYDALI ✅---")
            return "useful"
        else:
            print("---KONTROL 2: CEVAP YETERSİZ/ALAKASIZ ❌---")
            return "not useful"

    else:
        # Hata Durumu: Halüsinasyon var!
        print(f"---KONTROL 1: CEVAP UYDURMA İÇERİYOR (Deneme: {step}/3) ❌---")

        # 3 deneme sınırı
        if step >= 3:
            print("---KRİTİK: 3 DENEME DOLDU, WEB SEARCH'E YÖNLENDİRİLİYOR---")
            return "limit_reached"

        print("---DÖKÜMANLARA SADIK KALARAK TEKRAR ÜRETİLİYOR---")
        return "not supported"

def route_question(state: GraphState) -> str:
    """Gelen soruyu ilk başta nereye göndereceğine karar verir."""
    print("---ROUTER: SORU İLK GİRİŞ NOKTASI---")
    source = question_router.invoke({"question": state["question"]})

    if source.datasource == "websearch":
        print("---YÖNLENDİRME: WEB SEARCH---")
        return WEB_SEARCH

    print("---YÖNLENDİRME: VECTORSTORE (HAVACILIK DÖKÜMANLARI)---")
    return RETRIEVE


# --- GRAF YAPILANDIRMASI ---

workflow = StateGraph(GraphState)

# Düğümleri (Nodes) Tanımla
workflow.add_node(RETRIEVE, retrieve)
workflow.add_node(GRADE_DOCUMENTS, grade_documents)
workflow.add_node(GENERATE, generate)
workflow.add_node(WEB_SEARCH, web_search)

# Akış Kuralları (Edges)
workflow.set_conditional_entry_point(
    route_question,
    {
        WEB_SEARCH: WEB_SEARCH,
        RETRIEVE: RETRIEVE
    }
)

workflow.add_edge(RETRIEVE, GRADE_DOCUMENTS)

workflow.add_conditional_edges(
    GRADE_DOCUMENTS,
    decide_to_generate,
    {
        WEB_SEARCH: WEB_SEARCH,
        GENERATE: GENERATE
    }
)

workflow.add_conditional_edges(
    GENERATE,
    grade_generation_grounded_in_documents_and_question,
    {
        "not supported": GENERATE,  # Tekrar denemesi için Generate'e dön
        "limit_reached": WEB_SEARCH,  # İnternetten güncel bilgi getir
        "useful": END,  # Mükemmel cevap
        "not useful": WEB_SEARCH  # Cevap kötü, internetten destek al
    }
)

# Web Search'ten gelen bilgi tekrar bir sentez için Generate'e gitmeli
workflow.add_edge(WEB_SEARCH, GENERATE)

app = workflow.compile()

# Görselleştirme
try:
    app.get_graph().draw_mermaid_png(output_file_path="graph.png")
    print("--- GRAF ŞEMASI 'graph.png' OLARAK KAYDEDİLDİ ---")
except Exception as e:
    print(f"--- UYARI: Şema çizilemedi: {e} ---")