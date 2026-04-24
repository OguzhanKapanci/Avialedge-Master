from typing import Dict, Any
from graph.state import GraphState
from langchain_chroma import Chroma
from langchain_openai import OpenAIEmbeddings

def retrieve(state: GraphState) -> Dict[str, Any]:
    """
    Vektör veritabanından dökümanları çeker .
    """
    print("---RETRIEVE---")
    question = state["question"]

    # 1. Ingestion dosyasını çağırmıyoruz!
    # 2. Doğrudan kaydedilmiş olan .chroma klasörüne bağlanıyoruz.
    vector_store = Chroma(
        collection_name="rag-chroma",
        persist_directory="./.chroma",
        embedding_function=OpenAIEmbeddings()
    )

    # 3. Aramayı yapıyoruz (k=6 ayarını burada da verebilirsin)
    retriever_instance = vector_store.as_retriever(search_kwargs={"k": 6})
    documents = retriever_instance.invoke(question)

    return {"documents": documents, "question": question}