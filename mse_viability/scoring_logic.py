"""
MSE Viability Copilot - pure scoring logic.

Deliberately has ZERO Spark session code in this module. Spark serializes
this file to worker processes when used in an RDD.map() - if it created a
SparkSession at import time, that line would also run on the worker, which
Spark disallows (SparkContext is driver-only). Keeping the SparkSession
creation in the driver script (scoring_engine.py / pipeline.py) and the pure
logic here is the correct pattern for PySpark UDFs/RDD transformations.
"""

WEIGHTS = {
    "net_position": 30,
    "revenue_trend": 20,
    "missed_payments": 25,
    "overdraft_util": 15,
    "doc_risk_flags": 10,
}


def score_net_position(net_position, monthly_revenue):
    if monthly_revenue <= 0:
        return 0.0
    ratio = net_position / monthly_revenue
    if ratio >= 0.05:
        return 1.0
    if ratio >= 0:
        return 0.6
    if ratio >= -0.1:
        return 0.3
    return 0.0


def score_revenue_trend(trend):
    return {"recovering": 1.0, "stable": 0.8, "volatile": 0.4, "declining": 0.1}.get(trend, 0.5)


def score_missed_payments(missed):
    if missed == 0:
        return 1.0
    if missed <= 1:
        return 0.7
    if missed <= 2:
        return 0.4
    return 0.1


def score_overdraft(util_pct):
    if util_pct < 30:
        return 1.0
    if util_pct < 60:
        return 0.6
    if util_pct < 85:
        return 0.3
    return 0.05


def score_doc_flags(extract_summary, confidence):
    adverse_keywords = ["bounced", "final notice", "arrears", "cannot pay", "closing"]
    flagged = any(k in extract_summary.lower() for k in adverse_keywords)
    if not flagged:
        return 1.0
    return max(0.0, 1.0 - confidence)


def compute_case(case: dict) -> dict:
    fin = case["financials"]
    doc = case["doc_extracts"]

    factor_scores = {
        "net_position": score_net_position(fin["net_monthly_position"], fin["monthly_revenue"]),
        "revenue_trend": score_revenue_trend(fin["revenue_trend"]),
        "missed_payments": score_missed_payments(fin["missed_payments_last_6m"]),
        "overdraft_util": score_overdraft(fin["overdraft_utilisation_pct"]),
        "doc_risk_flags": score_doc_flags(doc["extracted_summary"], doc["extraction_confidence"]),
    }

    contributions = {k: round(v * WEIGHTS[k], 1) for k, v in factor_scores.items()}
    total_score = round(sum(contributions.values()), 1)

    reasons = []
    if factor_scores["missed_payments"] < 0.5:
        reasons.append("recent missed payments indicate active repayment stress")
    if factor_scores["net_position"] < 0.5:
        reasons.append("business is at or below break-even after loan repayments")
    if factor_scores["revenue_trend"] < 0.5:
        reasons.append("revenue trend is declining or volatile")
    if factor_scores["doc_risk_flags"] < 0.5:
        reasons.append("adverse signals found in submitted documents")
    if factor_scores["overdraft_util"] < 0.4:
        reasons.append("overdraft utilisation is high, limited liquidity buffer")

    if total_score >= 75:
        strategy = "Monitor - no intervention needed"
        strategy_reason = "Strong financial position across all factors; standard monitoring is sufficient."
    elif total_score >= 55:
        strategy = "Light-touch support - proactive check-in"
        strategy_reason = "Generally stable but with " + (reasons[0] if reasons else "some softness") + "; a check-in call is proportionate."
    elif total_score >= 35:
        strategy = "Forbearance / repayment restructure"
        strategy_reason = "Clear signs of stress (" + "; ".join(reasons[:2]) + ") but business shows ongoing viability; restructuring the repayment schedule is proportionate."
    else:
        strategy = "Refer to specialist debt support team"
        strategy_reason = "Multiple compounding risk factors (" + "; ".join(reasons) + "); needs specialist assessment beyond RM-level intervention."

    return {
        "case_id": case["case_id"],
        "business_type": case["business_type"],
        "owner_first_name": case["owner_first_name"],
        "viability_score": total_score,
        "factor_contributions": contributions,
        "factor_weights": WEIGHTS,
        "recommended_strategy": strategy,
        "strategy_reason": strategy_reason,
        "risk_reasons": reasons,
        "inputs_used": {
            "financials": fin,
            "rm_notes": case["rm_notes"],
            "doc_extracts": doc,
        },
    }
