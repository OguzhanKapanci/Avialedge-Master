import fitz  # PyMuPDF
import os


def clean_aviation_pdf(input_path, output_txt_path):
    # PDF'i aç
    doc = fitz.open(input_path)
    full_text = []

    print(f"İşlem başlıyor: {input_path}")

    for page_num, page in enumerate(doc):
        # Sayfa boyutlarını al
        rect = page.rect

        # --- MÜHENDİSLİK AYARI (KIRPMA) ---
        # Rect(sol_x, ust_y, sag_x, alt_y)
        # Üstten 75, alttan 75 pikseli tamamen görmezden geliyoruz.
        # Bu alanlar "Gençer Güleryüz", "atpl.tv" ve sayfa numaralarının olduğu yerler.
        content_box = fitz.Rect(0, 75, rect.width, rect.height - 75)

        # Sadece bu kutu içindeki metni al
        text = page.get_text("text", clip=content_box)

        # İçindekiler sayfasını (genelde ilk 1-2 sayfa) atlamak istersen:
        if "İçindekiler" in text and page_num < 3:
            continue

        # Temizlik: Gereksiz boş satırları ve link kalıntılarını filtrele
        lines = text.split('\n')
        cleaned_lines = [line.strip() for line in lines if len(line.strip()) > 2]

        full_text.append("\n".join(cleaned_lines))

    # Temizlenmiş veriyi TXT olarak kaydet (RAG için en verimli format)
    with open(output_txt_path, "w", encoding="utf-8") as f:
        f.write("\n\n".join(full_text))

    print(f"Başarıyla tamamlandı! Temiz veri burada: {output_txt_path}")


clean_aviation_pdf("data/SKYTEST_SınavKılavuzu(AYJET).pdf", "data/clean_SKYTEST_SınavKılavuzu(AYJET).txt")