import os
from typing import List, Optional
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from dotenv import load_dotenv

# 1. Çevresel değişkenleri yükle
load_dotenv()

# 2. API Key kontrolü
if not os.getenv("OPENAI_API_KEY"):
    raise RuntimeError("❌ HATA: OPENAI_API_KEY bulunamadı!")

# 3. Grafı Import et
from graph.graph import app as skyguide_app

# FastAPI Uygulamasını Başlat
app = FastAPI(title="SkyGuide AI API", description="Havacılık Teknik Asistanı REST API")


# --- MODEL TANIMLARI (Request/Response Şemaları) ---

class QuestionRequest(BaseModel):
    question: str


class ChatResponse(BaseModel):
    question: str
    answer: str
    loop_step: int
    visited_nodes: List[str]


# --- ENDPOINTLER ---

@app.get("/")
async def root():
    return {"status": "SkyGuide API Aktif", "message": "Lütfen /ask endpoint'ini kullanın."}


@app.post("/ask", response_model=ChatResponse)
async def ask_question(request: QuestionRequest):
    inputs = {"question": request.question, "loop_step": 0}
    config = {"recursion_limit": 10}

    final_generation = ""
    final_step = 0
    visited = []

    try:
        # app.stream() LangGraph akışını asenkron bir şekilde yönetir
        for output in skyguide_app.stream(inputs, config=config):
            for key, value in output.items():
                visited.append(key.upper())  # Hangi düğümlerden geçtiğimizi kaydedelim

                # State güncellemelerini takip et
                if "generation" in value:
                    final_generation = value["generation"]
                if "loop_step" in value:
                    final_step = value["loop_step"]

        if not final_generation:
            raise HTTPException(status_code=500, detail="Cevap oluşturulamadı.")

        return ChatResponse(
            question=request.question,
            answer=final_generation,
            loop_step=final_step,
            visited_nodes=visited
        )

    except Exception as e:
        detail_msg = "Maksimum işlem sınırı (recursion) aşıldı!" if "recursion" in str(e).lower() else str(e)
        raise HTTPException(status_code=500, detail=detail_msg)


# Projeyi başlatmak için terminalden: uvicorn main:app --reload
if __name__ == "__main__":
    import uvicorn

    uvicorn.run(app, host="127.0.0.1", port=8000)