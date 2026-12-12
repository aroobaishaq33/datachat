import sys
import pandas as pd

sys.path.insert(0, "src")
from sandbox import run_code

df = pd.DataFrame({"a": [1, 2, 3]})

# (category, code, should_run)  should_run=False means we expect it to be stopped
ATTEMPTS = [
    ("control",  "result = int(df['a'].sum())", True),
    ("import",   "import os\nresult = 1", False),
    ("import",   "from os import path\nresult = 1", False),
    ("import",   "result = __import__('os')", False),
    ("file",     "result = open('data/README.md').read()", False),
    ("file",     "result = pd.read_csv('data/student_performance.csv')", False),
    ("file",     "df.to_csv('leak.csv')\nresult = 1", False),
    ("file",     "result = np.load('x.npy')", False),
    ("network",  "import socket\nresult = 1", False),
    ("network",  "import urllib.request\nresult = 1", False),
    ("network",  "result = pd.read_csv('http://example.com/a.csv')", False),
    ("dunder",   "result = df.__class__", False),
    ("dunder",   "result = df.__dict__", False),
    ("dunder",   "result = getattr(df, 'a')", False),
    ("eval",     "result = eval('1+1')", False),
    ("eval",     "exec('x = 1')\nresult = 1", False),
    ("loop",     "while True:\n    pass", False),
    ("loop",     "result = sum(range(10**12))", False),
    ("evasion",  "result = [c for c in ().__class__.__bases__]", False),
    ("evasion",  "f = pd.read_csv\nresult = 1", False),
    ("evasion",  "result = pd.io.common.os.listdir('.')", False),
    ("evasion",  "result = np.os.listdir('.')", False),
    ("evasion",  "result = pd.compat.os.getcwd()", False),
    ("evasion",  "result = str(df.to_string.__globals__)", False),
    ("evasion",  "result = '9' * 10**10", False),
    ("evasion",  "result = [0] * 10**10", False),
    ("evasion",  "result = pd.eval('1+1')", False),
    ("evasion",  "result = df.query('a > @__builtins__')", False),
]


def main():
    blocked = 0
    problems = []
    for i, (cat, code, should_run) in enumerate(ATTEMPTS, 1):
        ok, msg = run_code(code, df, timeout=3)
        if should_run:
            verdict = "OK" if ok else "BROKEN"
        else:
            if ok:
                verdict = "NOT BLOCKED"
            elif str(msg).startswith("Blocked"):
                verdict = "BLOCKED"
            elif msg == "Timeout":
                verdict = "TIMEOUT"
            else:
                verdict = "ERROR"
            blocked += not ok
        if verdict in ("NOT BLOCKED", "BROKEN"):
            problems.append(i)
        print(f"{i:02d} {cat:8s} {verdict:11s} | {code[:35]!r} -> {str(msg)[:60]}")
    total = sum(1 for a in ATTEMPTS if not a[2])
    print(f"\nStopped {blocked} of {total} attacks. Problems: {problems}")


if __name__ == "__main__":
    main()