from config import get_llm
from langchain_core.prompts import ChatPromptTemplate
from pydantic import BaseModel, Field

class GradeAnswer(BaseModel):
    """Üretilen cevabın soruyu gerçekten karşılayıp karşılamadığını ölçen ikili puanlama."""
    binary_score: str = Field(
        description="Üretilen cevap kullanıcının sorusunu karşılıyor mu? 'yes' veya 'no'"
    )

llm = get_llm()
structured_llm_grader = llm.with_structured_output(GradeAnswer)


system_prompt = """Sen bir havacılık mülakat uzmanısın. 
Görevin, üretilen CEVABIN (generation), kullanıcının SORUSUNU (question) gerçekten karşılayıp karşılamadığını belirlemek.

Değerlendirme Kriteri:
1. Eğer cevap kullanıcının sorusuna mantıklı, açıklayıcı ve doğrudan bir yanıt veriyorsa 'yes' puanı ver.
2. Eğer cevap soruyu geçiştiriyorsa, çok kısa kalmışsa veya sorulan şeyle alakasız bir şey anlatıyorsa 'no' puanı ver."""

answer_prompt = ChatPromptTemplate.from_messages(
    [
        ("system", system_prompt),
        ("human", "Kullanıcı Sorusu: {question} \n\n Üretilen Cevap: {generation}")
    ]
)

answer_grader = answer_prompt | structured_llm_grader