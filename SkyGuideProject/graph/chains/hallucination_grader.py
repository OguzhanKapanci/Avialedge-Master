from langchain_openai import ChatOpenAI
from langchain_core.prompts import ChatPromptTemplate
from pydantic import BaseModel, Field
from dotenv import load_dotenv

load_dotenv()

# Modeli gpt-4o yaparak muhakeme gücünü artırdık
llm = ChatOpenAI(model="gpt-4o-mini", temperature=0)

class GradeHallucinations(BaseModel):
    """Üretilen cevabın gerçeklere dayanıp dayanmadığını ölçen ikili puanlama."""
    binary_score: str = Field(
        description="Cevap dökümanlardaki gerçeklere dayanıyor mu? 'yes' veya 'no'",
    )

structured_llm_grader = llm.with_structured_output(GradeHallucinations)

# Promptu daha esnek ve akıllı hale getirdik çünkü sonsuz halisünasyona giriyordu.
system_prompt = """Sen, üretilen bir cevabın (generation) sağlanan dökümanlara (facts) sadık kalıp kalmadığını değerlendiren uzman bir denetçisin.

Değerlendirme Kriterlerin:
1. Cevabın dökümanlardaki bilgilerin özünü (core facts) yansıtıp yansıtmadığına bak. 
2. Kelimesi kelimesine eşleşme arama; modelin dökümandaki bilgiyi daha akıcı veya özet bir şekilde sunması kabul edilebilirdir.
3. EĞER cevap dökümanlarda kesinlikle bulunmayan kritik bir rakam, tarih veya şart uyduruyorsa ya da dökümanla açıkça çelişiyorsa 'no' ver.
4. Bilgi dökümanda mevcutsa ve uydurma bir detay eklenmemişse 'yes' ver.

Kararın objektif ve makul olmalı."""

hallucination_prompt = ChatPromptTemplate.from_messages(
    [
        ("system", system_prompt),
        ("human", "Döküman Seti (Gerçekler): \n\n {documents} \n\n Üretilen Cevap: {generation}")
    ]
)

hallucination_grader = hallucination_prompt | structured_llm_grader