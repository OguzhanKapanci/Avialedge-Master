# ✈️ AVIALEDGE: Full-Stack AI-Powered Aviation Guide

Avialedge, havacılık adayları ve profesyonelleri için geliştirilmiş bir bilgi platformudur.
**ASP.NET Core MVC** web arayüzü ile **Python / LangGraph** tabanlı bir RAG motorunu (SkyGuide AI) birleştirir:
kullanıcı soru sorar, SkyGuide cevabı önce kendi havacılık dökümanlarında arar, gerekirse internete çıkar
ve ürettiği cevabı halüsinasyon ve faydalılık açısından kendi kendine denetler.

## 🏗️ Mimari

```
Tarayıcı ──> Avialedge_Project (ASP.NET Core 8, :7295)
               │  Kayıt / giriş (cookie auth, hash'li şifre)
               │  Sohbet geçmişi ──> SQL Server (LocalDB)
               │
               └─ POST /ask ──> SkyGuideProject (FastAPI, :8000)
                                  └─ LangGraph: Router → Retrieve → Grade → Generate → Kalite kontrol
                                       ├─ Chroma (yerel vektör DB, data/*.txt)
                                       ├─ OpenAI (gpt-4o-mini + embedding)
                                       └─ Tavily (web araması)
```

![SkyGuide LangGraph akışı](SkyGuideProject/graph.png)

## 📁 Proje Yapısı

```
Avialedge.sln
├── Avialedge_Project/          # Web arayüzü (ASP.NET Core MVC)
│   ├── Controllers/            # Account (kayıt/giriş), Chatbot, Home
│   ├── Services/               # ChatService (sohbet verisi), SkyGuideClient (Python API istemcisi)
│   ├── Data/ + Migrations/     # EF Core (SQL Server)
│   ├── Models/  Views/  wwwroot/
│   └── appsettings.example.json
├── Avialedge_Project.Tests/    # xUnit testleri
└── SkyGuideProject/            # AI motoru (Python)
    ├── main.py                 # FastAPI: /ask, /health
    ├── config.py               # Tüm ayarlar (model, yollar, limitler)
    ├── graph/                  # LangGraph: chains (LLM zincirleri), nodes (düğümler), graph.py (akış)
    ├── ingestion.py            # data/*.txt → .chroma vektör veritabanı
    ├── data_cleaner.py         # PDF → temiz .txt
    ├── data/                   # Temizlenmiş kaynak dökümanlar
    ├── tests/                  # pytest testleri
    └── .env.example
```

## 🛠️ Kurulum

### Gereksinimler
- .NET 8 SDK ve SQL Server LocalDB (Visual Studio ile birlikte gelir)
- Python 3.11+ (3.13 ile test edildi)
- OpenAI ve [Tavily](https://tavily.com) API anahtarları

### 1. AI motoru (SkyGuideProject)

```powershell
cd SkyGuideProject
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
copy .env.example .env        # ardından .env içine anahtarlarınızı yazın
python ingestion.py           # vektör veritabanını (.chroma) oluşturur — ilk kurulumda bir kez
python main.py                # http://127.0.0.1:8000  (dokümantasyon: /docs)
```

### 2. Web arayüzü (Avialedge_Project)

```powershell
cd Avialedge_Project
copy appsettings.example.json appsettings.json
dotnet tool install --global dotnet-ef   # yoksa
dotnet ef database update                 # veritabanını oluşturur / günceller
dotnet run --launch-profile https         # https://localhost:7295
```

Visual Studio kullanıyorsanız kök dizindeki `Avialedge.sln` dosyasını açıp **F5** ile çalıştırabilirsiniz.

## ⚙️ Yapılandırma

| Dosya | Ayar | Açıklama |
|---|---|---|
| `Avialedge_Project/appsettings.json` | `ConnectionStrings:DefaultConnection` | SQL Server bağlantısı |
| | `SkyGuideApi:BaseUrl` | Python API adresi (varsayılan `http://127.0.0.1:8000`) |
| | `SkyGuideApi:TimeoutSeconds` | AI cevabı için bekleme süresi (varsayılan 180) |
| `SkyGuideProject/.env` | `OPENAI_API_KEY`, `TAVILY_API_KEY` | Zorunlu anahtarlar |
| | `OPENAI_MODEL` | İsteğe bağlı, varsayılan `gpt-4o-mini` |
| `SkyGuideProject/config.py` | `RETRIEVER_K`, `MAX_GENERATION_RETRIES` … | RAG ve graf ayarları |

## 🧪 Testler

```powershell
dotnet test Avialedge.sln                      # .NET testleri

cd SkyGuideProject
pip install -r requirements-dev.txt
python -m pytest                               # Python testleri (API anahtarı gerekmez)
```

Her push ve pull request'te GitHub Actions iki tarafı da derleyip test eder (`.github/workflows/ci.yml`).

## 🔌 API Sözleşmesi

`POST /ask`

```json
// İstek
{ "question": "V1 hızı nedir?" }

// Cevap
{ "question": "V1 hızı nedir?", "answer": "…markdown…", "loop_step": 1, "visited_nodes": ["RETRIEVE", "GRADE_DOCUMENTS", "GENERATE"] }
```

Hata durumunda `4xx/5xx` ve `{"detail": "..."}` döner; web arayüzü bunu kullanıcıya anlaşılır bir uyarı olarak gösterir.

## 🛡️ Güvenlik

- Şifreler ASP.NET Core Identity `PasswordHasher` ile hash'lenerek saklanır.
- Cookie tabanlı kimlik doğrulama; tüm POST isteklerinde anti-forgery (CSRF) koruması.
- AI cevapları ekrana basılmadan önce DOMPurify ile temizlenir (XSS koruması).
- Kullanıcılar yalnızca kendi sohbetlerini görebilir, yazabilir ve silebilir.
- `appsettings.json`, `.env` ve `.chroma/` `.gitignore` ile depo dışında tutulur; örnekleri `*.example*` dosyalarındadır.

---
*Developed with ❤️ for Aviation & Software Engineering.*
