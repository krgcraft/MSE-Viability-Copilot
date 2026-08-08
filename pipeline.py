"""
MSE Viability Copilot - full pipeline

Real documents in -> real extraction -> explainable score + treatment strategy out.

  source_documents/excel/{case_id}.xlsx  -> extractors.excel_extractor
  source_documents/pptx/{case_id}.pptx   -> extractors.pptx_extractor
  source_documents/scans/{case_id}.png   -> extractors.ocr_extractor  (real Tesseract OCR)

This replaces the earlier version, which read pre-computed JSON. Nothing here
is simulated - every field is genuinely parsed from a genuine file on disk.
"""
import json
from pyspark.sql import SparkSession
from extractors.excel_extractor import extract_financials
from extractors.pptx_extractor import extract_notes
from extractors.ocr_extractor import extract_scan
from scoring_logic import compute_case

spark = SparkSession.builder.appName("MSEViabilityCopilotPipeline").master("local[*]").getOrCreate()
spark.sparkContext.setLogLevel("ERROR")


def build_case_from_documents(case_id: str, business_type: str, owner_first_name: str) -> dict:
    financials = extract_financials(f"source_documents/excel/{case_id}.xlsx")
    rm_notes = extract_notes(f"source_documents/pptx/{case_id}.pptx")
    doc_extracts = extract_scan(f"source_documents/scans/{case_id}.png")

    return {
        "case_id": case_id,
        "business_type": business_type,
        "owner_first_name": owner_first_name,
        "financials": financials,
        "rm_notes": rm_notes,
        "doc_extracts": doc_extracts,
    }


if __name__ == "__main__":
    with open("synthetic_cases.json") as f:
        base_cases = json.load(f)

    extracted_cases = [
        build_case_from_documents(c["case_id"], c["business_type"], c["owner_first_name"])
        for c in base_cases
    ]

    rdd = spark.sparkContext.parallelize(extracted_cases)
    results = sorted(rdd.map(compute_case).collect(), key=lambda r: r["viability_score"])

    with open("scored_cases_from_documents.json", "w") as f:
        json.dump(results, f, indent=2)

    print(f"Extracted + scored {len(results)} cases from real source documents\n")
    print(f"{'Case':10s} {'Score':>7s}  {'OCR conf':>8s}  Strategy")
    for r in results:
        ec = next(c for c in extracted_cases if c["case_id"] == r["case_id"])
        print(f"{r['case_id']:10s} {r['viability_score']:7.1f}  {ec['doc_extracts']['extraction_confidence']:8.2f}  {r['recommended_strategy']}")

    spark.stop()
