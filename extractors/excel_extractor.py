"""Real extraction from the client financial workbook (.xlsx) using openpyxl."""
from openpyxl import load_workbook

FIELD_MAP = {
    "Monthly Revenue (GBP)": "monthly_revenue",
    "Revenue Trend": "revenue_trend",
    "Monthly Expenses (GBP)": "monthly_expenses",
    "Net Monthly Position (GBP)": "net_monthly_position",
    "Outstanding Loan Balance (GBP)": "loan_balance",
    "Monthly EMI (GBP)": "monthly_emi",
    "Missed Payments (last 6 months)": "missed_payments_last_6m",
    "Overdraft Utilisation (%)": "overdraft_utilisation_pct",
}


def extract_financials(xlsx_path: str) -> dict:
    wb = load_workbook(xlsx_path, data_only=True)
    ws = wb.active
    result = {}
    for row in ws.iter_rows(values_only=True):
        if not row or row[0] is None:
            continue
        label, value = row[0], row[1] if len(row) > 1 else None
        if label in FIELD_MAP:
            result[FIELD_MAP[label]] = value
    missing = set(FIELD_MAP.values()) - set(result.keys())
    if missing:
        raise ValueError(f"Excel extraction incomplete, missing fields: {missing}")
    return result


if __name__ == "__main__":
    import sys, json
    print(json.dumps(extract_financials(sys.argv[1]), indent=2))
