"""
Vektör veritabanını (.chroma) data/ klasöründeki temizlenmiş .txt dosyalarından oluşturur.

Kullanım:
    python ingestion.py

Her çalıştırmada mevcut koleksiyon silinip baştan oluşturulur; böylece aynı
dökümanlar tekrar tekrar eklenmez. OpenAI embedding API'si kullanıldığı için
OPENAI_API_KEY gerekir (küçük de olsa ücretlidir).
"""
from langchain_chroma import Chroma
from langchain_community.document_loaders import DirectoryLoader, TextLoader
from langchain_text_splitters import RecursiveCharacterTextSplitter

import config
from vectorstore import get_vector_store


def build_vector_store() -> int:
    config.require_env("OPENAI_API_KEY")

    if not config.DATA_DIR.exists():
        raise SystemExit(f"HATA: '{config.DATA_DIR}' klasörü bulunamadı.")

    print("--- Temizlenmiş metin dosyaları yükleniyor... ---")
    loader = DirectoryLoader(
        str(config.DATA_DIR),
        glob="*.txt",
        loader_cls=TextLoader,
        loader_kwargs={"encoding": "utf-8"},
    )
    docs = loader.load()
    if not docs:
        raise SystemExit(f"HATA: '{config.DATA_DIR}' klasöründe .txt dosyası yok.")
    print(f"--- {len(docs)} dosya yüklendi. ---")

    splitter = RecursiveCharacterTextSplitter(
        chunk_size=config.CHUNK_SIZE,
        chunk_overlap=config.CHUNK_OVERLAP,
        separators=["\n\n", "\n", ". ", " "],
        add_start_index=True,
    )
    splits = splitter.split_documents(docs)
    print(f"--- Veriler {len(splits)} parçaya bölündü. ---")

    # Eski koleksiyonu temizle (yoksa her çalıştırmada aynı parçalar çoğalır)
    get_vector_store().delete_collection()

    print("--- Vektör veritabanı oluşturuluyor... ---")
    Chroma.from_documents(
        documents=splits,
        collection_name=config.COLLECTION_NAME,
        embedding=config.get_embeddings(),
        persist_directory=str(config.CHROMA_DIR),
    )
    print(f"--- BAŞARILI: Veritabanı '{config.CHROMA_DIR}' klasörüne kaydedildi. ---")
    return len(splits)


if __name__ == "__main__":
    build_vector_store()
