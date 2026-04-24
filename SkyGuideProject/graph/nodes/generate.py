from graph.chains.generation import generation_chain
from graph.state import GraphState
from typing import Any, Dict


def generate(state: GraphState) -> Dict[str, Any]:
    print("---DÜĞÜM: CEVAP ÜRETİLİYOR (GENERATE)---")
    question = state["question"]
    documents = state["documents"]

    # 1. Mevcut deneme sayısını al (yoksa 0)
    loop_step = state.get("loop_step", 0)

    # 2. KRİTİK ADIM: Sayacı burada 1 artırıyoruz!
    # Böylece her "GENERATE" çalışmasında sayı kalıcı olarak yükselir.
    loop_step += 1

    # 3. LLM ile cevabı üret
    generation = generation_chain.invoke(
        {"context": documents, "question": question}
    )

    # 4. Güncellenmiş verileri döndür
    return {
        "question": question,
        "documents": documents,
        "generation": generation,
        "loop_step": loop_step  # Artık grader bu sayıyı 1, 2, 3 diye görecek
    }