import json
import sys
import pandas as pd

sys.path.insert(0, "src")
from sandbox import run_code
from profiler import convert_date_columns

FILES = [
    "eval/results_improved_dev.json",
    "eval/results_improved_test.json",
    "eval/results_improved_test_b.json",
]

DATA = {
    "OR": "data/online_retail_sample.csv",
    "ST": "data/student_performance.csv",
    "OL": "data/olist_sales_sample.csv",
}

frames = {}
for key, path in DATA.items():
    frames[key] = convert_date_columns(pd.read_csv(path))


def main():
    total = 0
    blocked = 0
    failed = 0
    for path in FILES:
        with open(path, encoding="utf-8") as f:
            records = json.load(f)
        for r in records:
            code = r.get("code") or ""
            if not code.strip():
                continue
            total += 1
            df = frames[r["id"][:2]]
            ok, msg = run_code(code, df)
            if not ok and str(msg).startswith("Blocked"):
                blocked += 1
                print("BLOCKED", r["id"], "run", r["run"], "->", msg)
            elif not ok:
                failed += 1
                print("FAILED ", r["id"], "run", r["run"], "->", str(msg)[:80])
    print(f"\nChecked {total} code snippets.")
    print(f"Blocked by the new sandbox: {blocked}")
    print(f"Failed for other reasons: {failed}")


if __name__ == "__main__":
    main()