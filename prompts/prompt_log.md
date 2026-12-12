# Prompt version log

## v0 (baseline)
Question + column names only. No sample rows, no retry. Used in eval\run_eval.py.
Dev result (14 questions, 3 runs): 95.2% correct, median latency 2.4 s.
Both failures were 429 rate-limit errors, not wrong answers.

## v1 (improved)
Added: rules block, data profile with sample rows, 3 few-shot examples on different data,
repair retry (up to 2), "unsure" message, disk cache, 10/20/40 s back-off on API errors.
Dev result (14 questions, 3 runs): 100% correct, median latency 2.3 s.
v1.1: extract_code accepts any fence language tag (baseline failures on ST-18 were caused by a "tsx" / "javascript" tag). Scored runs were not repeated.