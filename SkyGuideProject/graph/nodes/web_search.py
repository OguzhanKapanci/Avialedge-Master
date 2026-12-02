from typing import Any, Dict

from langchain_community.tools.tavily_search import TavilySearchResults
from langchain_core.documents import Document

import config
from graph.state import GraphState

# Az sonuç = düşük maliyet ve kısa context
web_search_tool = TavilySearchResults(k=config.WEB_SEARCH_RESULTS)


def web_search(state: GraphState) -> Dict[str, Any]:
    """Belgeler yetersiz kaldığında internet üzerinden güncel bilgiyi çeker."""
    print("---DÜĞÜM: WEB ARAMASI (TAVILY) DEVREDE---")

    question = state["question"]
    documents = list(state.get("documents") or [])

    results = web_search_tool.invoke({"query": question})

    # Tavily hata durumunda liste yerine metin dönebilir; ikisini de karşıla
    if isinstance(results, list):
        contents = [r["content"] for r in results if isinstance(r, dict) and r.get("content")]
    else:
        contents = [str(results)] if results else []

    if contents:
        documents.append(Document(page_content="\n".join(contents), metadata={"source": "web_search"}))

    print(f"---WEB ARAMASI TAMAMLANDI: {len(contents)} sonuç eklendi.---")
    return {"documents": documents, "question": question}
