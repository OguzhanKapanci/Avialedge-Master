"""Chroma vektör veritabanına erişim (ingestion.py ve retrieve düğümü ortak kullanır)."""
from functools import lru_cache

from langchain_chroma import Chroma

import config


def get_vector_store() -> Chroma:
    return Chroma(
        collection_name=config.COLLECTION_NAME,
        persist_directory=str(config.CHROMA_DIR),
        embedding_function=config.get_embeddings(),
    )


@lru_cache(maxsize=1)
def get_retriever():
    """Uygulama boyunca tek bir retriever kullanılır (her istekte yeniden bağlanmaz)."""
    return get_vector_store().as_retriever(search_kwargs={"k": config.RETRIEVER_K})
