
from pathlib import Path

import pandas as pd
import plotly.express as px
import streamlit as st


BASE_DIR = Path(__file__).resolve().parents[1]

QUESTIONS_FILE = BASE_DIR / "output" / "questions.csv"
SOV_FILE = BASE_DIR / "output" / "share_of_voice.csv"
REVIEW_FILE = BASE_DIR / "output" / "discussion_review.csv"


st.set_page_config(
    page_title="Pilgrim GEO Visibility Engine",
    page_icon="📊",
    layout="wide"
)

st.title("Pilgrim GEO/AEO Visibility Engine")
st.caption(
    "Monitoring audience questions and brand mentions "
    "in Gemini-generated answers."
)


@st.cache_data
def load_csv(path):
    if path.exists():
        return pd.read_csv(path)
    return pd.DataFrame()


questions = load_csv(QUESTIONS_FILE)
sov = load_csv(SOV_FILE)
reviews = load_csv(REVIEW_FILE)


# Overview metrics
st.header("Overview")

candidate_count = 0
if not reviews.empty and "status" in reviews.columns:
    candidate_count = int(
        (reviews["status"] == "candidate").sum()
    )

total_groups = len(questions)

if not sov.empty and "run_date" in sov.columns:
    total_runs = sov["run_date"].nunique()
else:
    total_runs = 0

col1, col2, col3 = st.columns(3)

col1.metric("Reviewed candidates", candidate_count)
col2.metric("Question groups", total_groups)
col3.metric("SOV runs", total_runs)


# Audience questions
st.header("Audience Questions")

if not questions.empty:
    questions["mentions"] = pd.to_numeric(
        questions["mentions"], errors="coerce"
    ).fillna(0)

    st.dataframe(
        questions.sort_values(
            "mentions", ascending=False
        ),
        use_container_width=True,
        hide_index=True
    )

    chart = px.bar(
        questions.sort_values("mentions", ascending=True),
        x="mentions",
        y="question",
        orientation="h",
        title="Question category frequency"
    )

    st.plotly_chart(chart, use_container_width=True)
else:
    st.warning("questions.csv is not available yet.")


# Share of Voice
st.header("Brand Share of Voice")

if not sov.empty:
    sov["answers_mentioning"] = pd.to_numeric(
        sov["answers_mentioning"], errors="coerce"
    ).fillna(0)

    sov["total_questions"] = pd.to_numeric(
        sov["total_questions"], errors="coerce"
    ).fillna(0)

    sov["visibility_percent"] = (
        sov["answers_mentioning"]
        / sov["total_questions"].replace(0, pd.NA)
    ) * 100

    latest_date = sov["run_date"].max()
    latest = sov[sov["run_date"] == latest_date]

    st.caption(f"Latest run: {latest_date}")

    chart = px.bar(
        latest,
        x="brand",
        y="visibility_percent",
        title="Brand mentions in Gemini answers",
        labels={
            "brand": "Brand",
            "visibility_percent": "Answers mentioning brand (%)"
        },
        range_y=[0, 100]
    )

    st.plotly_chart(chart, use_container_width=True)

    st.subheader("SOV data")
    st.dataframe(
        sov.sort_values("run_date", ascending=False),
        use_container_width=True,
        hide_index=True
    )

    st.subheader("Visibility trend")

    trend = sov.groupby(
        ["run_date", "brand"], as_index=False
    )["visibility_percent"].mean()

    trend_chart = px.line(
        trend,
        x="run_date",
        y="visibility_percent",
        color="brand",
        markers=True,
        title="Brand visibility over time"
    )

    st.plotly_chart(
        trend_chart,
        use_container_width=True
    )

else:
    st.warning("share_of_voice.csv is not available yet.")


st.divider()

st.caption(
    "Data sources: Tavily-discovered Quora pages and "
    "Gemini-generated answers. SOV represents brand-name "
    "mentions in the tested Gemini responses, not overall "
    "AI search visibility."
)
