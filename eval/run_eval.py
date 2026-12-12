"""Run the baseline or the improved pipeline on the question set.

Usage:
  python eval\\run_eval.py               baseline, dev questions
  python eval\\run_eval.py --improved    improved pipeline, dev questions
Add --final-test only for the one-time held-out run (SOP-8.2).
"""
import json
import re
import statistics
import sys
import time

sys.path.insert(0, "src")
from profiler import load_csv, profile_dataframe, profile_to_text
from llm_client import ask_llm
from sandbox import run_code
from pipeline import answer_question

FILES = {
    "online_retail": "data/online_retail_sample.csv",
    "student": "data/student_performance.csv",
    "olist": "data/olist_sales_sample.csv",
}
RUNS = 3
PAUSE = 1.5


def build_baseline_prompt(question, columns):
    return (
        "You are given a pandas DataFrame named df with these columns: "
        + ", ".join(columns)
        + ".\nWrite Python pandas code that answers the question below. "
        "Do not import anything. Store the final answer in a variable named result. "
        "Reply with code only.\n\nQuestion: " + question
    )


def extract_code(text):
    match = re.search(r"```(?:python)?\s*(.*?)```", text, re.DOTALL)
    return (match.group(1) if match else text).strip()


def is_correct(result, truth):
    if isinstance(truth, str):
        return str(result).strip().lower() == truth.strip().lower()
    try:
        value = float(result)
    except (TypeError, ValueError):
        return False
    tolerance = 0.01 if abs(truth) < 1 else abs(truth) * 0.01
    return abs(value - truth) <= tolerance


def ask_with_retry(prompt):
    for attempt in range(3):
        try:
            return ask_llm(prompt)
        except Exception as e:
            print("  LLM error:", str(e)[:80])
            time.sleep(5)
    return ""


def run_baseline(q, df):
    start = time.time()
    reply = ask_with_retry(build_baseline_prompt(q["question"], list(df.columns)))
    code = extract_code(reply)
    ok, result = run_code(code, df)
    return ok, result, code, time.time() - start, 1


def run_improved(q, df, profile_text):
    out = answer_question(q["question"], df, profile_text, use_cache=False)
    result = out["answer"] if out["ok"] else out.get("error", "unsure")
    return out["ok"], result, out["code"], out["latency"], out["attempts"]


def main():
    mode = "improved" if "--improved" in sys.argv else "baseline"
    split = "test" if "--final-test" in sys.argv else "dev"
    if "--split" in sys.argv:
        split = sys.argv[sys.argv.index("--split") + 1]
    with open("eval/questions.json", encoding="utf-8") as f:
        questions = [q for q in json.load(f) if q["split"] == split]
    data = {name: load_csv(path) for name, path in FILES.items()}
    profiles = {name: profile_to_text(profile_dataframe(df)) for name, df in data.items()}

    records = []
    for q in questions:
        df = data[q["dataset"]]
        for run in range(RUNS):
            if mode == "improved":
                ok, result, code, latency, attempts = run_improved(q, df, profiles[q["dataset"]])
            else:
                ok, result, code, latency, attempts = run_baseline(q, df)
            correct = bool(ok and is_correct(result, q["answer"]))
            records.append({"id": q["id"], "run": run, "ran": ok, "correct": correct,
                            "attempts": attempts, "latency": round(latency, 2),
                            "truth": q["answer"], "result": result, "code": code})
            print(q["id"], "run", run, "ran" if ok else "ERROR",
                  "CORRECT" if correct else "wrong", f"{latency:.1f}s",
                  "tries", attempts, "->", str(result)[:60])
            time.sleep(PAUSE)

    n = len(records)
    print("\nSplit:", split, "|", mode, "| runs:", n)
    print("Accuracy:", round(100 * sum(r["correct"] for r in records) / n, 1), "%")
    print("Execution success:", round(100 * sum(r["ran"] for r in records) / n, 1), "%")
    print("Median latency:", round(statistics.median(r["latency"] for r in records), 1), "s")
    with open(f"eval/results_{mode}_{split}.json", "w", encoding="utf-8") as f:
        json.dump(records, f, indent=2, default=str)


if __name__ == "__main__":
    main()