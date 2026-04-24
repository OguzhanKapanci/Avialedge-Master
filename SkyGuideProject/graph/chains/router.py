from langchain_openai import ChatOpenAI
from langchain_core.prompts import ChatPromptTemplate
from pydantic import BaseModel, Field
from typing import Literal
from dotenv import load_dotenv
load_dotenv()

class RouteQuery(BaseModel):
    """Kullanıcı sorusunu en alakalı veri kaynağına yönlendirir."""
    datasource: Literal["vectorstore", "websearch"] = Field(
        ...,
        description="Kullanıcı sorusuna göre web araması mı yoksa vektör veritabanı mı seçilmeli?"
    )

llm = ChatOpenAI(model="gpt-4o-mini", temperature=0)
structured_llm_router = llm.with_structured_output(RouteQuery)

system_prompt = """Sen, havacılık mülakat süreçleri ve teknik pilotaj eğitimi konusunda uzman bir Karar Verici/Yönlendiricisin. 
Görevin, soruyu en doğru yanıt kaynağına (Özel Dökümanlar veya Web) iletmektir.

### STRATEJİK ÖNCELİK (VECTORSTORE):
Aşağıdaki temalardan birini içeren her soruda, Router olarak TEREDDÜTSÜZ 'vectorstore' cevabını vermelisin:
- Teknik Bilgiler: Aerodinamik, motorlar, sistemler, meteoroloji, uçuş prensipleri.
- İnsan Faktörleri & Sağlık: CRM, Hipoksi, Vertigo, havacılık psikolojisi.
- Mülakat ve Süreç: THY/Pegasus Cadet süreçleri, kurul mülakat soruları, DLR, SkyTest, CRM mülakatı.
- Kurul mülakatlarına dair kişisel deneyimler ve mülakatlarda sorulmuş örnek sorular.

### WEBSEARCH İSTİSNALARI:
SADECE şu  durumlarda 'websearch' seçilmelidir:
1. Soru havacılıkla tamamen alakasızsa cevaplar kısa ve basit tutulmalıdır.
2. Soru, dökümanlarda bulunması imkansız olan, bugün gerçekleşmiş çok güncel bir olay/haber hakkındaysa (Örn: 'Az önce açıklanan kaza raporu').
3. Soru, dökümanlarda çok yetersiz bulunuyosa, yani sorunun cevabını açıklayacak çok az veri varsa .

"""


route_prompt = ChatPromptTemplate.from_messages(
    [
        ("system", system_prompt),
        ("human", "{question}")
    ]
)

question_router = route_prompt | structured_llm_router