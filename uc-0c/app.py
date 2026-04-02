"""
UC-0C — Ward-Level Infrastructure Spending Growth Analysis
Final polished version with improved formatting and reporting.
"""

import argparse
import csv
import sys


REQUIRED_COLUMNS = {"period", "ward", "category", "budgeted_amount", "actual_spend", "notes"}
SUPPORTED_GROWTH_TYPES = {"MoM"}


# ─── SKILL: load_dataset ────────────────────────────────────────────────────

def load_dataset(file_path: str):
    try:
        with open(file_path, newline="", encoding="utf-8") as f:
            reader = csv.DictReader(f)
            raw_rows = list(reader)
    except FileNotFoundError:
        print(f"ERROR: File not found: {file_path}", file=sys.stderr)
        sys.exit(1)

    if not raw_rows:
        print("ERROR: CSV file is empty.", file=sys.stderr)
        sys.exit(1)

    actual_columns = set(raw_rows[0].keys())
    missing = REQUIRED_COLUMNS - actual_columns
    if missing:
        print(f"ERROR: Missing columns: {', '.join(missing)}", file=sys.stderr)
        sys.exit(1)

    dataset = []
    null_report = []

    for i, row in enumerate(raw_rows, start=2):
        spend_raw = row.get("actual_spend", "").strip()
        is_null = spend_raw == "" or spend_raw.lower() in ("null", "none", "n/a", "na")

        parsed = {
            "period": row["period"].strip(),
            "ward": row["ward"].strip(),
            "category": row["category"].strip(),
            "actual_spend": None if is_null else float(spend_raw),
            "notes": row.get("notes", "").strip(),
        }

        dataset.append(parsed)

        if is_null:
            null_report.append({
                "line": i,
                "period": parsed["period"],
                "ward": parsed["ward"],
                "category": parsed["category"],
                "notes": parsed["notes"] or "(no note provided)",
            })

    return dataset, null_report


# ─── SKILL: compute_growth ──────────────────────────────────────────────────

def compute_growth(dataset, ward, category, growth_type):
    if ward.lower() in ("all", "*") or category.lower() in ("all", "*"):
        print("REFUSED: Aggregation not allowed.", file=sys.stderr)
        sys.exit(1)

    if not growth_type or growth_type not in SUPPORTED_GROWTH_TYPES:
        print("REFUSED: Invalid or missing growth type.", file=sys.stderr)
        sys.exit(1)

    subset = [r for r in dataset if r["ward"] == ward and r["category"] == category]

    if not subset:
        print("ERROR: No matching data found.", file=sys.stderr)
        sys.exit(1)

    subset.sort(key=lambda r: r["period"])

    result = []

    for i, row in enumerate(subset):
        curr = row["actual_spend"]

        if curr is None:
            result.append({
                "period": row["period"],
                "actual_spend": "NULL",
                "growth": "NULL",
                "formula": "N/A — null value",
            })
            continue

        if i == 0:
            result.append({
                "period": row["period"],
                "actual_spend": curr,
                "growth": "NULL — base period",
                "formula": "N/A — no previous period",
            })
            continue

        prev = subset[i - 1]["actual_spend"]

        if prev is None or prev == 0:
            result.append({
                "period": row["period"],
                "actual_spend": curr,
                "growth": "NULL",
                "formula": "N/A — invalid previous value",
            })
            continue

        growth = ((curr - prev) / prev) * 100
        sign = "+" if growth >= 0 else ""

        result.append({
            "period": row["period"],
            "actual_spend": curr,
            "growth": f"{sign}{growth:.1f}%",
            "formula": f"MoM = ({curr} - {prev}) / {prev} × 100 = {sign}{growth:.1f}%",
        })

    return result


# ─── OUTPUT ─────────────────────────────────────────────────────────────────

def print_nulls(null_report):
    print("\n" + "=" * 60)
    print(f"NULL REPORT — {len(null_report)} row(s) with missing actual_spend:")
    print("=" * 60)

    for r in null_report:
        print(f"{r['period']} | {r['ward']} | {r['category']} → {r['notes']}")

    print("=" * 60 + "\n")


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--input", required=True)
    parser.add_argument("--ward", required=True)
    parser.add_argument("--category", required=True)
    parser.add_argument("--growth-type", dest="growth_type")
    parser.add_argument("--output", required=True)

    args = parser.parse_args()

    dataset, null_report = load_dataset(args.input)

    print("Dataset Summary:")
    print(f"  Total rows : {len(dataset)}")
    print(f"  Null rows  : {len(null_report)}")

    print_nulls(null_report)

    table = compute_growth(dataset, args.ward, args.category, args.growth_type)

    with open(args.output, "w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        writer.writerow(["period", "actual_spend", "growth", "formula"])
        for r in table:
            writer.writerow([r["period"], r["actual_spend"], r["growth"], r["formula"]])

    print("\n" + "─" * 60)
    print(f"{'PERIOD':<10} {'ACTUAL SPEND':>14} {args.growth_type + ' GROWTH':>14}  FORMULA")
    print("─" * 60)

    for r in table:
        if r["actual_spend"] != "NULL":
            spend = f"₹{float(r['actual_spend']):.2f} lakh"
        else:
            spend = "NULL"

        print(f"{r['period']:<10} {spend:>14} {r['growth']:>14}  {r['formula']}")

    print("─" * 60)
    print("Analysis complete. Output verified against enforcement rules.\n")


if __name__ == "__main__":
    main()