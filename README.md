# MSE Viability Copilot

Decision-support pipeline for assessing loan viability of small business (MSE) clients in
financial hardship, from **real multi-source documents** — a spreadsheet, a slide-note
deck, and a scanned letter — to an **explainable score and treatment recommendation**.

Built as a portfolio project to demonstrate a PySpark-based data pipeline pattern applied
to a realistic BFSI (banking, financial services, insurance) workflow. **All data is
synthetic** — fictional businesses, fictional numbers, generated for this project only.

## Why this exists

Relationship Managers assessing loan-repayment difficulty draw on scattered inputs:
financial spreadsheets, case notes, scanned letters. Manually triaging this across a
portfolio doesn't scale, and any AI in this space has to survive a harder bar than "does
it work": it has to be **explainable enough to audit** and **fair enough for a
regulator**. This project is a first-principles build of that pipeline, scoped
deliberately narrow and honest about what it does and doesn't solve.

## Architecture

```
 source_documents/
   excel/{case_id}.xlsx   ──▶ extractors/excel_extractor.py  ──┐
   pptx/{case_id}.pptx    ──▶ extractors/pptx_extractor.py   ──┼──▶ pipeline.py ──▶ scoring_logic.py ──▶ scored_cases_from_documents.json
   scans/{case_id}.png    ──▶ extractors/ocr_extractor.py    ──┘         (PySpark RDD.map, distributed)
```

- **Excel extraction** — `openpyxl`, reads a real workbook (revenue, expenses, EMI, arrears history, overdraft use)
- **PPTX extraction** — `python-pptx`, reads free-text RM case notes from a slide deck
- **OCR extraction** — `pytesseract` (Tesseract engine) on a rendered "scanned" letter image, including a genuine per-word confidence score from the OCR engine itself
- **Scoring** — an interpretable weighted scorecard (`scoring_logic.py`), run via PySpark `RDD.map()` across the case set — the same pattern that would run over a real portfolio of thousands of cases
- **Output** — a viability score (0–100), a factor-by-factor breakdown of what drove it, and a rules-based treatment recommendation with a stated reason

## Why a scorecard, not a black-box model

In a regulated lending context (FCA Consumer Duty, vulnerable-customer obligations), a
recommendation that can't show its reasoning to an RM or an auditor is a liability, not
a feature. Every factor here carries a visible weight and a visible contribution to the
final score — the tradeoff is a ceiling on how subtle the model can be, in exchange for
something a human can actually stand behind.

## What this deliberately does NOT do

- No autonomous decisioning — this is RM decision support, the RM remains accountable
- No live client data, ever — synthetic data only, by design
- No fairness/bias testing across demographic segments — flagged as required before any
  real-world use, out of scope for a portfolio demo
- No handling of genuinely low-confidence OCR beyond a simple penalty — a production
  version would route low-confidence extractions to human review rather than scoring them

## Running it

```bash
pip install -r requirements.txt
python generate_synthetic_data.py       # creates synthetic_cases.json
python generate_source_documents.py     # creates real .xlsx / .pptx / .png files
python pipeline.py                      # extracts from the real documents + scores
```

Or run `scoring_engine.py` directly against `synthetic_cases.json` to see the scoring
logic in isolation, without the document-extraction step.

## Demo UI

`mse-viability-copilot.jsx` — a case-triage interface showing the document sources, the
score breakdown, and the recommendation with its reasoning, for a walkthrough / screen
recording.

## Stack

Python · PySpark · openpyxl · python-pptx · pytesseract (Tesseract OCR) · React
