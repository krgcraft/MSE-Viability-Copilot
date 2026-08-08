"""
MSE Viability Copilot - Scoring Engine (PySpark driver script)

Creates the SparkSession and runs the pure scoring logic (scoring_logic.py)
across the case set via RDD.map(). This is the same distributed pattern
that would run over a real portfolio of thousands of cases.
"""
import json
from pyspark.sql import SparkSession
from scoring_logic import compute_case

spark = SparkSession.builder.appName("MSEViabilityCopilot").master("local[*]").getOrCreate()
spark.sparkContext.setLogLevel("ERROR")

if __name__ == "__main__":
    with open("synthetic_cases.json") as f:
        cases = json.load(f)

    rdd = spark.sparkContext.parallelize(cases)
    results = rdd.map(compute_case).collect()
    results_sorted = sorted(results, key=lambda r: r["viability_score"])

    with open("scored_cases.json", "w") as f:
        json.dump(results_sorted, f, indent=2)

    print(f"Scored {len(results_sorted)} cases -> scored_cases.json\n")
    for r in results_sorted:
        print(f"{r['case_id']} | {r['business_type']:20s} | score={r['viability_score']:5.1f} | {r['recommended_strategy']}")

    spark.stop()
