"""Compare accepted source and CSV results with exported Oracle and Power BI results."""
import csv
import json
from decimal import Decimal
from pathlib import Path

REPORTS = Path(__file__).resolve().parents[1] / "reports"
TOLERANCE = Decimal("0.001")
CENT = Decimal("0.01")


def records(name):
    with (REPORTS / name).open(encoding="utf-8-sig", newline="") as file:
        sample = file.read(2048)
        file.seek(0)
        delimiter = "\t" if "\t" in sample.splitlines()[0] else ","
        for row in csv.DictReader(file, delimiter=delimiter):
            yield {key.strip().strip("[]").lower(): (value or "").strip()
                   for key, value in row.items() if key is not None}


def result(rows, fields):
    mapped = {}
    for row in rows:
        key = tuple(row[field] for field in fields)
        if key in mapped:
            raise ValueError(f"Duplicate reconciliation key: {key}")
        mapped[key] = Decimal(row["total_sales"].replace(",", "")).quantize(CENT)
    return mapped


def compare(total, monthly, products, baseline):
    rows, sales = int(total["row_count"]), Decimal(total["total_sales"].replace(",", ""))
    source = Decimal(str(baseline["accepted_source_sales"]))
    fraction = abs(sales - source) / source
    checks = {
        "row_count": rows, "total_sales": float(sales),
        "variance_pct": float(fraction * 100),
        "row_count_matches": rows == baseline["row_count"],
        "sales_within_0_1_pct": fraction <= TOLERANCE,
        "monthly_matches": monthly == result(records("monthly_sales.csv"), ["month"]),
        "top_10_matches": products == result(records("top10_products.csv"), ["product_category", "product_name"]),
    }
    checks["status"] = "PASS" if all(checks[k] for k in (
        "row_count_matches", "sales_within_0_1_pct", "monthly_matches", "top_10_matches"
    )) else "FAIL"
    return checks


def main():
    baseline = json.loads((REPORTS / "csv_validation.json").read_text())
    systems = {"oracle": {"status": "PENDING"}, "power_bi": {"status": "PENDING"}}
    if all((REPORTS / name).exists() for name in ("oracle_totals.csv", "oracle_monthly.csv", "oracle_top10.csv")):
        systems["oracle"] = compare(next(records("oracle_totals.csv")),
                                    result(records("oracle_monthly.csv"), ["month"]),
                                    result(records("oracle_top10.csv"), ["product_category", "product_name"]),
                                    baseline)
    if (REPORTS / "powerbi_validation.csv").exists():
        rows = list(records("powerbi_validation.csv"))
        systems["power_bi"] = compare(next(row for row in rows if row["check"] == "total"),
                                      result((row for row in rows if row["check"] == "month"), ["key1"]),
                                      result((row for row in rows if row["check"] == "product"), ["key1", "key2"]),
                                      baseline)
    statuses = [baseline["status"], *(v["status"] for v in systems.values())]
    overall = "FAIL" if "FAIL" in statuses else "PENDING" if "PENDING" in statuses else "PASS"
    report = {"status": overall, "accepted_source_sales": baseline["accepted_source_sales"],
              "raw_row_count": baseline["raw_row_count"], "clean_row_count": baseline["row_count"], **systems}
    text = json.dumps(report, indent=2) + "\n"
    (REPORTS / "reconciliation.json").write_text(text, encoding="utf-8")
    print(text, end="")
    if overall == "FAIL":
        raise SystemExit(1)


if __name__ == "__main__":
    main()
