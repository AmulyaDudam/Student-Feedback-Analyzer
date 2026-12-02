import io
import re
from datetime import datetime

import pandas as pd
import plotly.express as px
import streamlit as st
from vaderSentiment.vaderSentiment import SentimentIntensityAnalyzer

st.set_page_config(
    page_title="Student Feedback Analyzer",
    page_icon="📊",
    layout="wide",
)

analyzer = SentimentIntensityAnalyzer()

st.title("📊 Student Feedback Analyzer")
st.caption("Analyze student comments, classify sentiment, and explore feedback trends.")

POSITIVE_THRESHOLD = 0.05
NEGATIVE_THRESHOLD = -0.05


def clean_text(value):
    """Normalize a feedback value without removing sentiment-bearing words."""
    if pd.isna(value):
        return ""
    value = str(value).strip()
    value = re.sub(r"\s+", " ", value)
    return value


def classify_sentiment(text):
    """Classify English feedback with VADER's compound sentiment score."""
    text = clean_text(text)
    if not text:
        return "Unclassified", 0.0

    compound = analyzer.polarity_scores(text)["compound"]
    if compound >= POSITIVE_THRESHOLD:
        label = "Positive"
    elif compound <= NEGATIVE_THRESHOLD:
        label = "Negative"
    else:
        label = "Neutral"
    return label, compound


def analyze_dataframe(data):
    """Validate and analyze a dataframe containing a Feedback column."""
    if "Feedback" not in data.columns:
        raise ValueError("The uploaded CSV must contain a column named 'Feedback'.")

    result = data.copy()
    result["Feedback"] = result["Feedback"].apply(clean_text)
    result = result[result["Feedback"] != ""].copy()

    if result.empty:
        raise ValueError("No usable feedback was found. Check the Feedback column.")

    sentiments = result["Feedback"].apply(classify_sentiment)
    result["Sentiment"] = sentiments.apply(lambda item: item[0])
    result["Sentiment Score"] = sentiments.apply(lambda item: round(item[1], 3))
    return result


def make_sample_csv():
    sample = pd.DataFrame({
        "Student_ID": [f"S{i:03d}" for i in range(1, 16)],
        "Course": [
            "Python", "Python", "SQL", "SQL", "Excel",
            "Excel", "Python", "Power BI", "Power BI", "SQL",
            "Excel", "Python", "Power BI", "SQL", "Excel"
        ],
        "Feedback": [
            "The instructor explained every topic clearly and the examples were useful.",
            "The classes were confusing and the pace was too fast.",
            "I enjoyed the practical SQL exercises and learned a lot.",
            "The sessions were okay, but more practice would help.",
            "The Excel demonstrations were excellent and easy to follow.",
            "The materials were outdated and difficult to understand.",
            "Very helpful course with supportive teaching.",
            "The dashboard lessons were good, but some topics need more explanation.",
            "I am satisfied with the course content.",
            "The trainer did not answer questions properly.",
            "The course was average and met my basic expectations.",
            "Great learning experience. The assignments improved my confidence.",
            "The software examples were not working during class.",
            "Clear explanations and useful real-world examples.",
            "I did not find the lessons useful."
        ]
    })
    return sample.to_csv(index=False).encode("utf-8")


with st.sidebar:
    st.header("Upload feedback")
    uploaded_file = st.file_uploader("Upload a CSV or Excel file", type=["csv", "xlsx"])
    st.markdown(
        "Your file must include a **Feedback** column. CSV and Excel (.xlsx) files are supported. "
        "Optional columns such as Student_ID and Course will be retained."
    )
    st.download_button(
        "⬇️ Download sample CSV",
        data=make_sample_csv(),
        file_name="sample_feedback.csv",
        mime="text/csv",
        use_container_width=True,
    )
    st.divider()
    st.caption("Sentiment method: VADER (English text).")
    st.caption("Positive ≥ 0.05 · Negative ≤ -0.05 · Otherwise Neutral")

if uploaded_file is not None:
    try:
        file_bytes = uploaded_file.getvalue()
        if uploaded_file.name.lower().endswith(".csv"):
            raw_df = pd.read_csv(io.BytesIO(file_bytes))
        else:
            excel_file = pd.ExcelFile(io.BytesIO(file_bytes), engine="openpyxl")
            if len(excel_file.sheet_names) > 1:
                selected_sheet = st.sidebar.selectbox(
                    "Select Excel worksheet", excel_file.sheet_names
                )
            else:
                selected_sheet = excel_file.sheet_names[0]
                st.sidebar.caption(f"Excel worksheet: {selected_sheet}")
            raw_df = pd.read_excel(
                io.BytesIO(file_bytes), sheet_name=selected_sheet, engine="openpyxl"
            )
        analyzed_df = analyze_dataframe(raw_df)
        st.success(f"Successfully analyzed {len(analyzed_df):,} feedback comments.")
    except UnicodeDecodeError:
        st.error("Could not read the file encoding. Please save the CSV as UTF-8 and upload again.")
        st.stop()
    except (ValueError, KeyError) as exc:
        st.error(f"Could not process the uploaded file: {exc}")
        st.stop()
    except Exception as exc:
        st.error(f"Unable to read this file. Check that it is a valid CSV or .xlsx workbook. Details: {exc}")
        st.stop()
else:
    st.info("Showing sample data. Upload your own CSV from the sidebar to analyze your feedback.")
    raw_df = pd.read_csv(io.BytesIO(make_sample_csv()))
    analyzed_df = analyze_dataframe(raw_df)

# Filters
st.subheader("Feedback overview")
col1, col2 = st.columns([2, 1])
with col1:
    if "Course" in analyzed_df.columns:
        courses = sorted(analyzed_df["Course"].dropna().astype(str).unique().tolist())
        selected_courses = st.multiselect("Filter by course", courses, default=courses)
        filtered_df = analyzed_df[analyzed_df["Course"].astype(str).isin(selected_courses)]
    else:
        filtered_df = analyzed_df.copy()
with col2:
    sentiment_options = ["Positive", "Neutral", "Negative"]
    selected_sentiments = st.multiselect(
        "Filter by sentiment", sentiment_options, default=sentiment_options
    )
    filtered_df = filtered_df[filtered_df["Sentiment"].isin(selected_sentiments)]

if filtered_df.empty:
    st.warning("No feedback matches the selected filters.")
    st.stop()

total = len(filtered_df)
counts = filtered_df["Sentiment"].value_counts()
positive = int(counts.get("Positive", 0))
neutral = int(counts.get("Neutral", 0))
negative = int(counts.get("Negative", 0))

m1, m2, m3, m4 = st.columns(4)
m1.metric("Total feedback", f"{total:,}")
m2.metric("Positive", f"{positive:,}", f"{positive / total:.1%}")
m3.metric("Neutral", f"{neutral:,}", f"{neutral / total:.1%}")
m4.metric("Negative", f"{negative:,}", f"{negative / total:.1%}")

left, right = st.columns(2)
with left:
    sentiment_counts = (
        filtered_df["Sentiment"].value_counts()
        .reindex(["Positive", "Neutral", "Negative"], fill_value=0)
        .rename_axis("Sentiment")
        .reset_index(name="Count")
    )
    fig = px.pie(
        sentiment_counts,
        names="Sentiment",
        values="Count",
        hole=0.48,
        title="Sentiment distribution",
        color="Sentiment",
        color_discrete_map={
            "Positive": "#2E8B57",
            "Neutral": "#E0A12D",
            "Negative": "#D9534F",
        },
    )
    st.plotly_chart(fig, use_container_width=True)

with right:
    if "Course" in filtered_df.columns:
        course_counts = (
            filtered_df.groupby(["Course", "Sentiment"])
            .size()
            .reset_index(name="Count")
        )
        fig2 = px.bar(
            course_counts,
            x="Course",
            y="Count",
            color="Sentiment",
            barmode="group",
            title="Sentiment by course",
            color_discrete_map={
                "Positive": "#2E8B57",
                "Neutral": "#E0A12D",
                "Negative": "#D9534F",
            },
        )
        st.plotly_chart(fig2, use_container_width=True)
    else:
        st.metric("Average sentiment score", f"{filtered_df['Sentiment Score'].mean():.3f}")
        st.caption("Scores range from -1 (most negative) to +1 (most positive).")

st.subheader("Analyzed feedback")
search_text = st.text_input("Search feedback comments", placeholder="Type a word or phrase...")
display_df = filtered_df.copy()
if search_text.strip():
    display_df = display_df[
        display_df["Feedback"].str.contains(search_text.strip(), case=False, na=False)
    ]

st.dataframe(display_df, use_container_width=True, hide_index=True)

download_col1, download_col2 = st.columns(2)
csv_bytes = display_df.to_csv(index=False).encode("utf-8-sig")
with download_col1:
    st.download_button(
        "⬇️ Download results (CSV)",
        data=csv_bytes,
        file_name=f"analyzed_feedback_{datetime.now():%Y%m%d_%H%M%S}.csv",
        mime="text/csv",
        use_container_width=True,
    )

excel_buffer = io.BytesIO()
with pd.ExcelWriter(excel_buffer, engine="openpyxl") as writer:
    display_df.to_excel(writer, index=False, sheet_name="Analyzed Feedback")
with download_col2:
    st.download_button(
        "⬇️ Download results (Excel)",
        data=excel_buffer.getvalue(),
        file_name=f"analyzed_feedback_{datetime.now():%Y%m%d_%H%M%S}.xlsx",
        mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
        use_container_width=True,
    )

with st.expander("How sentiment classification works"):
    st.write(
        "This app uses VADER, a rule-based sentiment analysis tool designed for short "
        "English text. It returns a compound score from -1 to +1. Scores at or above "
        "0.05 are Positive; scores at or below -0.05 are Negative; scores in between "
        "are Neutral. This is an automated estimate, not a perfect measure of student "
        "opinion. Sarcasm, mixed-language comments, domain-specific terms, and context "
        "can affect results. Review important feedback manually."
    )

st.caption("Student Feedback Analyzer · Built with Python, Pandas, Streamlit, Plotly and VADER")
