"""Test OCR on first data pages of FEDEX PDF"""
import fitz
from rapidocr_onnxruntime import RapidOCR

ocr = RapidOCR()
pdf = fitz.open(r"C:\Dev\Projeto\docs\pdf\FEDEX - Relatório.pdf")

# Test on pages 1-3
for page_idx in range(min(3, len(pdf))):
    page = pdf[page_idx]
    # Render page as high-resolution image
    mat = fitz.Matrix(2.0, 2.0)  # 2x zoom for better OCR
    pix = page.get_pixmap(matrix=mat)
    img_bytes = pix.tobytes("png")
    
    # OCR
    result, _ = ocr(img_bytes)
    
    print(f"\n{'='*60}")
    print(f"PAGE {page_idx + 1}")
    print(f"{'='*60}")
    if result:
        for line in result:
            # line = [bbox, text, confidence]
            print(f"  [{line[2]}] {line[1]}")
    else:
        print("  [NO TEXT DETECTED]")

pdf.close()
