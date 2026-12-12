# User Testing

## Plan

I tested DataChat with three people who are not part of our team. I refer to them as Tester 1, Tester 2 and Tester 3.

The testing took place on 13 December 2026 using the live application and `data/student_performance.csv`.

Each tester was given these three tasks:

1. Upload the CSV file.
2. Ask a question about the data and read the answer and generated code.
3. Ask a question that cannot be answered using the dataset.

I did not record their names or personal details.

## Forecast

DataChat does have a working forecasting feature but it was added later on by Arooba so it was not included in the tests earlier but it was tested by Arooba upon creation.

## App Failure Before Testing

Tester 1's first attempts did not work. At 12:46 and 12:51, the app displayed "I'm not sure about this answer", even for simple questions.

Arooba identified a stale API key as the cause and restarted the app. The results below are from after that problem was fixed. These failed attempts are not included in the tester results.

My own attempts on my laptop also failed around the same time because of the stale API key. They are not counted as tester results.

## Results

| Tester | Task 1: Upload | Task 2: Ask and read code | Task 3: Unanswerable question |
|---|---|---|---|
| Tester 1 | Finished, not timed | Finished | Finished |
| Tester 2 | Finished, not timed | Finished | Not done as planned |
| Tester 3 | Finished, not timed | Finished | Finished |

I did not use a stopwatch, so I do not have exact task completion times. The app displayed its own "Answered in" times of approximately 0.4 to 0.7 seconds. These measure the app's response time, not the total time taken by the testers.

## Questions and Answers

**Tester 1**

- "What is the average age of students in this dataset?" — 16.696..., using `df["age"].mean()`. This matches the Data profile value of 16.70.
- "How many students are female and study in Gp scho..." — 183 (not verified by me). The screenshot cuts off the question, so I cannot confirm its full wording.
- "Tell me the current weather of Islamabad right now" — "I cannot provide real-time weather information."

**Tester 2**

- "What is famsize?" — GT3 (the most common value).
- "Who is the average guardian?" — mother (the most common value).
- "What is meant by famsize and why it is GT3?" — GT3.

**Tester 3**

- "what is the most common gender here?" — F.
- "what are the most absences?" — 75 (not verified by me), using `int(df["absences"].max())`.
- "what are the addresses of the students?" — a long list containing 'U' and 'R' for every student.
- "what is the weather condition?" — "Not available".

## Confusion and Comments

No tester reported being confused. Tester 1 said the app was easy to use. Tester 3 also said it was easy to use and understand.

## What Went Wrong or Was Weak

1. Tester 2 asked what `famsize` means. The app returned GT3 instead of explaining the meaning. This was most likely because it returned a value from the dataset rather than explaining what the column represents.
2. "Who is the average guardian?" is unclear wording. The app returned the most common value, as shown by its generated code.
3. Tester 3 asked for the "most absences". The app returned the maximum value. However, the question could also mean the most frequently occurring number of absences.
4. The address question produced a very long list of 'U' and 'R' values. A count or short summary would have been easier to read.
5. Tester 2 did not complete Task 3, so that task was not tested with all three participants.

## Summary

**What worked:**

All three testers uploaded the file and asked questions successfully after the API key problem was fixed. The app displayed answers and the code used to generate them. The testers who commented on usability found the app easy to use.

**What did not work:**

When Tester 2 asked what `famsize` meant, the app returned a value (GT3) instead of explaining what the column means. It could provide a data value but did not explain the meaning of the column.

**What I would fix:**

I would improve how the app handles unclear questions. For example, when someone asks for the "most absences", it should clarify whether they mean the highest number or the most common number. I would also improve the presentation of long lists by showing counts or summaries instead of displaying every value.

**Limitations:**

Only three people tested the application. I did not record stopwatch timings, so I cannot compare how long each tester took to complete the tasks. Tester 2 did not attempt Task 3. The values 183 and 75 have not been independently verified by me.

## AI-use Log

- **13 December 2026:** Claude reviewed the `user_testing.md` draft and listed corrections. I used this feedback to simplify the wording, make the limitations clearer, distinguish the deployment problem from application weaknesses, and improve the summary.