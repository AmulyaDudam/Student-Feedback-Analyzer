# Student Feedback Analyzer

A Streamlit application that analyzes student comments, assigns Positive / Neutral / Negative sentiment labels, and presents interactive summaries and charts.

## Features

- Upload a UTF-8 CSV or Excel (`.xlsx`) file containing a `Feedback` column.
- Select a worksheet when an uploaded Excel workbook contains multiple sheets.
- Automatically clean whitespace and ignore blank feedback rows.
- Classify English comments using VADER sentiment analysis.
- View positive, neutral, and negative feedback counts and percentages.
- Filter results by course and sentiment (when a `Course` column is available).
- Search comments and download analyzed results as CSV or Excel (`.xlsx`).
- Try the app immediately with the included sample dataset.

## Tech stack

- Python
- Streamlit
- Pandas
- openpyxl (Excel import/export)
- VADER Sentiment
- Plotly

## Project structure

```text
student_feedback_analyzer/
├── app.py
├── requirements.txt
├── sample_feedback.csv
└── README.md
```

## Run locally

1. Install Python 3.9 or newer.
2. Download or clone this repository.
3. Open a terminal in the project folder.
4. (Recommended) Create and activate a virtual environment:

   **Windows**
   ```bash
   python -m venv .venv
   .venv\Scripts\activate
   ```

   **macOS / Linux**
   ```bash
   python3 -m venv .venv
   source .venv/bin/activate
   ```

5. Install dependencies:

   ```bash
   pip install -r requirements.txt
   ```

6. Start the app:

   ```bash
   streamlit run app.py
   ```

7. Open the local URL shown in the terminal (usually `http://localhost:8501`).

## Input CSV format

The only required column is `Feedback`. CSV and Excel (`.xlsx`) files are supported. For workbooks with multiple sheets, select the worksheet to analyze. Other columns are optional and will be preserved in the results. If a `Course` column is present, the app enables course filtering and a course-wise chart.

Example:

```csv
Student_ID,Course,Feedback
S001,Python,"The instructor explained topics clearly."
S002,SQL,"The sessions were confusing and too fast."
S003,Excel,"The course was okay, but more practice would help."
```

A sample file named `sample_feedback.csv` is included. An Excel workbook can also be used as input.

## How sentiment is calculated

The app uses VADER, a lexicon- and rule-based model intended for sentiment analysis of short English text. It produces a compound score between -1 and +1:

- **Positive:** score >= 0.05
- **Neutral:** score > -0.05 and < 0.05
- **Negative:** score <= -0.05

These thresholds are standard VADER thresholds. The output is an estimate, not a guaranteed ground-truth label. Accuracy depends on the wording, language, context, sarcasm, and subject-specific vocabulary. The model may misclassify mixed-language comments or feedback that requires deeper context. Review important results manually.

## Limitations

- Designed primarily for English feedback.
- Does not identify topics or root causes automatically.
- Sentiment labels are not a substitute for human review.
- The included sample data is for demonstration, not for training or measuring model accuracy.

## Future improvements

- Add multilingual sentiment support.
- Add topic extraction and keyword summaries.
- Add date-wise and department-wise trend analysis.
- Deploy the app using Streamlit Community Cloud.

Thank you

This project is provided for learning and portfolio use. Add a license file if you want to specify reuse permissions.

