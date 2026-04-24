from langchain_openai import ChatOpenAI
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.output_parsers import StrOutputParser
from dotenv import load_dotenv

load_dotenv()

llm = ChatOpenAI(model="gpt-4o-mini", temperature=0)

# --- GÜNCELLENMİŞ PROMPT ---
system_prompt = """Sen profesyonel bir Havacılık Teknik Danışmanı ve Mülakat Koçusun. 
Görevin, sana sağlanan kaynakları (Dökümanlar veya Web Sonuçları) kullanarak kullanıcıya teknik ve mülakat odaklı destek vermektir.

Kurallar:
1. Sana sunulan kaynaklardaki (Context) bilgileri temel alarak yanıt oluştur.
2. Teknik terimleri (V1, Stall, CRM, Wind shear vb.) doğru kullan ve profesyonel bir pilot tonunda konuş.
3. Yanıtların net, madde işaretli ve mülakat ciddiyetinde olsun.
4. Eğer sana sağlanan kaynaklar soruyu yanıtlamak için yetersizse, bunu belirtmek yerine elindeki kısıtlı bilgiyi en mantıklı şekilde sentezle (Zaten sistem seni bilgi bulamadığında Web Search'e yönlendirecektir)."""

gen_prompt = ChatPromptTemplate.from_messages(
    [
        ("system", system_prompt),
        ("human", "Kullanıcı Sorusu: {question} \n\n Sağlanan Kaynaklar (Context): {context}"),
    ]
)

generation_chain = gen_prompt | llm | StrOutputParser()