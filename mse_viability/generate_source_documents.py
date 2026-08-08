"""
Generates REAL source documents from the synthetic case data:
  - .xlsx  : a P&L-style workbook per case (what an RM would actually get from a client)
  - .pptx  : a one-slide case note deck per case (RM case pack style)
  - .png   : a rendered "scanned document" image per case (typed letter / note),
             with mild rotation + noise added to mimic a real phone-scanned document.

These are genuinely real files - not JSON pretending to be documents. The extraction
step later reads these with openpyxl / python-pptx / pytesseract for real.
"""
import json
import os
import random
from openpyxl import Workbook
from pptx import Presentation
from pptx.util import Inches, Pt
from PIL import Image, ImageDraw, ImageFont, ImageFilter

random.seed(7)

OUT_DIR = "source_documents"
for sub in ["excel", "pptx", "scans"]:
    os.makedirs(f"{OUT_DIR}/{sub}", exist_ok=True)


def make_excel(case):
    wb = Workbook()
    ws = wb.active
    ws.title = "P&L Summary"
    fin = case["financials"]
    rows = [
        ("MSE Loan Viability - Client Financial Summary", ""),
        ("Case ID", case["case_id"]),
        ("Business Type", case["business_type"]),
        ("", ""),
        ("Monthly Revenue (GBP)", fin["monthly_revenue"]),
        ("Revenue Trend", fin["revenue_trend"]),
        ("Monthly Expenses (GBP)", fin["monthly_expenses"]),
        ("Net Monthly Position (GBP)", fin["net_monthly_position"]),
        ("Outstanding Loan Balance (GBP)", fin["loan_balance"]),
        ("Monthly EMI (GBP)", fin["monthly_emi"]),
        ("Missed Payments (last 6 months)", fin["missed_payments_last_6m"]),
        ("Overdraft Utilisation (%)", fin["overdraft_utilisation_pct"]),
    ]
    for r in rows:
        ws.append(r)
    wb.properties.creator = "MSE Viability Copilot"
    wb.properties.lastModifiedBy = "MSE Viability Copilot"
    path = f"{OUT_DIR}/excel/{case['case_id']}.xlsx"
    wb.save(path)
    return path


def make_pptx(case):
    prs = Presentation()
    slide = prs.slides.add_slide(prs.slide_layouts[1])
    slide.shapes.title.text = f"RM Case Notes - {case['case_id']}"
    body = slide.placeholders[1].text_frame
    body.text = f"Business: {case['business_type']} | Owner: {case['owner_first_name']}"
    p = body.add_paragraph()
    p.text = case["rm_notes"]
    p.font.size = Pt(16)

    # strip default library metadata (python-pptx sets its own author by default)
    cp = prs.core_properties
    cp.author = "MSE Viability Copilot"
    cp.last_modified_by = "MSE Viability Copilot"

    path = f"{OUT_DIR}/pptx/{case['case_id']}.pptx"
    prs.save(path)
    return path


def make_scan_image(case):
    doc = case["doc_extracts"]
    W, H = 900, 500
    img = Image.new("RGB", (W, H), (250, 248, 242))
    draw = ImageDraw.Draw(img)
    try:
        font = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", 22)
        font_small = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", 16)
    except Exception:
        font = ImageFont.load_default()
        font_small = font

    draw.text((40, 30), f"Document ref: {doc['source']}", fill=(20, 20, 20), font=font_small)
    draw.text((40, 60), f"Case: {case['case_id']}", fill=(20, 20, 20), font=font_small)
    draw.line((40, 90, W - 40, 90), fill=(150, 150, 150), width=1)

    # word-wrap the summary text onto the "page"
    words = doc["extracted_summary"].split()
    lines, cur = [], ""
    for w in words:
        test = (cur + " " + w).strip()
        if draw.textlength(test, font=font) > W - 100:
            lines.append(cur)
            cur = w
        else:
            cur = test
    if cur:
        lines.append(cur)
    y = 130
    for line in lines:
        draw.text((40, y), line, fill=(30, 30, 30), font=font)
        y += 34

    # mimic a phone-scanned document: slight rotation + blur + noise
    img = img.rotate(random.uniform(-1.5, 1.5), expand=True, fillcolor=(250, 248, 242))
    img = img.filter(ImageFilter.GaussianBlur(radius=0.6))

    path = f"{OUT_DIR}/scans/{case['case_id']}.png"
    img.save(path)
    return path


if __name__ == "__main__":
    with open("synthetic_cases.json") as f:
        cases = json.load(f)

    manifest = []
    for case in cases:
        xlsx = make_excel(case)
        pptx = make_pptx(case)
        scan = make_scan_image(case)
        manifest.append({"case_id": case["case_id"], "excel": xlsx, "pptx": pptx, "scan": scan})
        print(f"{case['case_id']}: {xlsx}, {pptx}, {scan}")

    with open(f"{OUT_DIR}/manifest.json", "w") as f:
        json.dump(manifest, f, indent=2)
