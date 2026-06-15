import sys
from pathlib import Path

ROOT_DIR = Path(__file__).resolve().parents[2]

if str(ROOT_DIR) not in sys.path:
    sys.path.append(str(ROOT_DIR))

import streamlit as st
import pandas as pd
import plotly.express as px

from agents.alert_agent import AlertAgent

# PAGE CONFIG

st.set_page_config(
    page_title="Alert Center",
    layout="wide"
)

st.title("Alert Center")

st.markdown(
    """
    Monitor active alerts, critical incidents and
    operational risks across the plant.
    """
)

# LOAD AGENT

@st.cache_resource
def load_agent():
    return AlertAgent()

agent = load_agent()

# SUMMARY

summary = agent.alert_summary()

# OPEN CRITICAL ALERTS

critical_df = agent.alert_df[
    (agent.alert_df["severity"] == "Critical")
    &
    (agent.alert_df["status"] != "Resolved")
]

critical_open_alerts = len(critical_df)

# AVG HEALTH SCORE

avg_health = round(
    critical_df["health_score"].mean(),
    2
) if not critical_df.empty else 0

# DISPLAY COLUMNS

display_cols = [

    "alert_id",
    "equipment_id",
    "equipment_type",
    "plant_section",
    "alert_timestamp",
    "alert_type",
    "severity",
    "health_score",
    "recommended_action",
    "assigned_engineer",
    "status"

]

high_risk_cols = [

    "equipment_id",
    "equipment_type",
    "plant_section",
    "severity",
    "health_score",
    "assigned_engineer"

]

# KPI ROW

k1, k2, k3, k4, k5, k6 = st.columns(6)

k1.metric(
    "Total Alerts",
    summary["total_alerts"]
)

k2.metric(
    "Open Alerts",
    summary["open_alerts"]
)

k3.metric(
    "Open Critical Alerts",
    critical_open_alerts
)

k4.metric(
    "Resolved Alerts",
    summary["resolved_alerts"]
)

k5.metric(
    "Avg Resolution (hrs)",
    summary["avg_resolution_time"]
)

k6.metric(
    "Avg Health Score",
    avg_health
)

st.divider()

# SEVERITY + STATUS CHARTS

c1, c2 = st.columns(2)

with c1:

    st.subheader(
        "Severity Distribution"
    )

    severity_df = (
        agent.alert_df["severity"]
        .value_counts()
        .reset_index()
    )

    severity_df.columns = [
        "Severity",
        "Count"
    ]

    fig = px.bar(
        severity_df,
        x="Severity",
        y="Count"
    )

    st.plotly_chart(
        fig,
        use_container_width=True
    )

with c2:

    st.subheader(
        "Status Distribution"
    )

    status_df = (
        agent.alert_df["status"]
        .value_counts()
        .reset_index()
    )

    status_df.columns = [
        "Status",
        "Count"
    ]

    fig = px.bar(
        status_df,
        x="Status",
        y="Count"
    )

    st.plotly_chart(
        fig,
        use_container_width=True
    )

# ASSET HEALTH DISTRIBUTION

st.divider()

st.subheader(
    "Asset Health Distribution"
)

health_bins = pd.cut(

    agent.alert_df["health_score"],

    bins=[0, 20, 40, 60, 80, 100],

    labels=[
        "Critical",
        "Poor",
        "Moderate",
        "Good",
        "Excellent"
    ]

)

health_dist = (
    health_bins
    .value_counts()
    .sort_index()
    .reset_index()
)

health_dist.columns = [
    "Health Category",
    "Count"
]

fig_health = px.bar(
    health_dist,
    x="Health Category",
    y="Count"
)

st.plotly_chart(
    fig_health,
    use_container_width=True
)

# TOP ALERT TYPES

st.divider()

st.subheader(
    "Top Alert Types"
)

alert_types = (
    agent.alert_df["alert_type"]
    .value_counts()
    .reset_index()
)

alert_types.columns = [
    "Alert Type",
    "Count"
]

fig_alert = px.bar(
    alert_types,
    x="Alert Type",
    y="Count"
)

st.plotly_chart(
    fig_alert,
    use_container_width=True
)

# PLANT SECTION ALERTS

st.divider()

st.subheader(
    "Plant Section Alerts"
)

plant_df = (
    agent.alert_df["plant_section"]
    .value_counts()
    .reset_index()
)

plant_df.columns = [
    "Plant Section",
    "Count"
]

fig_plant = px.bar(
    plant_df,
    x="Plant Section",
    y="Count"
)

st.plotly_chart(
    fig_plant,
    use_container_width=True
)

# OPEN CRITICAL ALERT QUEUE

st.divider()

st.subheader(
    "Open Critical Alert Queue"
)

st.dataframe(
    critical_df[display_cols],
    use_container_width=True,
    hide_index=True
)

# HIGH-RISK EQUIPMENT

st.divider()

st.subheader(
    "High-Risk Equipment"
)

high_risk = (

    agent.alert_df[
        agent.alert_df["status"] != "Resolved"
    ]

    .groupby(
        "equipment_id",
        as_index=False
    )

    .agg({

        "health_score": "min",

        "equipment_type": "first",

        "plant_section": "first",

        "severity": "first",

        "assigned_engineer": "first"

    })

    .sort_values(
        "health_score",
        ascending=True
    )

    .head(20)

)

st.dataframe(
    high_risk[high_risk_cols],
    use_container_width=True,
    hide_index=True
)

# RECENT ALERTS

st.divider()

st.subheader(
    "Recent Alerts"
)

recent_df = agent.recent_alerts()

st.dataframe(
    recent_df[display_cols],
    use_container_width=True,
    hide_index=True
)