import os
from dotenv import load_dotenv
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_chroma import Chroma
from langchain_community.document_loaders import TextLoader, DirectoryLoader
from langchain_openai import OpenAIEmbeddings

load_dotenv()

# --- GLOBAL TANIMLAMALAR ---
embeddings = OpenAIEmbeddings()
persist_directory = "./.chroma"
collection_name = "rag-chroma"


def get_retriever():
    # Burada global değişkenleri kullanarak vector_store oluşturuyoruz
    vs = Chroma(
        collection_name=collection_name,
        persist_directory=persist_directory,
        embedding_function=embeddings,
    )
    return vs.as_retriever(search_kwargs={"k": 6})


# --- ANA İŞLEMCİ BLOĞU ---
if __name__ == "__main__":
    data_path = "data"

    if not os.path.exists(data_path):
        os.makedirs(data_path)
        print(f"--- '{data_path}' klasörü oluşturuldu. ---")

    print("--- Temizlenmiş metin dosyaları yükleniyor... ---")
    loader = DirectoryLoader(
        data_path,
        glob="./*.txt",
        loader_cls=TextLoader,
        loader_kwargs={'encoding': 'utf-8'}
    )

    docs_list = loader.load()

    if not docs_list:
        print("--- HATA: 'data' klasöründe .txt dosyası bulunamadı! ---")
    else:
        print(f"--- Toplam {len(docs_list)} dosya başarıyla yüklendi. ---")

        text_splitter = RecursiveCharacterTextSplitter(
            chunk_size=700,
            chunk_overlap=100,
            separators=["\n\n", "\n", ". ", " "],
            add_start_index=True
        )

        splits = text_splitter.split_documents(docs_list)
        print(f"--- Veriler {len(splits)} anlamlı parçaya bölündü. ---")


        print("--- Vektör veritabanı oluşturuluyor... ---")
        new_vector_store = Chroma.from_documents(
            documents=splits,
            collection_name=collection_name,
            embedding=embeddings,
            persist_directory=persist_directory
        )
        print(f"--- BAŞARILI: Veritabanı '{persist_directory}' klasörüne kaydedildi. ---")

# Diğer dosyalar için retriever nesnesi
retriever = get_retriever()