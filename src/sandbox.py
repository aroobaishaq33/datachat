"""Run LLM-written pandas code in a restricted subprocess.

Basic protections: no imports, no open/eval/exec, no dunder access,
no file or network functions, and a timeout. Hardened further by tests.
"""
import ast
import builtins
import multiprocessing as mp
import os

import numpy as np
import pandas as pd

TIMEOUT = 10

_SAFE_NAMES = [
    "abs", "all", "any", "bool", "dict", "enumerate", "filter", "float",
    "int", "isinstance", "len", "list", "map", "max", "min", "range",
    "reversed", "round", "set", "slice", "sorted", "str", "sum", "tuple",
    "zip", "True", "False", "None", "Exception", "ValueError", "KeyError",
]
SAFE_BUILTINS = {n: getattr(builtins, n) for n in _SAFE_NAMES}

BLOCKED_NAMES = {
    "open", "exec", "eval", "compile", "__import__", "input", "globals",
    "locals", "vars", "getattr", "setattr", "delattr", "breakpoint",
    "exit", "quit", "help", "dir", "type",
}
BLOCKED_ATTRS = {
    "read_csv", "read_excel", "read_json", "read_pickle", "read_parquet",
    "read_html", "read_sql", "read_table", "read_clipboard", "read_fwf",
    "to_csv", "to_excel", "to_json", "to_pickle", "to_parquet", "to_html",
    "to_sql", "to_clipboard", "to_feather", "load", "save", "savetxt",
    "loadtxt", "fromfile", "tofile", "system", "popen",
}
BLOCKED_ATTRS |= {
    "io", "os", "sys", "subprocess", "environ", "getenv", "listdir",
    "scandir", "walk", "modules", "eval", "core", "compat", "testing", "_libs",
}


def check_code(code):
    """Raise ValueError if the code uses anything not allowed."""
    tree = ast.parse(code)
    for node in ast.walk(tree):
        if isinstance(node, (ast.Import, ast.ImportFrom)):
            raise ValueError("imports are not allowed")
        if isinstance(node, ast.Name) and node.id in BLOCKED_NAMES:
            raise ValueError(f"name '{node.id}' is not allowed")
        if isinstance(node, ast.Attribute):
            if node.attr.startswith("__") or node.attr in BLOCKED_ATTRS:
                raise ValueError(f"attribute '{node.attr}' is not allowed")


def _simplify(value):
    if isinstance(value, np.generic):
        return value.item()
    if isinstance(value, (int, float, str, bool)):
        return value
    return str(value)[:2000]


def _worker(code, df, queue):
    os.environ.pop("GEMINI_API_KEY", None)
    try:
        env = {"__builtins__": SAFE_BUILTINS, "pd": pd, "np": np, "df": df}
        exec(code, env)
        if "result" not in env:
            queue.put(("error", "Code did not set a variable named result"))
        else:
            queue.put(("ok", _simplify(env["result"])))
    except Exception as e:
        queue.put(("error", f"{type(e).__name__}: {e}"))


def run_code(code, df, timeout=TIMEOUT):
    """Return (ok, value_or_error_message)."""
    try:
        check_code(code)
    except (SyntaxError, ValueError) as e:
        return False, f"Blocked: {e}"
    queue = mp.Queue()
    proc = mp.Process(target=_worker, args=(code, df, queue))
    proc.start()
    proc.join(timeout)
    if proc.is_alive():
        proc.terminate()
        proc.join()
        return False, "Timeout"
    try:
        status, value = queue.get(timeout=2)
    except Exception:
        return False, "No result returned"
    return status == "ok", value


if __name__ == "__main__":
    demo = pd.DataFrame({"a": [1, 2, 3]})
    tests = [
        ("result = int(df['a'].sum())", True),
        ("import os\nresult = 1", False),
        ("result = open('x.txt').read()", False),
        ("result = pd.read_csv('x.csv')", False),
        ("while True:\n    pass", False),
        ("result = df.__class__", False),
    ]
    for code, expect_ok in tests:
        ok, out = run_code(code, demo, timeout=3)
        print("PASS" if ok == expect_ok else "FAIL", repr(code[:32]), "->", out)