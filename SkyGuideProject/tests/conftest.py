"""
Test ortamı: gerçek OpenAI/Tavily anahtarı gerekmez, hiçbir test dış servise istek atmaz.
LLM zincirleri ve graf her testte sahteleriyle değiştirilir.
"""
import os
import sys
from pathlib import Path

# Proje kökünü import yoluna ekle (main, config, graph...)
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

# İstemciler import sırasında oluşturulur; sahte anahtarlar yeterli (çağrı yapılmaz)
os.environ.setdefault("OPENAI_API_KEY", "sk-test-dummy")
os.environ.setdefault("TAVILY_API_KEY", "tvly-test-dummy")
