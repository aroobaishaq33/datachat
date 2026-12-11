"""Improved DataChat pipeline (prompt version v1).

Profile text + sample rows + few-shot examples -> LLM writes pandas code ->
sandboxed run -> repair retry with the error message -> "unsure" message.
Replies are cached on disk; 429 errors are retried with a longer back-off.
"""
import hashlib
import os
import re
import sys
import time

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from llm_client import ask_llm, MODEL
from profiler import profile_dataframe, profile_to_text
from sandbox import run_code

PROMPT_VERSION = "v1"
CACHE_DIR = "cache"
BACKOFF = [10, 20, 40]
MAX_REPAIRS = 2
UNSURE = ("I'm not sure about this answer. Please rephrase the question "
          "or check the column names.")

RULES = """You are a careful data analyst. A pandas DataFrame named df is already loaded.
pd (pandas) and np (numpy) are available. Date columns are already datetime.

Rules:
- Write Python code only. Do not import anything. Do not read or write files.
- Do not use open, eval, exec, getattr, type, or names starting with double underscores.
- Store the final answer in a variable named result.
- result must be a single number or a single text value, not a table.
- Use only column names that appear in the column list below. Never invent columns.
- If the question gives a rule (for example to ignore returns), apply it before calculating.
- Revenue means quantity times unit price when no revenue column exists.
- Months are returned as text in YYYY-MM format. Whole-number IDs are returned as int.
- Missing values: drop them only when the question needs the column.
- Keep the code short. Reply with one code block and nothing else."""

EXAMPLES = """Examples (different data, to show the style):

Question: What is the total of the amount column for region North?
````python
result = df[df["region"] == "North"]["amount"].sum()
````

Question: Which category has the highest average score among categories with at least 20 rows?
````python
g = df.groupby("category")["score"].agg(["count", "mean"])
result = g[g["count"] >= 20]["mean"].idxmax()
````

Question: Which month (YYYY-MM) had the biggest drop in total sales compared with the month before?
````python
m = df.groupby(df["date"].dt.to_period("M").astype(str))["sales"].sum()
result = m.diff().idxmin()
```"""


def build_prompt(question, profile_text):
    return (RULES + "\n\n" + EXAMPLES + "\n\nData profile:\n" + profile_text
            + "\n\nQuestion: " + question + "\nCode:")


def build_repair_prompt(prompt, code, error):
    return (prompt + "\n\nYour previous code:\n```python\n" + code
            + "\n```\nIt failed with this error: " + error
            + "\nFix the code. Reply with the corrected code block only.")


def extract_code(text):
    match = re.search(r"```(?:python)?\s*(.*?)```", text, re.DOTALL)
    return (match.group(1) if match else text).strip()


def call_llm(prompt, use_cache=True):
    """Ask the model, using the disk cache and a longer back-off on errors."""
    key = hashlib.sha256((MODEL + PROMPT_VERSION + prompt).encode()).hexdigest()
    path = os.path.join(CACHE_DIR, key + ".txt")
    if use_cache and os.path.exists(path):
        with open(path, encoding="utf-8") as f:
            return f.read()
    last_error = None
    for wait in [0] + BACKOFF:
        if wait:
            time.sleep(wait)
        try:
            text = ask_llm(prompt)
            if use_cache:
                os.makedirs(CACHE_DIR, exist_ok=True)
                with open(path, "w", encoding="utf-8") as f:
                    f.write(text)
            return text
        except Exception as e:
            last_error = e
    raise RuntimeError(f"LLM unavailable: {str(last_error)[:100]}")


def answer_question(question, df, profile_text=None, use_cache=True):
    """Return a dict with ok, answer, code, attempts, latency and message."""
    start = time.time()
    if profile_text is None:
        profile_text = profile_to_text(profile_dataframe(df))
    prompt = build_prompt(question, profile_text)
    code, error = "", ""
    for attempt in range(1, MAX_REPAIRS + 2):
        try:
            reply = call_llm(prompt, use_cache)
        except RuntimeError as e:
            error = str(e)
            break
        code = extract_code(reply)
        ok, value = run_code(code, df)
        if ok:
            return {"ok": True, "answer": value, "code": code, "attempts": attempt,
                    "latency": round(time.time() - start, 2), "message": ""}
        error = str(value)
        prompt = build_repair_prompt(build_prompt(question, profile_text), code, error)
    return {"ok": False, "answer": None, "code": code, "attempts": attempt,
            "latency": round(time.time() - start, 2),
            "message": UNSURE, "error": error}


if __name__ == "__main__":
    from profiler import load_csv
    data = load_csv("data/student_performance.csv")
    out = answer_question("How many students are in the data?", data)
    print(out)
