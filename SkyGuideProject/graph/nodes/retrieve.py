from typing import Any, Dict

from graph.state import GraphState
from vectorstore import get_retriever


def retrieve(state: GraphState) -> Dict[str, Any]:
    """Vektör veritabanından soruyla en ilgili döküman parçalarını çeker."""
    print("---RETRIEVE---")
    question = state["question"]

    documents = get_retriever().invoke(question)

    return {"documents": documents, "question": question}
