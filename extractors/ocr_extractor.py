"""Real OCR extraction from scanned document images using pytesseract (Tesseract engine)."""
import pytesseract
from PIL import Image


def extract_scan(image_path: str) -> dict:
    img = Image.open(image_path)

    # full text
    raw_text = pytesseract.image_to_string(img).strip()

    # per-word confidence -> average, this is a real OCR engine confidence score,
    # not a simulated one
    data = pytesseract.image_to_data(img, output_type=pytesseract.Output.DICT)
    confidences = [int(c) for c in data["conf"] if c not in ("-1", -1)]
    avg_confidence = round(sum(confidences) / len(confidences) / 100, 2) if confidences else 0.0

    # the generated documents always include a "Document ref:" line and a
    # "Case:" line before the actual note content - strip those for the summary
    lines = [l.strip() for l in raw_text.split("\n") if l.strip()]
    content_lines = [l for l in lines if not l.lower().startswith(("document ref", "case:"))]
    summary = " ".join(content_lines)

    return {
        "source": image_path.split("/")[-1],
        "extracted_summary": summary,
        "extraction_confidence": avg_confidence,
        "raw_ocr_text": raw_text,
    }


if __name__ == "__main__":
    import sys, json
    print(json.dumps(extract_scan(sys.argv[1]), indent=2))
