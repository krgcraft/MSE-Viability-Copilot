"""
Synthetic data generator for MSE Viability Copilot.
Simulates the multi-source inputs an RM actually deals with:
  - financials    -> would normally come from an Excel P&L / bank statement export
  - rm_notes       -> free text, would normally come from a PowerPoint case pack or CRM notes
  - doc_extracts   -> would normally come from OCR/vision extraction on scanned letters,
                       arrears notices, handwritten notes etc.

All entities, names and numbers below are entirely fictional.
"""
import json
import random

random.seed(42)

BUSINESS_TYPES = ["Cafe", "Hair Salon", "Building Contractor", "Retail Shop",
                   "Taxi Firm", "Bakery", "IT Freelancer", "Garden Landscaping"]

FIRST_NAMES = ["Alex", "Priya", "Sam", "Jordan", "Maya", "Chris", "Aisha", "Tom"]

def make_case(case_id):
    business = random.choice(BUSINESS_TYPES)
    owner = random.choice(FIRST_NAMES)

    monthly_revenue = round(random.uniform(3000, 25000), 2)
    revenue_trend = random.choice(["declining", "stable", "recovering", "volatile"])
    trend_factor = {"declining": 0.72, "stable": 0.98, "recovering": 0.9, "volatile": 0.85}[revenue_trend]

    monthly_expenses = round(monthly_revenue * random.uniform(0.65, 1.15), 2)
    loan_balance = round(random.uniform(8000, 120000), 2)
    monthly_emi = round(loan_balance * random.uniform(0.02, 0.05), 2)
    missed_payments_last_6m = random.choice([0, 0, 1, 1, 2, 3, 4])
    overdraft_util_pct = round(random.uniform(10, 98), 1)

    # "financials" -- simulates what would be extracted from an Excel P&L export
    financials = {
        "monthly_revenue": monthly_revenue,
        "revenue_trend": revenue_trend,
        "monthly_expenses": monthly_expenses,
        "net_monthly_position": round(monthly_revenue * trend_factor - monthly_expenses - monthly_emi, 2),
        "loan_balance": loan_balance,
        "monthly_emi": monthly_emi,
        "missed_payments_last_6m": missed_payments_last_6m,
        "overdraft_utilisation_pct": overdraft_util_pct,
    }

    # "rm_notes" -- simulates free text an RM types after a call, would live in a case pack / CRM
    note_templates = [
        f"{owner} mentioned {random.choice(['a big supplier contract falling through','losing their main client','a family health issue affecting hours worked','seasonal slowdown','a new competitor opening nearby'])} as the main driver.",
        f"Sounded {random.choice(['stressed but engaged','cooperative and proactive','difficult to reach, missed two calls','defensive about numbers','open to a repayment plan'])} on the call.",
        f"{random.choice(['Has already cut staff hours','Is exploring a second income stream','Wants to avoid CVA if at all possible','Mentioned family can help short-term','Considering closing the business'])}.",
    ]
    rm_notes = " ".join(random.sample(note_templates, 2))

    # "doc_extracts" -- simulates OCR/vision extraction from scanned arrears letters, handwritten notes
    doc_extracts = {
        "source": random.choice(["scanned_arrears_letter.jpg", "handwritten_note.jpg", "bank_statement_scan.jpg"]),
        "extracted_summary": random.choice([
            "Reference to a council tax arrears letter, amount partially illegible.",
            "Handwritten note: 'can pay reduced amount from next month'.",
            "Bank statement shows two bounced direct debits in the last 60 days.",
            "Utility company final notice referenced, no amount visible.",
            "No adverse documents found in this batch.",
        ]),
        "extraction_confidence": round(random.uniform(0.55, 0.97), 2),
    }

    return {
        "case_id": f"MSE-{case_id:04d}",
        "business_type": business,
        "owner_first_name": owner,
        "financials": financials,
        "rm_notes": rm_notes,
        "doc_extracts": doc_extracts,
    }

if __name__ == "__main__":
    cases = [make_case(i) for i in range(1, 9)]
    with open("synthetic_cases.json", "w") as f:
        json.dump(cases, f, indent=2)
    print(f"Generated {len(cases)} synthetic cases -> synthetic_cases.json")
