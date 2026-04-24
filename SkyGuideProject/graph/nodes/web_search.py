from typing import Any, Dict
from langchain_community.tools.tavily_search import TavilySearchResults
from langchain_core.documents import Document  # Güncel kütüphane yolu
from graph.state import GraphState

# Tavily aracını başlatıyoruz. k=3 idealdir, maliyeti ve context'i şişirmez.
web_search_tool = TavilySearchResults(k=3)


def web_search(state: GraphState) -> Dict[str, Any]:
    """
    Belgeler yetersiz kaldığında internet üzerinden güncel bilgiyi çeker.
    """
    print("---DÜĞÜM: WEB ARAMASI (TAVILY) DEVREDE---")

    question = state["question"]
    documents = state.get("documents", [])  # Liste boşsa hata vermez, boş liste döner

    # Tavily araması yapılıyor
    tavily_results = web_search_tool.invoke({"query": question})

    # Gelen içerikleri birleştirip tek bir döküman haline getiriyoruz
    combined_content = "\n".join([res["content"] for res in tavily_results])
    web_result_doc = Document(page_content=combined_content)

    # Mevcut döküman listesine ekle
    if documents is not None:
        documents.append(web_result_doc)
    else:
        documents = [web_result_doc]

    print(f"---WEB ARAMASI TAMAMLANDI: {len(tavily_results)} sonuç eklendi.---")

    return {"documents": documents, "question": question}