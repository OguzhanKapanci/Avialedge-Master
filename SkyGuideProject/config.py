"""
SkyGuide ortak ayarları.

Tüm modüller ayarları buradan okur; .env dosyası yalnızca burada yüklenir.
Yollar bu dosyanın konumuna göre hesaplanır, böylece servis hangi klasörden
başlatılırsa başlatılsın aynı vektör veritabanını kullanır.
"""
import os
from functools import lru_cache
from pathlib import Path

from dotenv import load_dotenv

BASE_DIR = Path(__file__).resolve().parent
load_dotenv(BASE_DIR / ".env")

# --- Dosya yolları ---
DATA_DIR = BASE_DIR / "data"
CHROMA_DIR = BASE_DIR / ".chroma"

# --- Vektör veritabanı ---
COLLECTION_NAME = "rag-chroma"
RETRIEVER_K = 6  # Her soruda getirilecek döküman parçası sayısı
CHUNK_SIZE = 700
CHUNK_OVERLAP = 100

# --- LLM ---
LLM_MODEL = os.getenv("OPENAI_MODEL", "gpt-4o-mini")

# --- Graf ---
MAX_GENERATION_RETRIES = 3  # Halüsinasyon tespit edilirse en fazla kaç kez yeniden üretilsin
RECURSION_LIMIT = 10        # LangGraph adım sınırı (sonsuz döngü koruması)
WEB_SEARCH_RESULTS = 3      # Tavily'den alınacak sonuç sayısı


def require_env(*names: str) -> None:
    """Zorunlu ortam değişkenleri eksikse anlaşılır bir hata verir."""
    missing = [n for n in names if not os.getenv(n)]
    if missing:
        raise RuntimeError(
            f"Eksik ortam değişkeni: {', '.join(missing)}. "
            ".env.example dosyasını .env olarak kopyalayıp doldurun."
        )


@lru_cache(maxsize=1)
def get_llm():
    """Tüm zincirlerin paylaştığı ChatOpenAI istemcisi (deterministik: temperature=0)."""
    from langchain_openai import ChatOpenAI
    return ChatOpenAI(model=LLM_MODEL, temperature=0)


@lru_cache(maxsize=1)
def get_embeddings():
    from langchain_openai import OpenAIEmbeddings
    return OpenAIEmbeddings()
