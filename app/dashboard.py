
from pathlib import Path

import pandas as pd
import plotly.express as px
import streamlit as st


# --------------------------------------------------
# PATHS AND CONFIGURATION
# --------------------------------------------------

BASE_DIR = Path(__file__).resolve().parents[1]

QUESTIONS_FILE = BASE_DIR / "output" / "questions.csv"
SOV_FILE = BASE_DIR / "output" / "share_of_voice.csv"
REVIEW_FILE = BASE_DIR / "output" / "discussion_review.csv"
CITATIONS_FILE = BASE_DIR / "output" / "cited_sources.csv"

BRANDS = [
    "Pilgrim",
    "Minimalist",
    "Mamaearth",
    "The Derma Co",
    "Plum",
    "WOW Skin Science",
]

BRAND_COLORS = [
    "#43D6C5",
    "#9B8CFF",
    "#F2B66D",
    "#6CA8FF",
    "#ED8DB7",
    "#91A2B5",
]

st.set_page_config(
    page_title="Pilgrim GEO Intelligence",
    page_icon="✦",
    layout="wide",
    initial_sidebar_state="expanded",
)


# --------------------------------------------------
# CUSTOM DESIGN
# --------------------------------------------------

st.markdown(
    """
    <style>
    @import url(
      'https://fonts.googleapis.com/css2?family=DM+Sans:wght@400;500;600;700&family=Manrope:wght@400;500;600;700;800&display=swap'
    );

    .stApp {
        background:
          radial-gradient(ellipse at 10% 0%, #17343c 0%, transparent 35%),
          radial-gradient(ellipse at 90% 5%, #252344 0%, transparent 30%),
          #09121e;
        color: #eaf1f7;
        font-family: 'DM Sans', sans-serif;
    }

    [data-testid="stHeader"] {
        background: rgba(9,18,30,.7);
    }

    [data-testid="stSidebar"] {
        background: linear-gradient(180deg,#101d2c,#0c1724);
        border-right: 1px solid rgba(148,170,194,.16);
    }

    [data-testid="stSidebar"] * {
        color: #dce7f1;
    }

    .block-container {
        max-width: 1500px;
        padding-top: 2rem;
        padding-bottom: 3rem;
    }

    h1,h2,h3 {
        font-family: 'Manrope', sans-serif !important;
        letter-spacing: -.035em;
    }

    h1 {
        color: #f4f8fc;
        font-weight: 800 !important;
    }

    h2,h3 {
        color: #eaf1f7;
        font-weight: 700 !important;
    }

    p {
        color: #91a2b5;
    }

    [data-testid="stMetric"] {
        background: linear-gradient(145deg,#152437,#0f1c2b);
        border: 1px solid rgba(148,170,194,.16);
        padding: 20px;
        border-radius: 16px;
        box-shadow: 0 12px 28px rgba(0,0,0,.15);
    }

    [data-testid="stMetricLabel"] {
        color: #9eb0c3 !important;
    }

    [data-testid="stMetricValue"] {
        color: #f3f8fc !important;
        font-family: 'Manrope',sans-serif;
    }

    [data-testid="stDataFrame"] {
        border: 1px solid rgba(148,170,194,.16);
        border-radius: 14px;
        overflow: hidden;
    }

    .hero {
        padding: 30px;
        border: 1px solid rgba(109,210,202,.2);
        border-radius: 22px;
        background: linear-gradient(
            115deg,
            rgba(23,57,67,.9),
            rgba(28,35,62,.95)
        );
        margin-bottom: 25px;
        box-shadow: 0 18px 48px rgba(0,0,0,.16);
    }

    .eyebrow {
        color: #71dfd2;
        text-transform: uppercase;
        letter-spacing: .16em;
        font-size: .72rem;
        font-weight: 700;
        margin-bottom: 12px;
    }

    .hero-title {
        color: #f4f8fc;
        font-family: 'Manrope',sans-serif;
        font-size: clamp(1.8rem,4vw,2.7rem);
        line-height: 1.15;
        font-weight: 800;
        letter-spacing: -.045em;
    }

    .hero-copy {
        color: #b7c8d6;
        font-size: 1rem;
        margin-top: 12px;
        max-width: 780px;
    }

    .status-pill {
        display: inline-block;
        padding: 6px 12px;
        border-radius: 999px;
        color: #8ce7d9;
        background: rgba(67,214,197,.1);
        border: 1px solid rgba(67,214,197,.22);
        font-size: .75rem;
        font-weight: 700;
    }

    .section-kicker {
        color: #62d8ca;
        text-transform: uppercase;
        letter-spacing: .13em;
        font-size: .7rem;
        font-weight: 700;
        margin-bottom: 5px;
    }

    .section-note {
        color: #91a2b5;
        font-size: .88rem;
    }

    .footer {
        border-top: 1px solid rgba(148,170,194,.16);
        margin-top: 35px;
        padding-top: 18px;
        color: #788da2;
        font-size: .78rem;
    }

    .stButton > button {
        border-radius: 10px;
        border: 1px solid rgba(67,214,197,.35);
        background: rgba(67,214,197,.1);
        color: #9af0e5;
    }
    </style>
    """,
    unsafe_allow_html=True,
)


# --------------------------------------------------
# LOAD DATA
# --------------------------------------------------

@st.cache_data
def load_csv(path_string, modified_time):
    path = Path(path_string)

    if path.exists():
        return pd.read_csv(path)

    return pd.DataFrame()


def read_report(path):
    modified_time = path.stat().st_mtime if path.exists() else 0

    try:
        return load_csv(str(path), modified_time)
    except (
        pd.errors.EmptyDataError,
        pd.errors.ParserError,
        UnicodeDecodeError,
    ):
        return pd.DataFrame()


questions = read_report(QUESTIONS_FILE)
sov = read_report(SOV_FILE)
reviews = read_report(REVIEW_FILE)
citations = read_report(CITATIONS_FILE)


# --------------------------------------------------
# PREPARE DATA
# --------------------------------------------------

candidate_count = 0

if not reviews.empty and "status" in reviews.columns:
    candidate_count = int(
        (reviews["status"] == "candidate").sum()
    )

reviewed_count = len(reviews)
total_groups = len(questions)

total_runs = (
    sov["run_date"].nunique()
    if not sov.empty and "run_date" in sov.columns
    else 0
)

if not questions.empty and "mentions" in questions.columns:
    questions["mentions"] = pd.to_numeric(
        questions["mentions"],
        errors="coerce",
    ).fillna(0)

if not sov.empty:
    for column in ["answers_mentioning", "total_questions"]:
        if column in sov.columns:
            sov[column] = pd.to_numeric(
                sov[column],
                errors="coerce",
            ).fillna(0)

    if {
        "answers_mentioning",
        "total_questions",
    }.issubset(sov.columns):

        denominator = sov["total_questions"].replace(0, pd.NA)

        sov["visibility_percent"] = (
            sov["answers_mentioning"] / denominator * 100
        ).fillna(0)


latest_date = (
    str(sov["run_date"].astype(str).max())
    if not sov.empty and "run_date" in sov.columns
    else "No runs yet"
)

latest = (
    sov[sov["run_date"].astype(str) == latest_date].copy()
    if not sov.empty and "run_date" in sov.columns
    else pd.DataFrame()
)


# --------------------------------------------------
# COMMON CHART STYLE
# --------------------------------------------------

def style_chart(fig, height=370):
    fig.update_layout(
        height=height,
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        font=dict(
            color="#b8c7d6",
            family="DM Sans",
        ),
        margin=dict(l=10, r=15, t=35, b=10),
        xaxis=dict(
            showgrid=False,
            linecolor="rgba(148,170,194,.18)",
        ),
        yaxis=dict(
            gridcolor="rgba(148,170,194,.12)",
        ),
        legend_title_text="",
    )

    return fig


# --------------------------------------------------
# SIDEBAR NAVIGATION
# --------------------------------------------------

with st.sidebar:

    st.markdown("## ✦ PILGRIM GEO")

    st.caption("Visibility intelligence workspace")

    st.markdown("---")

    page = st.radio(
        "WORKSPACE",
        [
            "Overview",
            "Audience questions",
            "Brand visibility",
            "Data & methodology",
        ],
    )

    st.markdown("---")

    st.markdown("**MONITORING**")

    st.markdown(
        '<span class="status-pill">● Pipeline connected</span>',
        unsafe_allow_html=True,
    )

    st.caption("Sources: Tavily public pages + optional Reddit")
    st.caption("AI answer model: Gemini")

    st.markdown("---")

    if st.button("Refresh dashboard", use_container_width=True):
        st.cache_data.clear()
        st.rerun()

    st.caption("Pilgrim GEO Visibility Engine · MVP")


# --------------------------------------------------
# HERO HEADER
# --------------------------------------------------

st.markdown(
f"""
<div class="hero">
<div class="eyebrow">
✦ GEO / AEO INTELLIGENCE · INDIA HAIR-CARE CATEGORY
</div>

<div class="hero-title">
Understand the questions.<br>
Measure the answers.
</div>

<div class="hero-copy">
Monitor audience discussion themes and measure
brand mentions in a fixed set of Gemini-generated answers.
</div>

<div style="margin-top:18px">
<span class="status-pill">
● Latest SOV run: {latest_date}
</span>
</div>
</div>
""",
unsafe_allow_html=True
)


# ==================================================
# PAGE 1: OVERVIEW
# ==================================================

if page == "Overview":

    st.markdown(
        '<div class="section-kicker">EXECUTIVE SNAPSHOT</div>',
        unsafe_allow_html=True,
    )

    st.header("Visibility at a glance")

    st.markdown(
        '<p class="section-note">'
        'A quick view of collected signals, recurring themes '
        'and measured brand mentions.'
        '</p>',
        unsafe_allow_html=True,
    )

    col1, col2, col3, col4 = st.columns(4)

    col1.metric("Review candidates", f"{candidate_count:,}")
    col2.metric("Records reviewed", f"{reviewed_count:,}")
    col3.metric("Question groups", f"{total_groups:,}")
    col4.metric("SOV runs", f"{total_runs:,}")

    st.markdown("### Latest brand visibility")

    if not latest.empty:

        latest_chart = latest.copy()

        latest_chart["brand"] = pd.Categorical(
            latest_chart["brand"],
            categories=BRANDS,
            ordered=True,
        )

        latest_chart = latest_chart.sort_values("brand")

        fig = px.bar(
            latest_chart,
            x="brand",
            y="visibility_percent",
            color="brand",
            text=latest_chart["visibility_percent"].map(
                lambda value: f"{value:.0f}%"
            ),
            category_orders={"brand": BRANDS},
            color_discrete_sequence=BRAND_COLORS,
            labels={
                "brand": "Brand",
                "visibility_percent": "Answers mentioning brand (%)",
            },
        )

        fig.update_traces(
            textposition="outside",
            cliponaxis=False,
            marker_line_width=0,
        )

        fig.update_layout(
            showlegend=False,
            yaxis_range=[0, 115],
            yaxis_ticksuffix="%",
        )

        st.plotly_chart(
            style_chart(fig),
            use_container_width=True,
        )

        st.caption(
            "Percentage of the tested Gemini answers that mentioned each brand."
        )

    else:
        st.info("No share-of-voice results available yet.")

    st.markdown("### Most-mentioned audience themes")

    if not questions.empty:

        top = (
            questions
            .sort_values("mentions", ascending=False)
            .head(5)
            .sort_values("mentions")
        )

        fig = px.bar(
            top,
            x="mentions",
            y="question",
            orientation="h",
            color="mentions",
            color_continuous_scale=["#285b68", "#43d6c5"],
            labels={
                "mentions": "Collected pages",
                "question": "Question theme",
            },
        )

        fig.update_layout(
            coloraxis_showscale=False,
        )

        st.plotly_chart(
            style_chart(fig, 330),
            use_container_width=True,
        )

    else:
        st.info("Question groups will appear after data collection.")


# ==================================================
# PAGE 2: AUDIENCE QUESTIONS
# ==================================================

elif page == "Audience questions":

    st.markdown(
        '<div class="section-kicker">VOICE OF THE AUDIENCE</div>',
        unsafe_allow_html=True,
    )

    st.header("What people are asking")

    st.markdown(
        '<p class="section-note">'
        'Recurring themes extracted from collected public discussion pages.'
        '</p>',
        unsafe_allow_html=True,
    )

    if not questions.empty:

        q = questions.copy().sort_values(
            "mentions",
            ascending=False,
        )

        search = st.text_input(
            "Search question themes",
            placeholder="Try: serum, thinning, hair fall...",
        )

        if search:
            q = q[
                q["question"].astype(str).str.contains(
                    search,
                    case=False,
                    na=False,
                )
            ]

        col1, col2 = st.columns(2)

        col1.metric("Visible question groups", len(q))

        col2.metric(
            "Collected-page mentions",
            int(q["mentions"].sum()),
        )

        display_columns = [
            column
            for column in [
                "group_id",
                "question",
                "mentions",
                "latest_date",
                "example_urls",
            ]
            if column in q.columns
        ]

        st.dataframe(
            q[display_columns],
            use_container_width=True,
            hide_index=True,
            height=440,
        )

        with st.expander("How to read these results"):

            st.write(
                "Mentions count collected discussion pages assigned "
                "to each provisional rule-based category. They are "
                "not counts of individual users, comments, or "
                "independently verified conversations."
            )

    else:
        st.info("questions.csv is not available yet.")


# ==================================================
# PAGE 3: BRAND VISIBILITY
# ==================================================

elif page == "Brand visibility":

    st.markdown(
        '<div class="section-kicker">COMPETITIVE INTELLIGENCE</div>',
        unsafe_allow_html=True,
    )

    st.header("Brand share of voice")

    st.markdown(
        '<p class="section-note">'
        'Frequency of brand-name mentions in the fixed Gemini question set.'
        '</p>',
        unsafe_allow_html=True,
    )

    if not sov.empty:

        date_values = sorted(
            sov["run_date"].astype(str).unique(),
            reverse=True,
        )

        selected_date = st.selectbox(
            "Select measurement run",
            date_values,
        )

        selected = sov[
            sov["run_date"].astype(str) == selected_date
        ].copy()

        selected["brand"] = pd.Categorical(
            selected["brand"],
            categories=BRANDS,
            ordered=True,
        )

        selected = selected.sort_values("brand")

        total_questions = (
            int(selected["total_questions"].max())
            if not selected.empty
            else 0
        )

        col1, col2 = st.columns(2)

        col1.metric("Questions tested", total_questions)
        col2.metric("Measurement date", selected_date)

        fig = px.bar(
            selected,
            x="brand",
            y="visibility_percent",
            color="brand",
            text=selected.apply(
                lambda row:
                f'{int(row["answers_mentioning"])} / '
                f'{int(row["total_questions"])}',
                axis=1,
            ),
            category_orders={"brand": BRANDS},
            color_discrete_sequence=BRAND_COLORS,
            labels={
                "brand": "Brand",
                "visibility_percent": "Answers mentioning brand (%)",
            },
        )

        fig.update_traces(
            textposition="outside",
            cliponaxis=False,
            marker_line_width=0,
        )

        fig.update_layout(
            showlegend=False,
            yaxis_range=[0, 120],
            yaxis_ticksuffix="%",
        )

        st.plotly_chart(
            style_chart(fig, 390),
            use_container_width=True,
        )

        st.markdown("### Visibility over time")

        trend = sov.groupby(
            ["run_date", "brand"],
            as_index=False,
        )["visibility_percent"].mean()

        trend["run_date"] = pd.to_datetime(
            trend["run_date"],
            errors="coerce",
        )

        trend_fig = px.line(
            trend,
            x="run_date",
            y="visibility_percent",
            color="brand",
            markers=True,
            category_orders={"brand": BRANDS},
            color_discrete_sequence=BRAND_COLORS,
            labels={
                "run_date": "Run date",
                "visibility_percent": "Mention rate (%)",
                "brand": "Brand",
            },
        )

        trend_fig.update_layout(
            yaxis_ticksuffix="%",
        )

        st.plotly_chart(
            style_chart(trend_fig, 390),
            use_container_width=True,
        )

        st.markdown("### Measurement history")

        st.dataframe(
            sov.sort_values("run_date", ascending=False),
            use_container_width=True,
            hide_index=True,
        )

        if not citations.empty:
            st.markdown("### Sources cited by Gemini")
            st.dataframe(
                citations.sort_values(
                    ["run_date", "question_number"],
                    ascending=False,
                ),
                use_container_width=True,
                hide_index=True,
            )

    else:
        st.info("share_of_voice.csv is not available yet.")


# ==================================================
# PAGE 4: DATA AND METHODOLOGY
# ==================================================

else:

    st.markdown(
        '<div class="section-kicker">TRANSPARENCY & DATA QUALITY</div>',
        unsafe_allow_html=True,
    )

    st.header("Data and methodology")

    st.markdown(
        '<p class="section-note">'
        'Definitions and limitations behind the current prototype.'
        '</p>',
        unsafe_allow_html=True,
    )

    col1, col2 = st.columns(2)

    with col1:

        st.markdown("### Discussion collection")

        st.write(
            "Public pages discovered through Tavily search and, "
            "when configured, the official Reddit API."
        )

        st.markdown("### Review process")

        st.write(
            "Keyword-based candidate classification with a CSV "
            "review file that preserves prior human decisions."
        )

    with col2:

        st.markdown("### Question grouping")

        st.write(
            "TF-IDF text similarity and agglomerative clustering. "
            "Group labels are provisional and should be reviewed."
        )

        st.markdown("### Share of Voice")

        st.write(
            "Gemini is asked the same five fixed questions per run. "
            "A brand is counted once per answer when its name appears."
        )

    st.warning(
        "This prototype measures brand-name mentions in the tested "
        "Gemini responses. It does not measure overall visibility "
        "across all AI assistants or search experiences. "
        "Collected-page counts are not counts of individual people "
        "or comments."
    )

    if not reviews.empty and "status" in reviews.columns:

        st.markdown("### Review status breakdown")

        status_counts = (
            reviews["status"]
            .value_counts()
            .rename_axis("status")
            .reset_index(name="records")
        )

        st.dataframe(
            status_counts,
            use_container_width=True,
            hide_index=True,
        )

    st.markdown("### Source files")

    st.write("- output/questions.csv")
    st.write("- output/share_of_voice.csv")
    st.write("- output/discussion_review.csv")
    st.write("- output/cited_sources.csv")


# --------------------------------------------------
# FOOTER
# --------------------------------------------------

st.markdown(
    """
    <div class="footer">
        PILGRIM GEO VISIBILITY ENGINE · Built for category intelligence
        <br>
        Data: Tavily-discovered public pages · AI answer sample: Gemini
        · Reports refreshed by the scheduled pipeline
    </div>
    """,
    unsafe_allow_html=True,
)
