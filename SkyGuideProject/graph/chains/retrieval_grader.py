from langchain_openai import ChatOpenAI
from langchain_core.prompts import ChatPromptTemplate
from pydantic import BaseModel, Field
from dotenv import load_dotenv

load_dotenv()

class GradeDocuments(BaseModel):
    """Elde edilen dökümanın soruyla alakasını kontrol eden ikili puanlama yapısı."""
    binary_score: str = Field(
        description="Döküman soruyla alakalı mı? 'yes' veya 'no'"
    )

llm = ChatOpenAI(model="gpt-4o-mini", temperature=0)
structured_llm_grader = llm.with_structured_output(GradeDocuments)

# --- WEB SEARCH STRATEJİSİNE UYGUN PROMPT ---
system_prompt = """Sen, arama motorundan veya lokal veritabanından gelen dökümanların, kullanıcı sorusuyla alakasını değerlendiren bir denetçisin.

Değerlendirme Kuralları:
1. Eğer döküman (document), kullanıcının sorusuyla (question) doğrudan veya dolaylı bir bağ kuruyorsa, içinde anahtar kelimeler geçiyorsa 'yes' puanı ver.
2. Döküman soruyu tam olarak yanıtlamasa bile, cevap için bir 'ipucu' veya 'bağlam' sunuyorsa yine de 'yes' ver (Böylece sistem elindeki veriyi kullanmaya çalışır).
3. SADECE döküman soruyla tamamen alakasızsa veya anlamsızsa 'no' puanı ver. 

Not: 'no' puanı verdiğinde sistem bu dökümanı çöpe atacak ve internet aramasına yönelecektir. Bu yüzden makul bir alaka varsa 'yes' demeyi tercih et."""

grade_prompt = ChatPromptTemplate.from_messages(
    [
        ('system', system_prompt),
        ('human', "Elde edilen döküman: \n\n {document} \n\n Kullanıcı Sorusu: {question}")
    ]
)

retrieval_grader = grade_prompt | structured_llm_grader