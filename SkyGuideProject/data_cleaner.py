"""
Havacılık PDF'lerini RAG için temiz .txt dosyalarına çevirir.

Kullanım:
    python data_cleaner.py "data/SKYTEST_SınavKılavuzu(AYJET).pdf"
    python data_cleaner.py girdi.pdf -o data/clean_girdi.txt --margin 75

Çıktı verilmezse data/clean_<pdf adı>.txt dosyasına yazar.
Gereksinim: pip install pymupdf
"""
import argparse
from pathlib import Path

import fitz  # PyMuPDF

import config


def clean_aviation_pdf(input_path: Path, output_path: Path, margin: float = 75) -> None:
    """Her sayfanın üst/alt kenar boşluğunu (başlık, alt bilgi, sayfa no) atarak metni çıkarır."""
    print(f"İşlem başlıyor: {input_path}")
    full_text = []

    with fitz.open(input_path) as doc:
        for page_num, page in enumerate(doc):
            rect = page.rect
            # Üstten ve alttan `margin` pikseli görmezden gel (yazar adı, site adı, sayfa no)
            content_box = fitz.Rect(0, margin, rect.width, rect.height - margin)
            text = page.get_text("text", clip=content_box)

            # İlk sayfalardaki içindekiler bölümünü atla
            if "İçindekiler" in text and page_num < 3:
                continue

            # Çok kısa satırları (link kalıntıları, tek karakterler) at
            lines = [line.strip() for line in text.split("\n") if len(line.strip()) > 2]
            full_text.append("\n".join(lines))

    output_path.parent.mkdir(parents=True, exist_ok=True)
    output_path.write_text("\n\n".join(full_text), encoding="utf-8")
    print(f"Tamamlandı: {output_path}")


def main() -> None:
    parser = argparse.ArgumentParser(description="PDF'i RAG için temiz metne çevirir.")
    parser.add_argument("pdf", type=Path, help="Girdi PDF dosyası")
    parser.add_argument("-o", "--output", type=Path, help="Çıktı .txt dosyası")
    parser.add_argument("--margin", type=float, default=75, help="Üst/alt kırpma (piksel), varsayılan 75")
    args = parser.parse_args()

    output = args.output or config.DATA_DIR / f"clean_{args.pdf.stem}.txt"
    clean_aviation_pdf(args.pdf, output, args.margin)


if __name__ == "__main__":
    main()
