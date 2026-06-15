import sys
from pathlib import Path

import glob
import numpy as np
import pandas as pd
import plotly.express as px
import streamlit as st

ROOT_DIR = Path(__file__).resolve().parents[2]

if str(ROOT_DIR) not in sys.path:
    sys.path.append(str(ROOT_DIR))

try:
    from agents.prediction_agent import PredictionAgent
except Exception:
    PredictionAgent = None


st.set_page_config(
    page_title="SteelMind AI",
    layout="wide",
)

st.title("SteelMind AI")
st.subheader("Industrial Maintenance Intelligence Platform")

SEVERITY_ORDER = {"Critical": 0, "High": 1, "Medium": 2, "Low": 3}
SEVERITY_COLORS = {
    "Critical": "#e74c3c",
    "High": "#e67e22",
    "Medium": "#f1c40f",
    "Low": "#2ecc71",
}
STATUS_COLORS = {
    "Resolved": "#2ecc71",
    "In Progress": "#f1c40f",
    "Open": "#e67e22",
    "New": "#e74c3c",
}


@st.cache_data(show_spinner=False)
def safe_read_csv(path: Path) -> pd.DataFrame:
    try:
        return pd.read_csv(path)
    except FileNotFoundError:
        return pd.DataFrame()
    except Exception as exc:
        st.warning(f"Could not load {path.name}: {exc}")
        return pd.DataFrame()


@st.cache_data(show_spinner=False)
def load_equipment() -> pd.DataFrame:
    return safe_read_csv(ROOT_DIR / "data" / "synthetic" / "equipment_master.csv")


@st.cache_data(show_spinner=False)
def load_failures() -> pd.DataFrame:
    return safe_read_csv(ROOT_DIR / "data" / "synthetic" / "failure_records.csv")


@st.cache_data(show_spinner=False)
def load_alerts() -> pd.DataFrame:
    return safe_read_csv(ROOT_DIR / "data" / "synthetic" / "anomaly_alerts.csv")


@st.cache_data(show_spinner=False)
def load_spares() -> pd.DataFrame:
    return safe_read_csv(ROOT_DIR / "data" / "synthetic" / "spare_parts_inventory.csv")


@st.cache_data(show_spinner=False)
def load_sensor_data() -> pd.DataFrame:
    sensor_path = ROOT_DIR / "data" / "synthetic" / "sensor_data"
    sensor_files = glob.glob(str(sensor_path / "*.csv"))
    frames = []

    for file in sensor_files:
        try:
            frames.append(pd.read_csv(file))
        except Exception:
            continue

    if not frames:
        return pd.DataFrame()

    return pd.concat(frames, ignore_index=True)


@st.cache_resource(show_spinner=False)
def load_prediction_agent():
    if PredictionAgent is None:
        return None
    try:
        return PredictionAgent()
    except Exception:
        return None


def require_columns(df: pd.DataFrame, required_columns: list[str], dataset_name: str) -> None:
    missing_columns = [column for column in required_columns if column not in df.columns]
    if missing_columns:
        st.error(f"{dataset_name} is missing required columns: {', '.join(missing_columns)}")
        st.stop()


def calculate_mtbf_hours(failure_data: pd.DataFrame) -> float:
    if failure_data.empty or "failure_date" not in failure_data.columns:
        return 0.0

    sorted_failures = failure_data.dropna(subset=["failure_date"]).sort_values(
        ["equipment_id", "failure_date"]
    )
    intervals = (
        sorted_failures.groupby("equipment_id")["failure_date"]
        .diff()
        .dt.total_seconds()
        .div(3600)
        .dropna()
    )

    if not intervals.empty:
        return round(intervals.mean(), 2)

    if sorted_failures.empty:
        return 0.0

    date_span_hours = (
        sorted_failures["failure_date"].max() - sorted_failures["failure_date"].min()
    ).total_seconds() / 3600
    failure_count = len(sorted_failures)
    return round(date_span_hours / failure_count, 2) if failure_count else 0.0


def latest_sensor_snapshot(sensor_data: pd.DataFrame) -> pd.DataFrame:
    if sensor_data.empty or "timestamp" not in sensor_data.columns:
        return pd.DataFrame()

    snapshot = sensor_data.copy()
    snapshot["timestamp"] = pd.to_datetime(snapshot["timestamp"], errors="coerce")
    snapshot = (
        snapshot.dropna(subset=["timestamp"])
        .sort_values("timestamp")
        .groupby("equipment_id", as_index=False)
        .tail(1)
        .reset_index(drop=True)
    )
    return snapshot


@st.cache_data(show_spinner=False)
def estimate_predicted_failures_30_days(sensor_data: pd.DataFrame) -> float:
    required_columns = [
        "equipment_id",
        "temperature",
        "vibration",
        "pressure",
        "current",
        "rpm",
        "humidity",
        "health_score",
    ]
    if sensor_data.empty or any(column not in sensor_data.columns for column in required_columns):
        return 0.0

    agent = load_prediction_agent()
    if agent is None:
        return 0.0

    snapshot = latest_sensor_snapshot(sensor_data)
    if snapshot.empty:
        return 0.0

    expected_failures = 0.0
    for _, row in snapshot.iterrows():
        try:
            result = agent.predict(
                temperature=row["temperature"],
                vibration=row["vibration"],
                pressure=row["pressure"],
                current=row["current"],
                rpm=row["rpm"],
                humidity=row["humidity"],
                health_score=row["health_score"],
            )
        except Exception:
            continue

        rul_days = pd.to_numeric(result.get("remaining_useful_life_days"), errors="coerce")
        probability = pd.to_numeric(result.get("failure_probability"), errors="coerce")

        if pd.notna(rul_days) and pd.notna(probability) and rul_days <= 30:
            expected_failures += max(min(probability, 100), 0) / 100

    return round(expected_failures, 1)


def style_alert_rows(row: pd.Series) -> list[str]:
    row_style = ""
    severity = row.get("Severity", "")
    status = row.get("Status", "")

    if severity == "Critical":
        row_style = "background-color: #5c1f1f; color: #ffffff;"
    elif severity == "High":
        row_style = "background-color: #5a3514; color: #ffffff;"
    elif severity == "Medium":
        row_style = "background-color: #4d4414; color: #ffffff;"

    if status == "Resolved":
        row_style = "background-color: #173d28; color: #ffffff;"

    return [row_style] * len(row)


equipment_df = load_equipment()
failure_df = load_failures()
alert_df = load_alerts()
spares_df = load_spares()
sensor_df = load_sensor_data()

require_columns(equipment_df, ["equipment_id", "plant_section", "criticality"], "Equipment master")
require_columns(failure_df, ["failure_id", "equipment_id", "plant_section", "failure_date", "downtime_hours"], "Failure records")
require_columns(alert_df, ["alert_id", "equipment_id", "plant_section", "alert_timestamp", "alert_type", "severity", "status", "recommended_action"], "Anomaly alerts")
require_columns(spares_df, ["spare_id", "stock_available", "reorder_level", "lead_time_days"], "Spare parts inventory")

failure_df = failure_df.copy()
alert_df = alert_df.copy()
spares_df = spares_df.copy()

failure_df["failure_date"] = pd.to_datetime(failure_df["failure_date"], errors="coerce")
failure_df["downtime_hours"] = pd.to_numeric(failure_df["downtime_hours"], errors="coerce").fillna(0)
alert_df["alert_timestamp"] = pd.to_datetime(alert_df["alert_timestamp"], errors="coerce")
for column in ["stock_available", "reorder_level", "lead_time_days"]:
    spares_df[column] = pd.to_numeric(spares_df[column], errors="coerce").fillna(0)

active_alert_df = alert_df[alert_df["status"].astype(str) != "Resolved"].copy()
critical_alert_df = active_alert_df[active_alert_df["severity"].astype(str) == "Critical"]
critical_assets = equipment_df[equipment_df["criticality"].astype(str) == "Critical"]
stockout_risk_df = spares_df[
    (spares_df["stock_available"] <= spares_df["reorder_level"])
    & (spares_df["lead_time_days"] > 30)
]
latest_sensor_df = latest_sensor_snapshot(sensor_df)

mttr = round(failure_df["downtime_hours"].mean(), 2) if not failure_df.empty else 0.0
mtbf = calculate_mtbf_hours(failure_df)
availability = round((mtbf / (mtbf + mttr)) * 100, 2) if (mtbf + mttr) > 0 else 0.0
avg_health_score = (
    round(pd.to_numeric(latest_sensor_df["health_score"], errors="coerce").mean(), 1)
    if not latest_sensor_df.empty and "health_score" in latest_sensor_df.columns
    else 0.0
)
predicted_failures_30_days = estimate_predicted_failures_30_days(sensor_df)

plant_alert_share = 0.0
top_alert_plant = "Not available"
if not active_alert_df.empty:
    alert_by_plant = active_alert_df["plant_section"].value_counts()
    top_alert_plant = alert_by_plant.index[0]
    plant_alert_share = round(alert_by_plant.iloc[0] / len(active_alert_df) * 100, 1)

total_assets = len(equipment_df)
active_alerts = len(active_alert_df)
critical_asset_count = len(critical_assets)
stockout_risk_count = len(stockout_risk_df)

col1, col2, col3, col4, col5 = st.columns(5)
col1.metric("Total Assets", f"{total_assets:,}")
col2.metric("Active Alerts", f"{active_alerts:,}")
col3.metric("Critical Assets", f"{critical_asset_count:,}")
col4.metric("Availability", f"{availability:.2f}%")
col5.metric("MTTR", f"{mttr:.1f} hrs")

st.divider()
st.subheader("AI Executive Insights")
insights = [
    f"{critical_asset_count:,} critical assets require reliability monitoring.",
    f"{top_alert_plant} contributes {plant_alert_share}% of active alerts." if active_alerts else "No active alerts are currently open.",
    f"Predicted failures next 30 days: {predicted_failures_30_days}.",
    f"{stockout_risk_count:,} spare items are at potential stockout risk.",
    f"Average plant availability is {availability:.2f}% with average health score {avg_health_score:.1f}.",
]

st.info("\n\n".join([f"• {insight}" for insight in insights]))
# st.markdown("\n\n".join(insights))

st.divider()
left, right = st.columns(2)

with left:
    st.subheader("Failure Trend")
    monthly_failures = (
        failure_df.dropna(subset=["failure_date"])
        .groupby(failure_df["failure_date"].dt.to_period("M"))
        .size()
        .reset_index(name="Failures")
    )
    if monthly_failures.empty:
        st.info("No failure history available.")
    else:
        monthly_failures["failure_date"] = monthly_failures["failure_date"].astype(str)
        fig = px.line(
            monthly_failures,
            x="failure_date",
            y="Failures",
            markers=True,
            labels={"failure_date": "Month"},
        )
        st.plotly_chart(fig, use_container_width=True)

with right:
    st.subheader("Plant Performance")
    plant_alerts = (
        active_alert_df.groupby("plant_section", as_index=False)
        .agg(Active_Alerts=("alert_id", "count"))
        .sort_values("Active_Alerts", ascending=False)
    )
    if plant_alerts.empty:
        st.success("No active plant alerts.")
    else:
        fig = px.bar(
            plant_alerts,
            x="plant_section",
            y="Active_Alerts",
            color="Active_Alerts",
            color_continuous_scale="OrRd",
            labels={"plant_section": "Plant Section"},
        )
        st.plotly_chart(fig, use_container_width=True)

st.divider()
st.subheader("Reliability Metrics")
r1, r2, r3, r4 = st.columns(4)
r1.metric("MTBF", f"{mtbf:.1f} hrs")
r2.metric("MTTR", f"{mttr:.1f} hrs")
r3.metric("Availability", f"{availability:.2f}%")
r4.metric("Average Health Score", f"{avg_health_score:.1f}")

reliability_df = pd.DataFrame(
    {
        "Metric": ["MTBF", "MTTR", "Availability", "Average Health Score"],
        "Value": [mtbf, mttr, availability, avg_health_score],
        "Unit": ["hours", "hours", "%", "score"],
    }
)
st.dataframe(reliability_df, use_container_width=True, hide_index=True)

st.divider()
st.subheader("Critical Alerts")
alert_display = active_alert_df.copy()
alert_display["severity_rank"] = alert_display["severity"].map(SEVERITY_ORDER).fillna(9)
alert_display = alert_display.sort_values(
    ["severity_rank", "alert_timestamp"], ascending=[True, False]
).head(25)
alert_display = alert_display.rename(
    columns={
        "alert_type": "Alert",
        "equipment_id": "Equipment",
        "severity": "Severity",
        "status": "Status",
        "recommended_action": "Action",
    }
)
alert_columns = ["Alert", "Equipment", "Severity", "Status", "Action"]

if alert_display.empty:
    st.success("No active critical or high-priority alerts.")
else:
    st.dataframe(
        alert_display[alert_columns].style.apply(style_alert_rows, axis=1),
        use_container_width=True,
        height=520,
        hide_index=True,
    )
