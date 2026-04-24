# ✈️ AVIALEDGE: Full-Stack AI-Powered Aviation Guide

Avialedge, havacılık tutkunları ve profesyonelleri için geliştirilmiş, **ASP.NET Core** tabanlı modern bir web arayüzü ile **Python (RAG)** tabanlı gelişmiş bir AI motorunu birleştiren hibrit bir projedir.

## 🚀 Proje Bileşenleri

### 1. Avialedge_Project (Web Interface)
- **Teknoloji:** ASP.NET Core MVC 8.0, Bootstrap 5, FontAwesome, JavaScript (Canvas API).
- **Özellikler:** - Dinamik ve havacılık temalı (uçak animasyonlu) kullanıcı arayüzü.
    - Kullanıcı kayıt ve giriş sistemi (Session yönetimi).
    - AI ile entegre chat paneli ve geçmiş konuşmaların takibi.

### 2. SkyGuideProject (AI Engine)
- **Teknoloji:** Python, LangChain / OpenAI / Gemini (RAG Yapısı).
- **Özellikler:**
    - Havacılık dokümanlarını tarayan **RAG (Retrieval-Augmented Generation)** mimarisi.
    - Havacılık terimleri ve prosedürleri üzerine özelleşmiş akıllı asistan.
    - API üzerinden web arayüzü ile iletişim.

## 🛠️ Kurulum ve Çalıştırma

### AI Motoru (Python):
1. `SkyGuideProject` klasörüne gidin.
2. `pip install -r requirements.txt` komutuyla bağımlılıkları yükleyin.
3. API anahtarlarınızı `.env` dosyasına ekleyin.
4. `python main.py` komutuyla servisi başlatın.

### Web Arayüzü (.NET):
1. `Avialedge_Project` klasörüne gidin.
2. Visual Studio ile `.sln` dosyasını açın.
3. `appsettings.json` dosyasında veritabanı bağlantılarını yapın.
4. Projeyi `F5` ile çalıştırın.

## 🛡️ Güvenlik Notu
Bu proje GitHub'a yüklenirken hassas veriler (`appsettings.json`, `.env`, API keys) `.gitignore` ile korunmuştur. Kendi ortamınızda çalıştırmak için bu dosyaları örnek şablonlara göre oluşturmanız gerekmektedir.

---
*Developed with ❤️ for Aviation & Software Engineering.*