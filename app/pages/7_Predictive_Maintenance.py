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

from agents.prediction_agent import PredictionAgent


st.set_page_config(
    page_title="Predictive Maintenance",
    layout="wide",
)

st.title("Predictive Maintenance")
st.markdown(
    "AI-powered failure prediction, remaining useful life estimation, "
    "maintenance intelligence and risk monitoring."
)

RISK_ORDER = ["Low", "Medium", "High", "Critical"]
CRITICALITY_ORDER = ["All", "Critical", "High", "Medium", "Low"]
RUL_ORDER = ["0-7", "8-30", "31-90", "90+"]
RISK_COLORS = {
    "Low": "#2ecc71",
    "Medium": "#f1c40f",
    "High": "#e67e22",
    "Critical": "#e74c3c",
}
CRITICALITY_WEIGHT = {
    "Low": 1,
    "Medium": 2,
    "High": 3,
    "Critical": 4,
}
RECOMMENDATION_BY_TYPE = {
    "Motor": "Inspect bearings, insulation, alignment, and cooling circuit",
    "Pump": "Inspect impeller, seals, bearings, and suction/discharge pressure",
    "Gearbox": "Check lubrication, gear wear, vibration signature, and shaft alignment",
    "Fan": "Inspect rotor balance, bearings, belts, and motor coupling",
    "Conveyor": "Inspect belt tracking, rollers, drive motor, and gearbox",
    "Hydraulic System": "Inspect hydraulic seals, pump, valves, hoses, and oil condition",
}


@st.cache_resource
def load_agent():
    return PredictionAgent()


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
def load_sensor_data() -> pd.DataFrame:
    sensor_path = ROOT_DIR / "data" / "synthetic" / "sensor_data"
    csv_files = glob.glob(str(sensor_path / "*.csv"))
    frames = []

    for file in csv_files:
        try:
            frames.append(pd.read_csv(file))
        except Exception:
            continue

    if not frames:
        return pd.DataFrame()

    return pd.concat(frames, ignore_index=True)


@st.cache_data(show_spinner=False)
def load_equipment_master() -> pd.DataFrame:
    return safe_read_csv(ROOT_DIR / "data" / "synthetic" / "equipment_master.csv")


@st.cache_data(show_spinner=False)
def load_failure_data() -> pd.DataFrame:
    return safe_read_csv(ROOT_DIR / "data" / "synthetic" / "failure_records.csv")


@st.cache_data(show_spinner=False)
def load_maintenance_data() -> pd.DataFrame:
    return safe_read_csv(ROOT_DIR / "data" / "synthetic" / "maintenance_history.csv")


@st.cache_data(show_spinner=False)
def load_spare_parts_data() -> pd.DataFrame:
    return safe_read_csv(ROOT_DIR / "data" / "synthetic" / "spare_parts_inventory.csv")


def require_columns(df: pd.DataFrame, required_columns: list[str], dataset_name: str) -> None:
    missing_columns = [column for column in required_columns if column not in df.columns]
    if missing_columns:
        st.error(f"{dataset_name} is missing required columns: {', '.join(missing_columns)}")
        st.stop()


def add_all_filter(label: str, values: pd.Series, ordered_options: list[str] | None = None) -> str:
    available_values = set(values.dropna().astype(str).unique().tolist())

    if ordered_options:
        options = [option for option in ordered_options if option == "All" or option in available_values]
        if "All" not in options:
            options.insert(0, "All")
        return st.sidebar.selectbox(label, options, index=0)

    options = ["All"] + sorted(available_values)
    return st.sidebar.selectbox(label, options, index=0)


def apply_filter(df: pd.DataFrame, column: str, selected_value: str) -> pd.DataFrame:
    if selected_value == "All" or column not in df.columns:
        return df
    return df[df[column].astype(str) == selected_value]


def risk_category_from_score(score: float) -> str:
    if score >= 280:
        return "Critical"
    if score >= 180:
        return "High"
    if score >= 80:
        return "Medium"
    return "Low"


def action_window_from_rul(rul_days: float) -> str:
    if pd.isna(rul_days):
        return "Review Required"
    if rul_days <= 7:
        return "Immediate Action Required"
    if rul_days <= 30:
        return "Plan Within 30 Days"
    if rul_days <= 90:
        return "Monitor Closely"
    return "Routine Monitoring"


def expected_failures_within(df: pd.DataFrame, days: int) -> float:
    if df.empty:
        return 0.0
    eligible = df[df["remaining_useful_life_days"] <= days]
    return round((eligible["failure_probability"] / 100).sum(), 1)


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


def build_spare_summary(spare_parts_df: pd.DataFrame) -> pd.DataFrame:
    if spare_parts_df.empty or "equipment_type" not in spare_parts_df.columns:
        return pd.DataFrame()

    spares = spare_parts_df.copy()
    for column in ["stock_available", "reorder_level", "lead_time_days", "cost"]:
        if column in spares.columns:
            spares[column] = pd.to_numeric(spares[column], errors="coerce").fillna(0)

    spares["inventory_status"] = np.where(
        spares.get("stock_available", 0) <= spares.get("reorder_level", 0),
        "Reorder Needed",
        "Ready",
    )
    spares["critical_spare_flag"] = spares.get("critical_spare", "No").astype(str).eq("Yes")

    sort_columns = ["critical_spare_flag", "inventory_status", "stock_available"]
    ascending = [False, True, False]
    available_sort_columns = [column for column in sort_columns if column in spares.columns]
    available_ascending = ascending[: len(available_sort_columns)]

    return (
        spares.sort_values(available_sort_columns, ascending=available_ascending)
        .groupby("equipment_type", as_index=False)
        .first()
    )


@st.cache_data(show_spinner="Generating equipment risk predictions...")
def generate_predictions(sensor_data: pd.DataFrame, equipment_data: pd.DataFrame) -> pd.DataFrame:
    if sensor_data.empty:
        return pd.DataFrame()

    required_sensor_columns = [
        "equipment_id",
        "equipment_type",
        "plant_section",
        "timestamp",
        "temperature",
        "vibration",
        "pressure",
        "current",
        "rpm",
        "humidity",
        "health_score",
    ]
    missing_columns = [column for column in required_sensor_columns if column not in sensor_data.columns]
    if missing_columns:
        return pd.DataFrame()

    agent = load_agent()
    latest_sensor_data = sensor_data.copy()
    latest_sensor_data["timestamp"] = pd.to_datetime(
        latest_sensor_data["timestamp"], errors="coerce"
    )
    latest_sensor_data = (
        latest_sensor_data.dropna(subset=["timestamp"])
        .sort_values("timestamp")
        .groupby("equipment_id", as_index=False)
        .tail(1)
        .reset_index(drop=True)
    )

    predictions = []
    for _, row in latest_sensor_data.iterrows():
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

        predictions.append(
            {
                "equipment_id": row["equipment_id"],
                "equipment_type": row["equipment_type"],
                "plant_section": row["plant_section"],
                "health_score": row["health_score"],
                "failure_probability": result.get("failure_probability", 0),
                "prediction": result.get("prediction", "Unknown"),
                "remaining_useful_life_days": result.get("remaining_useful_life_days", np.nan),
                "recommended_action_window": result.get("recommended_action_window", "Review Required"),
            }
        )

    prediction_data = pd.DataFrame(predictions)
    if prediction_data.empty:
        return prediction_data

    prediction_data["failure_probability"] = pd.to_numeric(
        prediction_data["failure_probability"], errors="coerce"
    ).fillna(0).clip(0, 100)
    prediction_data["remaining_useful_life_days"] = pd.to_numeric(
        prediction_data["remaining_useful_life_days"], errors="coerce"
    )
    prediction_data["health_score"] = pd.to_numeric(
        prediction_data["health_score"], errors="coerce"
    )

    if not equipment_data.empty and "equipment_id" in equipment_data.columns:
        merge_columns = [
            column
            for column in ["equipment_id", "equipment_name", "criticality", "status", "rated_power_kw"]
            if column in equipment_data.columns
        ]
        prediction_data = prediction_data.merge(
            equipment_data[merge_columns], on="equipment_id", how="left"
        )

    prediction_data["criticality"] = prediction_data.get("criticality", "Medium").fillna("Medium")
    prediction_data["criticality_weight"] = (
        prediction_data["criticality"].map(CRITICALITY_WEIGHT).fillna(2)
    )
    prediction_data["risk_score"] = (
        prediction_data["failure_probability"] * prediction_data["criticality_weight"]
    ).round(2)
    prediction_data["risk_category"] = prediction_data["risk_score"].apply(risk_category_from_score)
    prediction_data["recommended_action_window"] = prediction_data[
        "remaining_useful_life_days"
    ].apply(action_window_from_rul)
    prediction_data["maintenance_recommendation"] = prediction_data["equipment_type"].map(
        RECOMMENDATION_BY_TYPE
    ).fillna("Inspect asset condition and schedule reliability review")

    return prediction_data


sensor_df = load_sensor_data()
equipment_df = load_equipment_master()
failure_df = load_failure_data()
maintenance_df = load_maintenance_data()
spare_parts_df = load_spare_parts_data()

require_columns(sensor_df, ["equipment_id", "timestamp"], "Sensor data")
require_columns(equipment_df, ["equipment_id", "criticality"], "Equipment master")
require_columns(failure_df, ["equipment_id", "failure_date", "downtime_hours"], "Failure records")
require_columns(maintenance_df, ["equipment_id", "maintenance_type", "cost"], "Maintenance history")

failure_df = failure_df.copy()
maintenance_df = maintenance_df.copy()
failure_df["failure_date"] = pd.to_datetime(failure_df["failure_date"], errors="coerce")
maintenance_df["maintenance_date"] = pd.to_datetime(
    maintenance_df.get("maintenance_date"), errors="coerce"
)
maintenance_df["cost"] = pd.to_numeric(maintenance_df["cost"], errors="coerce").fillna(0)
maintenance_df["duration_hours"] = pd.to_numeric(
    maintenance_df.get("duration_hours", 0), errors="coerce"
).fillna(0)
failure_df["downtime_hours"] = pd.to_numeric(
    failure_df["downtime_hours"], errors="coerce"
).fillna(0)
failure_df["repair_cost"] = pd.to_numeric(
    failure_df.get("repair_cost", 0), errors="coerce"
).fillna(0)

prediction_df = generate_predictions(sensor_df, equipment_df)
if prediction_df.empty:
    st.error("No prediction data generated. Check sensor data and prediction model inputs.")
    st.stop()

spare_summary = build_spare_summary(spare_parts_df)
if not spare_summary.empty:
    spare_columns = [
        column
        for column in [
            "equipment_type",
            "spare_name",
            "stock_available",
            "reorder_level",
            "lead_time_days",
            "cost",
            "supplier",
            "inventory_status",
        ]
        if column in spare_summary.columns
    ]
    prediction_df = prediction_df.merge(
        spare_summary[spare_columns], on="equipment_type", how="left"
    )
else:
    prediction_df["spare_name"] = "Not mapped"
    prediction_df["stock_available"] = 0
    prediction_df["reorder_level"] = 0
    prediction_df["lead_time_days"] = 0
    prediction_df["cost"] = 0
    prediction_df["supplier"] = "Not available"
    prediction_df["inventory_status"] = "Not available"

for column in ["stock_available", "reorder_level", "lead_time_days", "cost"]:
    if column in prediction_df.columns:
        prediction_df[column] = pd.to_numeric(prediction_df[column], errors="coerce").fillna(0)

prediction_df["spare_name"] = prediction_df.get("spare_name", "Not mapped").fillna("Not mapped")
prediction_df["supplier"] = prediction_df.get("supplier", "Not available").fillna("Not available")
prediction_df["inventory_status"] = prediction_df.get("inventory_status", "Not available").fillna("Not available")
prediction_df["supply_chain_risk"] = np.select(
    [
        prediction_df["remaining_useful_life_days"] < prediction_df["lead_time_days"],
        prediction_df["stock_available"] <= prediction_df["reorder_level"],
    ],
    ["HIGH - RUL below lead time", "MEDIUM - Reorder needed"],
    default="LOW - Inventory ready",
)

st.sidebar.header("Filters")
plant_filter = add_all_filter("Plant Section", prediction_df["plant_section"])
equipment_filter = add_all_filter("Equipment Type", prediction_df["equipment_type"])
criticality_filter = add_all_filter(
    "Criticality",
    prediction_df["criticality"],
    ordered_options=CRITICALITY_ORDER,
)

filtered_predictions = prediction_df.copy()
filtered_predictions = apply_filter(filtered_predictions, "plant_section", plant_filter)
filtered_predictions = apply_filter(filtered_predictions, "equipment_type", equipment_filter)
filtered_predictions = apply_filter(filtered_predictions, "criticality", criticality_filter)

filtered_failure_df = failure_df.copy()
filtered_maintenance_df = maintenance_df.copy()
for column, selected_value in [
    ("plant_section", plant_filter),
    ("equipment_type", equipment_filter),
]:
    filtered_failure_df = apply_filter(filtered_failure_df, column, selected_value)
    filtered_maintenance_df = apply_filter(filtered_maintenance_df, column, selected_value)

if criticality_filter != "All":
    matching_equipment = equipment_df.loc[
        equipment_df["criticality"].astype(str) == criticality_filter, "equipment_id"
    ]
    filtered_failure_df = filtered_failure_df[
        filtered_failure_df["equipment_id"].isin(matching_equipment)
    ]
    filtered_maintenance_df = filtered_maintenance_df[
        filtered_maintenance_df["equipment_id"].isin(matching_equipment)
    ]

if filtered_predictions.empty:
    st.warning("No assets match the selected filters.")
    st.stop()

assets_monitored = len(filtered_predictions)
critical_assets = int((filtered_predictions["risk_category"] == "Critical").sum())
high_risk_assets = int((filtered_predictions["risk_category"] == "High").sum())
immediate_assets = int(
    (filtered_predictions["recommended_action_window"] == "Immediate Action Required").sum()
)
avg_rul = round(filtered_predictions["remaining_useful_life_days"].mean(), 1)
mttr = round(filtered_failure_df["downtime_hours"].mean(), 2) if not filtered_failure_df.empty else 0
mtbf = calculate_mtbf_hours(filtered_failure_df)
availability = round((mtbf / (mtbf + mttr)) * 100, 2) if (mtbf + mttr) > 0 else 0
expected_30_day_failures = expected_failures_within(filtered_predictions, 30)

k1, k2, k3, k4, k5, k6, k7, k8 = st.columns(8)
k1.metric("Assets Monitored", assets_monitored)
k2.metric("Critical Risk Assets", critical_assets)
k3.metric("High Risk Assets", high_risk_assets)
k4.metric("Avg RUL (Days)", avg_rul)
k5.metric("Expected Failures (30 Days)", expected_30_day_failures)
k6.metric("MTBF", f"{mtbf:.1f} hrs")
k7.metric("MTTR", f"{mttr:.1f} hrs")
k8.metric("Availability", f"{availability:.2f}%")

st.divider()
c1, c2 = st.columns(2)

with c1:
    st.subheader("Failure Risk Distribution")
    risk_df = (
        filtered_predictions["risk_category"]
        .value_counts()
        .reindex(RISK_ORDER, fill_value=0)
        .rename_axis("Risk")
        .reset_index(name="Count")
    )
    fig = px.bar(
        risk_df,
        x="Risk",
        y="Count",
        color="Risk",
        category_orders={"Risk": RISK_ORDER},
        color_discrete_map=RISK_COLORS,
    )
    fig.update_layout(showlegend=False)
    st.plotly_chart(fig, use_container_width=True)

with c2:
    st.subheader("RUL Distribution")
    rul_bins = pd.cut(
        filtered_predictions["remaining_useful_life_days"],
        bins=[-1, 7, 30, 90, np.inf],
        labels=RUL_ORDER,
    )
    rul_df = (
        rul_bins.value_counts()
        .reindex(RUL_ORDER, fill_value=0)
        .rename_axis("RUL")
        .reset_index(name="Count")
    )
    fig = px.bar(rul_df, x="RUL", y="Count", category_orders={"RUL": RUL_ORDER})
    st.plotly_chart(fig, use_container_width=True)

st.divider()
st.subheader("Prediction-Based Failure Forecast")
f1, f2, f3 = st.columns(3)
f1.metric("Expected Failures (7 Days)", expected_failures_within(filtered_predictions, 7))
f2.metric("Expected Failures (30 Days)", expected_30_day_failures)
f3.metric("Expected Failures (90 Days)", expected_failures_within(filtered_predictions, 90))

forecast_df = pd.DataFrame(
    {
        "Horizon": ["7 Days", "30 Days", "90 Days"],
        "Expected Failures": [
            expected_failures_within(filtered_predictions, 7),
            expected_30_day_failures,
            expected_failures_within(filtered_predictions, 90),
        ],
    }
)
fig = px.bar(forecast_df, x="Horizon", y="Expected Failures")
st.plotly_chart(fig, use_container_width=True)

st.divider()
st.subheader("Failure Trend (Filtered Assets)")
monthly_failures = (
    filtered_failure_df.dropna(subset=["failure_date"])
    .groupby(filtered_failure_df["failure_date"].dt.to_period("M"))
    .size()
    .reset_index(name="Failures")
)
if monthly_failures.empty:
    st.info("No historical failure records match the selected filters.")
else:
    monthly_failures["failure_date"] = monthly_failures["failure_date"].astype(str)
    fig = px.line(monthly_failures, x="failure_date", y="Failures", markers=True)
    st.plotly_chart(fig, use_container_width=True)

st.divider()
st.subheader("Maintenance Cost by Type")
maintenance_cost = (
    filtered_maintenance_df.groupby("maintenance_type", as_index=False)
    .agg(Total_Cost=("cost", "sum"), Work_Orders=("maintenance_type", "size"))
    .sort_values("Total_Cost", ascending=False)
)
if maintenance_cost.empty:
    st.info("No maintenance records match the selected filters.")
else:
    fig = px.bar(
        maintenance_cost,
        x="maintenance_type",
        y="Total_Cost",
        hover_data=["Work_Orders"],
        labels={"maintenance_type": "Maintenance Type", "Total_Cost": "Total Cost"},
    )
    st.plotly_chart(fig, use_container_width=True)
    st.dataframe(maintenance_cost, use_container_width=True, hide_index=True)

st.divider()
st.subheader("Top Risk Assets")
top_risk = (
    filtered_predictions.sort_values(
        ["risk_score", "failure_probability", "criticality_weight", "health_score"],
        ascending=[False, False, False, True],
    )
    .head(20)
    .copy()
)
top_risk_display = top_risk.rename(
    columns={
        "remaining_useful_life_days": "RUL",
        "recommended_action_window": "action",
    }
)
essential_columns = [
    "equipment_id",
    "equipment_type",
    "criticality",
    "risk_score",
    "failure_probability",
    "RUL",
    "action",
]
st.dataframe(
    top_risk_display[[column for column in essential_columns if column in top_risk_display.columns]],
    use_container_width=True,
    height=500,
    hide_index=True,
)

st.divider()
st.subheader("Spare Inventory Readiness")
spare_readiness = (
    filtered_predictions.groupby(
        ["equipment_type", "spare_name", "inventory_status", "supply_chain_risk"],
        dropna=False,
        as_index=False,
    )
    .agg(
        Assets_At_Risk=("equipment_id", "count"),
        Min_RUL_Days=("remaining_useful_life_days", "min"),
        Max_Failure_Probability=("failure_probability", "max"),
        Stock_Available=("stock_available", "max"),
        Reorder_Level=("reorder_level", "max"),
        Lead_Time_Days=("lead_time_days", "max"),
    )
    .sort_values(["supply_chain_risk", "Assets_At_Risk"], ascending=[True, False])
)
st.dataframe(spare_readiness, use_container_width=True, hide_index=True)

st.divider()
st.subheader("Executive Highlights")
most_critical = top_risk.iloc[0]
common_failure = (
    filtered_failure_df["failure_type"].value_counts().idxmax()
    if "failure_type" in filtered_failure_df.columns and not filtered_failure_df.empty
    else "Not available"
)
high_or_critical = filtered_predictions[
    filtered_predictions["risk_category"].isin(["High", "Critical"])
]
most_affected_section = (
    high_or_critical["plant_section"].value_counts().idxmax()
    if not high_or_critical.empty
    else "Not available"
)
estimated_downtime_risk = round(
    (filtered_predictions["failure_probability"] / 100 * mttr).sum(), 1
)
estimated_repair_exposure = round(
    (
        filtered_predictions["failure_probability"]
        / 100
        * filtered_predictions.get("cost", pd.Series(0, index=filtered_predictions.index))
    ).sum(),
    2,
)
high_supply_chain_risk_assets = int(
    filtered_predictions["supply_chain_risk"].str.startswith("HIGH").sum()
)

summary_html = f"""
<div style="background-color:#123d27;padding:1.2rem;border-radius:0.5rem;color:#50fa8b;">
<p>• {critical_assets} assets require immediate critical-risk attention; {immediate_assets} require immediate maintenance action.</p>
<p>• Most critical asset: {most_critical['equipment_id']} ({most_critical['criticality']} criticality, risk score {most_critical['risk_score']}).</p>
<p>• Failure probability: {most_critical['failure_probability']:.2f}% | RUL: {most_critical['remaining_useful_life_days']} days.</p>
<p>• Expected failures: {expected_failures_within(filtered_predictions, 7)} in 7 days, {expected_30_day_failures} in 30 days, {expected_failures_within(filtered_predictions, 90)} in 90 days.</p>
<p>• Estimated downtime risk: {estimated_downtime_risk:,.1f} hours | Estimated repair exposure: {estimated_repair_exposure:,.0f}.</p>
<p>• Most affected section: {most_affected_section} | Most common failure: {common_failure}.</p>
<p>• Reliability: MTBF {mtbf:.2f} hrs, MTTR {mttr:.2f} hrs, availability {availability:.2f}%.</p>
<p>• Supply-chain exposure: {high_supply_chain_risk_assets} assets have RUL below spare lead time.</p>
</div>
"""
st.markdown(summary_html, unsafe_allow_html=True)
