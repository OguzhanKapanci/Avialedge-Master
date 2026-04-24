from typing import Any, Dict
from graph.chains.retrieval_grader import retrieval_grader
from graph.state import GraphState
from langchain_core.documents import Document

def grade_documents(state: GraphState) -> Dict[str, Any]:
    """
    Getirilen dökümanların soruyla alakalı olup olmadığını denetler.
    Eğer EN AZ BİR döküman alakalıysa PDF ile devam eder.
    HİÇBİR döküman alakalı değilse web aramasına yönlendirir.
    """

    print("---DÜĞÜM: BELGE ALAKALILIK KONTROLÜ BAŞLADI---")

    question = state["question"]
    documents = state["documents"]

    filtered_docs = []
    # Başlangıçta True yapıyoruz, eğer bir tane bile 'yes' bulursak False'a çekeceğiz.
    web_search = True

    for d in documents:
        d: Document
        score = retrieval_grader.invoke(
            {"question": question, "document": d.page_content}
        )

        grade = score.binary_score

        if grade.lower() == "yes":
            print("---GRADE: DOCUMENT RELEVANT---")
            filtered_docs.append(d)
            # Kritik hamle: Bir tane bile alakalı döküman bulduysak internete gerek yok!
            web_search = False
        else:
            print("---GRADE: DOCUMENT NOT RELEVANT---")
            continue

    # Eğer döngü bittiğinde hala web_search True ise, hiçbir döküman işe yaramamış demektir.
    if web_search:
        print("---KARAR: PDF'DE HİÇBİR ALAKALI BİLGİ BULUNAMADI, WEB SEARCH ŞART!---")
    else:
        print(f"---KARAR: {len(filtered_docs)} ADET ALAKALI DÖKÜMAN BULUNDU, CEVAP ÜRETİLİYOR.---")

    return {"question": question, "documents": filtered_docs, "web_search": web_search}