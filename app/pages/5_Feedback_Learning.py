import sys
from pathlib import Path

ROOT_DIR = Path(__file__).resolve().parents[2]

if str(ROOT_DIR) not in sys.path:
    sys.path.append(str(ROOT_DIR))

import streamlit as st
import pandas as pd

from agents.feedback_agent import (
    FeedbackAgent
)

# PAGE CONFIG

st.set_page_config(

    page_title="Feedback Learning",
    layout="wide"

)

st.title(
    "Feedback Learning"
)

st.markdown(
    """
    Collect engineer feedback on AI
    recommendations and track
    recommendation effectiveness.
    """
)

# LOAD AGENT

@st.cache_resource
def load_agent():

    return FeedbackAgent()


agent = load_agent()

# LOAD EQUIPMENT DATA

equipment_df = pd.read_csv(
    "data/synthetic/equipment_master.csv"
)

# FEEDBACK FORM

st.subheader(
    "Submit Feedback"
)

with st.form(
    "feedback_form"
):

    col1, col2 = st.columns(2)

    with col1:

        equipment_id = st.selectbox(

            "Equipment ID",

            sorted(
                equipment_df[
                    "equipment_id"
                ].unique()
            )

        )

        failure_type = st.selectbox(

            "Failure Type",

            [

                "Bearing Failure",

                "Motor Overheating",

                "Rotor Imbalance",

                "Pressure Spike",

                "Electrical Fault",

                "Lubrication Failure",

                "Cooling Failure"

            ]

        )

        recommendation = st.text_input(

            "Recommendation",

            value=" "

        )

    with col2:

        rating = st.slider(

            "Rating",

            min_value=1,

            max_value=5,

            value=5

        )

        resolved = st.selectbox(

            "Resolved?",

            ["Yes", "No"]

        )

    comments = st.text_area(
        "Comments"
    )

    submitted = st.form_submit_button(
        "Submit Feedback"
    )

    if submitted:

        agent.submit_feedback(

            equipment_id=equipment_id,

            failure_type=failure_type,

            recommendation=recommendation,

            rating=rating,

            resolved=resolved,

            comments=comments

        )

        st.success(
            "Feedback Submitted Successfully"
        )

        st.rerun()

# LOAD DATA

df = agent.get_feedback_history()

summary = (
    agent.feedback_summary()
)

# LAST 30 DAYS KPI

if not df.empty:

    last_30_days = (

        pd.to_datetime(
            df["timestamp"]
        )

        >

        pd.Timestamp.now()

        - pd.Timedelta(days=30)

    ).sum()

else:

    last_30_days = 0

# KPI SECTION

st.divider()

st.subheader(
    "Feedback Analytics"
)

k1, k2, k3, k4 = st.columns(4)

k1.metric(

    "Total Feedback",

    summary[
        "total_feedback"
    ]

)

k2.metric(

    "Average Rating",

    round(

        summary[
            "average_rating"
        ],

        2

    )

)

k3.metric(

    "Resolution Rate",

    f"{summary['resolution_rate']}%"

)

k4.metric(

    "Last 30 Days",

    last_30_days

)

# CHARTS

st.divider()

c1, c2 = st.columns(2)

with c1:

    st.subheader(
        "Rating Distribution"
    )

    rating_counts = (

        df["rating"]
        .value_counts()
        .sort_index()

    )

    st.bar_chart(
        rating_counts
    )

with c2:

    st.subheader(
        "Resolution Status"
    )

    resolution_counts = (

        df["resolved"]
        .value_counts()

    )

    st.bar_chart(
        resolution_counts
    )

# FAILURE TYPE CHART

st.divider()

st.subheader(
    "Feedback by Failure Type"
)

failure_counts = (

    df["failure_type"]
    .value_counts()

)

st.bar_chart(
    failure_counts
)

# FEEDBACK HISTORY

st.divider()

st.subheader(
    "Feedback History"
)

st.dataframe(

    df.sort_values(

        "timestamp",

        ascending=False

    ),

    use_container_width=True

)