import json

with open("eval/results_baseline_test_b.json", encoding="utf-8") as f:
    records = json.load(f)
for r in records:
    if not r["correct"]:
        print(r["id"], "run", r["run"], "| ran:", r["ran"], "| truth:", r["truth"])
        print("  result:", str(r["result"])[:100])
        print("  code:", r["code"][:400].replace("\n", " | "))