# Error analysis

There were 12 failed runs across 5 different questions: ST-03, OR-12, OR-21, ST-18 and OL-18. This is fewer than 10 distinct failed questions.

Failed runs:
- Baseline dev: 2
- Baseline test-B: 7
- Improved test-B: 3

The original model replies were not saved. Therefore, some explanations below describe the most likely cause rather than a confirmed cause.

## ST-03 (baseline, dev, 1 of 3 runs failed)

- **Question:** Which sex has the higher average G3?
- **True answer:** M
- **System returned:** "Code did not set a variable named result" (the code was empty).
- **Cause:** Most likely the model call failed and returned an empty reply. The failed run took 17.77 seconds, compared with 2.35 seconds and 7.97 seconds for the two successful runs.
- **What it shows:** This was not an incorrect pandas calculation because no code was executed. The model call most likely failed even after 3 tries.

## OR-12 (baseline, dev, 1 of 3 runs failed)

- **Question:** Which customer (CustomerID, as a whole number) has the highest total revenue (ignore returns and rows with zero price)?
- **True answer:** 12346
- **System returned:** "Code did not set a variable named result" (the code was empty).
- **Cause:** Most likely the same empty-reply problem as ST-03. This run took 17.76 seconds, while the other two runs produced correct answers.
- **What it shows:** Two different questions failed in the same way. This suggests the problem is related to the model call rather than the questions themselves.

## OR-21 (baseline, test-B, 2 of 3 runs failed)

- **Question:** For each month, average the revenue of that month and the two months before it. The window ending in which month (YYYY-MM) has the highest average (ignore returns and rows with zero price)?
- **True answer:** 2011-11
- **System returned:**
  - Run 1: ValueError "Invalid frequency: ME"
  - Run 2: KeyError '__import__'
- **Cause:** The exact cause is not confirmed. In the first run, the generated code probably used a monthly frequency that pandas did not accept in that environment. In the second run, the code probably attempted an import that the sandbox does not permit.
- **What it shows:** The baseline failed in 2 out of 3 runs on this question, while the improved pipeline completed all runs without failures.

## ST-18 (baseline, test-B, 2 of 3 runs failed)

- **Question:** Among students with zero past failures, what is the correlation between absences and G3?
- **True answer:** -0.04
- **System returned:**
  - Run 1: NameError "name 'tsx' is not defined"
  - Run 2: "Blocked: invalid syntax"
- **Cause:** The error message contained `tsx`, and the displayed code began with `javascript | ...`. Most likely the code started with one of these code-block language labels. The baseline `extract_code` function only removes the `python` label, so another label may have remained in the code.
- **What it shows:** The problem appears to be related to extracting code from the model's reply rather than the pandas calculation itself. The improved pipeline can handle different code-block labels and had no failed runs on this question.

## OL-18 (baseline and improved, test-B, 3 of 3 runs failed in both)

- **Question:** What percentage of orders (count each order_id once) contain more than one item?
- **True answer:** 5.75%
- **System returned:** 10.92% (the code executed without an error).
- **Cause:** I checked two ways of counting orders with multiple items:
  - Using the number of rows for each order, 2,680 out of 46,631 orders had more than one row, giving **5.75%**.
  - Using the maximum `order_item_id` for each order, 5,093 out of 46,631 orders had a maximum item ID above 1, giving **10.92%**.

  The difference is 2,413 orders. These orders have only one row in the sample but their maximum item ID is greater than 1.

  The dataset sample contains only 50,000 randomly selected rows, so some orders have lost rows that were present in the original data. This means the two counting methods can produce different results in the sample.

  I did not check the full data, so I can't say if the two methods agree there.
- **What it shows:** This is an incorrect answer produced by code that ran successfully. Neither the sandbox nor the retry mechanism detected the difference in the counting method. Both the baseline and improved pipeline returned the same incorrect result.