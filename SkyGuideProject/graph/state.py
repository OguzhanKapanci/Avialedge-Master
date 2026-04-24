from typing import List, TypedDict
from langchain_core.documents import Document

class GraphState(TypedDict):
    """
    Grafın anlık durumunu temsil eder.

    Attributes:
        question: Kullanıcının sorduğu Türkçe soru.
        generation: Yapay zekanın (LLM) ürettiği son yanıt.
        web_search: Eğer dökümanlar yetersizse internet araması yapılıp yapılmayacağı (Evet/Hayır).
        documents: Dökümanlardan (PDF) çekilen ve soruyla alakalı bulunan metin parçaları.
    """
    question: str
    generation: str
    web_search: bool
    documents: List[Document]
    loop_step: int