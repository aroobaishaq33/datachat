# DataChat

Ask questions about your spreadsheet in plain English.

## What it does

DataChat is a web application that helps users explore CSV files without needing to write Python code. After uploading a spreadsheet, users can ask questions about its contents in everyday language, such as "Which country has the highest revenue?"

The application uses Gemini to generate pandas code, runs that code on the uploaded data, and displays both the result and the code used to calculate it. This allows users to understand and verify the answers.

## Features

- **CSV upload:** Upload a CSV file for analysis. Files containing more than 100,000 rows are limited to the first 100,000 rows.
- **Automatic data overview:** View column names, data types and basic statistical summaries.
- **Natural language questions:** Enter a question in the question box and click Ask.
- **Visible results and code:** Get an answer together with the pandas code that generated it.
- **Automatic error correction:** If generated code fails, the error is sent back to Gemini for up to two repair attempts.

## How it works

1. Once a CSV is uploaded, the application examines the dataset and creates a profile containing information about its columns and data types.
2. It prepares instructions for Gemini (`gemini-3.5-flash-lite`) using the data profile, project rules and three worked examples from the pipeline.
3. Gemini generates pandas code based on the user's question.
4. Before execution, the generated code is checked and then run in a separate restricted process with a 10-second timeout.
5. If execution fails, the error is provided to Gemini so it can attempt a correction. The application allows a maximum of two repair attempts. If the problem remains, it returns a message explaining that it could not determine the answer.

Model responses are cached locally in the `cache` directory to avoid unnecessary repeated requests. Rate-limit errors are also handled by retrying after a waiting period.

## Live app

https://datachat-3moji2jvcwz2fnfixilacy.streamlit.app

## Setup (run it on your computer)

The application was tested on a fresh clone using Windows 11 and Python 3.13.

1. **Clone the repository:**

   ```bash
   git clone https://github.com/aroobaishaq33/datachat.git
   ```

   This creates a local copy of the project on your computer.

2. **Open the project folder:**

   ```bash
   cd datachat
   ```

   This moves the terminal into the folder containing the application files.

3. **Create a virtual environment:**

   ```bash
   python -m venv .venv
   ```

   This creates an isolated Python environment so the project's packages do not interfere with other Python projects.

4. **Activate the environment:**

   ```bash
   .venv\Scripts\activate
   ```

   Once activated, you should see `(.venv)` at the beginning of your terminal prompt.

5. **Install the required packages:**

   ```bash
   pip install -r requirements.txt
   ```

   This installs the libraries needed to run DataChat.

6. **Configure the Gemini API key:**

   Create a file named `.env` in the main project folder and add:

   ```text
   GEMINI_API_KEY=your_key_here
   ```

   Replace `your_key_here` with your own API key. A free key can be obtained from https://aistudio.google.com/apikey.

   Keep the `.env` file private and never upload it to GitHub.

7. **Run the application:**

   ```bash
   streamlit run app.py
   ```

   Streamlit will start the application and provide a local URL that you can open in your browser.

## Data and licences

Additional information about the datasets and their licences is available in `data/README.md`.

The raw Olist dataset is not included in the repository. It must be downloaded separately from Kaggle. The Olist sample used in this project is reconstructed from the original Kaggle files using a random seed of 42.

<!-- CHANGED -->
Olist is licensed under CC BY-NC-SA 4.0. The Olist sample file is not included in this repository. Anyone who rebuilds it from the Kaggle files must follow the same licence terms. Online Retail and Student Performance are licensed under CC BY 4.0. Please follow the relevant licence conditions when reusing these datasets.

## Evaluation results

The evaluation was conducted using the same model with temperature set to 0. Each question was run three times.

The following results were reported by Arooba:

| Set | Baseline | Improved |
|---|---:|---:|
| Dev | 95.2% | 100% |
| Test | 100% | 100% |
| Test-B | 78.8% | 90.9% |

**Additional verification by Rabia:**

- All 50 ground-truth answers were re-checked using pandas, and all 50 matched. For retail-related questions, the verification used `Quantity > 0` and `UnitPrice > 0` as the stated conditions. The verification script is `eval/verify_ground_truth.py`.
- Security testing was performed against the execution sandbox. Before the security fix, 2 out of 27 adversarial tests were not blocked. After the fix, all 27 tests were stopped.
- After the security fix, 150 saved code snippets were re-run through the updated sandbox. None were blocked and none failed during execution. This confirms that the saved code still runs, but it does not establish that the answers produced by that code are still correct.

The evaluation scores above were obtained using the sandbox before this security fix.

A separate analysis is available in [`eval/error_analysis.md`](eval/error_analysis.md). It examines the 12 failed runs across 5 distinct questions and discusses the likely causes of each failure.

## Run the checks

- Check the answers: `python eval\verify_ground_truth.py`
- Test the sandbox: `python tests\test_sandbox_adversarial.py`
<!-- CHANGED -->
- Run the sandbox regression test: `python tests\test_sandbox_regression.py`. It needs the three data files in the `data` folder, including a rebuilt Olist sample.

Sandbox results before the fix are in `tests/sandbox_results.txt`. Results after the fix are in `tests/sandbox_results_after.txt`.

## Safety and limitations

- Generated answers are not guaranteed to be correct. Users should inspect the displayed pandas code before relying on a result.
- The current sandbox uses a basic block-list approach. Although security tests have been performed, this does not guarantee complete protection against malicious code.
- Sensitive personal information should not be uploaded.
- DataChat is intended for general data exploration, not for making medical, legal or financial decisions.

## Not completed

A forecasting feature was considered during development but has not been implemented yet. The file `src/forecast.py` is currently empty.

## Team

- Arooba Ishaq – Team Lead
- Rabia Basri

**Course:** CS-451 Artificial Intelligence  
**University:** IIUI  
**Semester:** Fall 2026  
**Instructor:** Dr. Ahmad Mustafa

## AI-use log

- **Dec 12, 2026:** Claude reviewed my README draft and identified sections that needed to be rewritten in my own words. It also highlighted an empty setup step, an unfinished evaluation note and some missing dataset information. I used this feedback to revise the documentation and improve its clarity.
<!-- CHANGED -->
- **Dec 13, 2026:** Claude reviewed my README and `data/README.md` and pointed out what to change: add the regression test result, fix the licence wording, link the error analysis, and check claims against `app.py`. I made the edits.