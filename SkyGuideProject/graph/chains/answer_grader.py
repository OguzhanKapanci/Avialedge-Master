from langchain_openai import ChatOpenAI
from langchain_core.prompts import ChatPromptTemplate
from pydantic import BaseModel, Field

class GradeAnswer(BaseModel):
    binary_score: str = Field(
        description="Dökümanlar soruyu yanıtlamak için yeterli mi? 'yes' veya 'no'"
    )

llm = ChatOpenAI(model="gpt-4o-mini", temperature=0)
structured_llm_grader = llm.with_structured_output(GradeAnswer)

# --- SADE VE MANTIKLI PROMPT ---
# graph/chains/answer_grader.py

system_prompt = """Sen bir havacılık mülakat uzmanısın. 
Görevin, üretilen CEVABIN (generation), kullanıcının SORUSUNU (question) gerçekten karşılayıp karşılamadığını belirlemek.

Değerlendirme Kriteri:
1. Eğer cevap kullanıcının sorusuna mantıklı, açıklayıcı ve doğrudan bir yanıt veriyorsa 'yes' puanı ver.
2. Eğer cevap soruyu geçiştiriyorsa, çok kısa kalmışsa veya sorulan şeyle alakasız bir şey anlatıyorsa 'no' puanı ver."""

answer_prompt = ChatPromptTemplate.from_messages(
    [
        ("system", system_prompt),
        # BURAYI DÜZELTTİK: {context} silindi, {generation} eklendi.
        ("human", "Kullanıcı Sorusu: {question} \n\n Üretilen Cevap: {generation}")
    ]
)

answer_grader = answer_prompt | structured_llm_grader