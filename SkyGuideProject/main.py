"""
SkyGuide AI REST API (FastAPI).

Çalıştırma (SkyGuideProject klasöründe):
    uvicorn main:app --host 127.0.0.1 --port 8000
    # veya: python main.py
"""
import logging
from typing import List

from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field

import config

# Anahtarlar eksikse servis hiç açılmasın (graf import edilirken istemciler oluşturulur)
config.require_env("OPENAI_API_KEY", "TAVILY_API_KEY")

from graph.graph import app as skyguide_app  # noqa: E402

logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(name)s: %(message)s")
logger = logging.getLogger("skyguide.api")

app = FastAPI(title="SkyGuide AI API", description="Havacılık Teknik Asistanı REST API")


# --- Şemalar ---

class QuestionRequest(BaseModel):
    question: str = Field(..., min_length=1, max_length=2000)


class ChatResponse(BaseModel):
    question: str
    answer: str
    loop_step: int
    visited_nodes: List[str]


# --- Endpointler ---

@app.get("/")
def root():
    return {"status": "SkyGuide API Aktif", "message": "Lütfen /ask endpoint'ini kullanın."}


@app.get("/health")
def health():
    return {"status": "ok", "model": config.LLM_MODEL, "vector_store": config.CHROMA_DIR.exists()}


# Not: Bilerek `async def` DEĞİL. Graf senkron çalışır; düz `def` olduğunda FastAPI
# isteği ayrı bir thread'de çalıştırır ve aynı anda birden fazla soru işlenebilir.
@app.post("/ask", response_model=ChatResponse)
def ask_question(request: QuestionRequest):
    inputs = {"question": request.question, "loop_step": 0}
    run_config = {"recursion_limit": config.RECURSION_LIMIT}

    final_generation = ""
    final_step = 0
    visited: List[str] = []

    try:
        for output in skyguide_app.stream(inputs, config=run_config):
            for node_name, value in output.items():
                visited.append(node_name.upper())  # Hangi düğümlerden geçildiğini kaydet
                if "generation" in value:
                    final_generation = value["generation"]
                if "loop_step" in value:
                    final_step = value["loop_step"]
    except Exception as e:
        # İç hata ayrıntıları sadece loga yazılır, istemciye gönderilmez
        logger.exception("Graf çalışırken hata oluştu (düğümler: %s)", " > ".join(visited))
        if "recursion" in str(e).lower():
            raise HTTPException(status_code=500, detail="Maksimum işlem sınırı aşıldı.")
        raise HTTPException(status_code=500, detail="Cevap üretilirken bir hata oluştu.")

    if not final_generation:
        logger.warning("Graf cevap üretmeden bitti (düğümler: %s)", " > ".join(visited))
        raise HTTPException(status_code=500, detail="Cevap oluşturulamadı.")

    logger.info("Cevap üretildi: %d adım, düğümler: %s", final_step, " > ".join(visited))
    return ChatResponse(
        question=request.question,
        answer=final_generation,
        loop_step=final_step,
        visited_nodes=visited,
    )


if __name__ == "__main__":
    import uvicorn

    uvicorn.run(app, host="127.0.0.1", port=8000)
