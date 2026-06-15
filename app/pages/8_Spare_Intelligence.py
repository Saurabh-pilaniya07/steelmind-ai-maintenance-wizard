import sys
from pathlib import Path

import numpy as np
import pandas as pd
import plotly.express as px
import streamlit as st

ROOT_DIR = Path(__file__).resolve().parents[2]

if str(ROOT_DIR) not in sys.path:
    sys.path.append(str(ROOT_DIR))


st.set_page_config(
    page_title="Spare Intelligence",
    layout="wide",
)

st.title("Spare Intelligence")
st.markdown(
    "Inventory optimization, spare parts risk management, supplier analytics, "
    "procurement prioritization and reorder intelligence."
)

INVENTORY_STATUS_ORDER = ["All", "Healthy", "Low Stock", "Out of Stock"]
ABC_COLORS = {"A": "#e74c3c", "B": "#f1c40f", "C": "#2ecc71"}
RISK_COLORS = {
    "Critical": "#e74c3c",
    "High": "#e67e22",
    "Medium": "#f1c40f",
    "Low": "#2ecc71",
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
def load_spares() -> pd.DataFrame:
    return safe_read_csv(ROOT_DIR / "data" / "synthetic" / "spare_parts_inventory.csv")


@st.cache_data(show_spinner=False)
def load_failures() -> pd.DataFrame:
    return safe_read_csv(ROOT_DIR / "data" / "synthetic" / "failure_records.csv")


@st.cache_data(show_spinner=False)
def load_maintenance() -> pd.DataFrame:
    return safe_read_csv(ROOT_DIR / "data" / "synthetic" / "maintenance_history.csv")


def require_columns(df: pd.DataFrame, required_columns: list[str], dataset_name: str) -> None:
    missing_columns = [column for column in required_columns if column not in df.columns]
    if missing_columns:
        st.error(f"{dataset_name} is missing required columns: {', '.join(missing_columns)}")
        st.stop()


def add_all_filter(label: str, values: pd.Series) -> str:
    options = ["All"] + sorted(values.dropna().astype(str).unique().tolist())
    return st.sidebar.selectbox(label, options, index=0)


def apply_filter(df: pd.DataFrame, column: str, selected_value: str) -> pd.DataFrame:
    if selected_value == "All" or column not in df.columns:
        return df
    return df[df[column].astype(str) == selected_value]


def inventory_status(row: pd.Series) -> str:
    if row["stock_available"] <= 0:
        return "Out of Stock"
    if row["stock_available"] <= row["reorder_level"]:
        return "Low Stock"
    return "Healthy"


def procurement_risk(row: pd.Series) -> str:
    if row["stock_available"] <= 0:
        return "Critical"
    if row["stock_available"] <= row["reorder_level"] and row["lead_time_days"] > 30:
        return "Critical"
    if row["stock_available"] <= row["reorder_level"]:
        return "High"
    if row["lead_time_days"] > 30:
        return "Medium"
    return "Low"


def suggested_order_qty(row: pd.Series) -> int:
    target_stock = max(row["reorder_level"] * 2, row["stock_available"])
    return int(max(target_stock - row["stock_available"], 0))


def add_abc_classification(df: pd.DataFrame) -> pd.DataFrame:
    if df.empty:
        return df

    classified = df.sort_values("inventory_value", ascending=False).copy()
    total_value = classified["inventory_value"].sum()

    if total_value <= 0:
        classified["abc_class"] = "C"
        classified["cumulative_value_pct"] = 0.0
        return classified

    classified["cumulative_value_pct"] = (
        classified["inventory_value"].cumsum() / total_value * 100
    )
    classified["abc_class"] = np.select(
        [
            classified["cumulative_value_pct"] <= 70,
            classified["cumulative_value_pct"] <= 90,
        ],
        ["A", "B"],
        default="C",
    )
    return classified


def month_span(date_series: pd.Series) -> float:
    dates = pd.to_datetime(date_series, errors="coerce").dropna()
    if dates.empty:
        return 1.0
    days = max((dates.max() - dates.min()).days, 1)
    return max(days / 30.44, 1.0)


def style_risk_rows(row: pd.Series) -> list[str]:
    color = {
        "Critical": "background-color: #5c1f1f; color: #ffffff;",
        "High": "background-color: #5a3514; color: #ffffff;",
        "Medium": "background-color: #4d4414; color: #ffffff;",
        "Low": "background-color: #173d28; color: #ffffff;",
    }.get(row.get("Risk", "Low"), "")
    return [color] * len(row)


spares_df = load_spares()
failure_df = load_failures()
maintenance_df = load_maintenance()

require_columns(
    spares_df,
    [
        "spare_id",
        "spare_name",
        "equipment_type",
        "stock_available",
        "reorder_level",
        "supplier",
        "lead_time_days",
        "cost",
    ],
    "Spare parts inventory",
)
require_columns(failure_df, ["failure_id", "equipment_type"], "Failure records")
require_columns(maintenance_df, ["maintenance_id", "equipment_type"], "Maintenance history")

spares_df = spares_df.copy()
failure_df = failure_df.copy()
maintenance_df = maintenance_df.copy()

for column in ["stock_available", "reorder_level", "lead_time_days", "cost"]:
    spares_df[column] = pd.to_numeric(spares_df[column], errors="coerce").fillna(0)

spares_df["inventory_value"] = spares_df["stock_available"] * spares_df["cost"]
spares_df["inventory_status"] = spares_df.apply(inventory_status, axis=1)
spares_df["procurement_risk"] = spares_df.apply(procurement_risk, axis=1)
spares_df["suggested_order_qty"] = spares_df.apply(suggested_order_qty, axis=1)
spares_df["critical_spare"] = spares_df.get("critical_spare", "No").astype(str)
spares_df = add_abc_classification(spares_df)

if "maintenance_date" in maintenance_df.columns:
    maintenance_df["maintenance_date"] = pd.to_datetime(
        maintenance_df["maintenance_date"], errors="coerce"
    )
if "failure_date" in failure_df.columns:
    failure_df["failure_date"] = pd.to_datetime(failure_df["failure_date"], errors="coerce")

st.sidebar.header("Filters")
equipment_filter = add_all_filter("Equipment Type", spares_df["equipment_type"])
supplier_filter = add_all_filter("Supplier", spares_df["supplier"])
inventory_status_filter = st.sidebar.selectbox(
    "Inventory Status",
    INVENTORY_STATUS_ORDER,
    index=0,
)

filtered_df = spares_df.copy()
filtered_df = apply_filter(filtered_df, "equipment_type", equipment_filter)
filtered_df = apply_filter(filtered_df, "supplier", supplier_filter)
filtered_df = apply_filter(filtered_df, "inventory_status", inventory_status_filter)

filtered_failure_df = apply_filter(failure_df, "equipment_type", equipment_filter)
filtered_maintenance_df = apply_filter(maintenance_df, "equipment_type", equipment_filter)

if filtered_df.empty:
    st.warning("No spare parts match the selected filters.")
    st.stop()

low_stock_df = filtered_df[filtered_df["inventory_status"] == "Low Stock"]
out_of_stock_df = filtered_df[filtered_df["inventory_status"] == "Out of Stock"]
potential_stockout_df = filtered_df[
    (filtered_df["stock_available"] <= filtered_df["reorder_level"])
    & (filtered_df["lead_time_days"] > 30)
]

inventory_value = round(filtered_df["inventory_value"].sum(), 2)
total_spares = len(filtered_df)
low_stock = len(low_stock_df)
out_of_stock = len(out_of_stock_df)
potential_stockout_risks = len(potential_stockout_df)
supplier_count = filtered_df["supplier"].nunique()
avg_lead_time = round(filtered_df["lead_time_days"].mean(), 1)
avg_unit_cost = round(filtered_df["cost"].mean(), 2)

k1, k2, k3, k4, k5, k6, k7 = st.columns(7)
k1.metric("Total Spares", total_spares)
k2.metric("Inventory Value", f"{inventory_value / 1000000:.2f}M")
k3.metric("Low Stock Items", low_stock)
k4.metric("Out of Stock", out_of_stock)
k5.metric("Potential Stockout Risks", potential_stockout_risks)
k6.metric("Suppliers", supplier_count)
k7.metric("Avg Lead Time", f"{avg_lead_time:.1f} days")

st.divider()
c1, c2 = st.columns(2)

with c1:
    st.subheader("Inventory Health")
    health_df = (
        filtered_df["inventory_status"]
        .value_counts()
        .reindex(["Healthy", "Low Stock", "Out of Stock"], fill_value=0)
        .rename_axis("Status")
        .reset_index(name="Count")
    )
    fig = px.pie(
        health_df,
        names="Status",
        values="Count",
        color="Status",
        color_discrete_map={
            "Healthy": "#2ecc71",
            "Low Stock": "#f1c40f",
            "Out of Stock": "#e74c3c",
        },
    )
    st.plotly_chart(fig, use_container_width=True)

with c2:
    st.subheader("Inventory Value by Equipment")
    value_df = (
        filtered_df.groupby("equipment_type", as_index=False)["inventory_value"]
        .sum()
        .sort_values("inventory_value", ascending=False)
    )
    fig = px.bar(
        value_df,
        x="equipment_type",
        y="inventory_value",
        labels={"equipment_type": "Equipment Type", "inventory_value": "Inventory Value"},
    )
    st.plotly_chart(fig, use_container_width=True)

st.divider()
st.subheader("Low Stock & Reorder Alerts")
reorder_df = filtered_df[filtered_df["inventory_status"].isin(["Low Stock", "Out of Stock"])].copy()
reorder_display_cols = [
    "spare_id",
    "spare_name",
    "equipment_type",
    "inventory_status",
    "stock_available",
    "reorder_level",
    "lead_time_days",
    "supplier",
    "suggested_order_qty",
]
if reorder_df.empty:
    st.success("No low-stock or out-of-stock items for the selected filters.")
else:
    st.dataframe(
        reorder_df[reorder_display_cols].sort_values(
            ["inventory_status", "lead_time_days"], ascending=[False, False]
        ),
        use_container_width=True,
        height=380,
        hide_index=True,
    )

st.divider()
st.subheader("Supplier Analytics")
supplier_df = (
    filtered_df.groupby("supplier", as_index=False)
    .agg(
        Spare_Count=("spare_id", "count"),
        Avg_Lead_Time=("lead_time_days", "mean"),
        Inventory_Value=("inventory_value", "sum"),
        Low_Stock_Items=("inventory_status", lambda status: status.isin(["Low Stock", "Out of Stock"]).sum()),
        Potential_Stockout_Risks=(
            "procurement_risk",
            lambda risk: risk.isin(["Critical", "High"]).sum(),
        ),
    )
    .sort_values("Potential_Stockout_Risks", ascending=False)
)
fig = px.bar(
    supplier_df,
    x="supplier",
    y="Potential_Stockout_Risks",
    hover_data=["Spare_Count", "Avg_Lead_Time", "Inventory_Value"],
    labels={"supplier": "Supplier", "Potential_Stockout_Risks": "Risk Items"},
)
st.plotly_chart(fig, use_container_width=True)
st.dataframe(supplier_df, use_container_width=True, hide_index=True)

st.divider()
st.subheader("Spare Demand by Equipment Type")
failure_demand = (
    filtered_failure_df.groupby("equipment_type")
    .size()
    .rename("Failure_Count")
    .reset_index()
)
maintenance_demand = (
    filtered_maintenance_df.groupby("equipment_type")
    .size()
    .rename("Maintenance_Count")
    .reset_index()
)
demand_df = pd.merge(
    maintenance_demand,
    failure_demand,
    on="equipment_type",
    how="outer",
).fillna(0)
demand_df["Maintenance_Count"] = demand_df["Maintenance_Count"].astype(int)
demand_df["Failure_Count"] = demand_df["Failure_Count"].astype(int)
demand_df["Total_Demand_Signal"] = demand_df["Maintenance_Count"] + demand_df["Failure_Count"]
demand_df = demand_df.sort_values("Total_Demand_Signal", ascending=False)

if demand_df.empty:
    st.info("No maintenance or failure demand records match the selected filters.")
else:
    fig = px.bar(
        demand_df,
        x="equipment_type",
        y="Total_Demand_Signal",
        hover_data=["Maintenance_Count", "Failure_Count"],
        labels={
            "equipment_type": "Equipment Type",
            "Total_Demand_Signal": "Maintenance + Failure Count",
        },
    )
    st.plotly_chart(fig, use_container_width=True)
    st.dataframe(demand_df, use_container_width=True, hide_index=True)

st.divider()
st.subheader("Predicted Spare Consumption")
maintenance_months = month_span(
    filtered_maintenance_df["maintenance_date"]
    if "maintenance_date" in filtered_maintenance_df.columns
    else pd.Series(dtype="datetime64[ns]")
)
failure_months = month_span(
    filtered_failure_df["failure_date"]
    if "failure_date" in filtered_failure_df.columns
    else pd.Series(dtype="datetime64[ns]")
)
analysis_months = max(maintenance_months, failure_months, 1.0)

consumption_df = demand_df.copy()
if not consumption_df.empty:
    consumption_df["Predicted_Parts_Per_Month"] = (
        consumption_df["Total_Demand_Signal"] / analysis_months
    ).round(1)
    consumption_df = consumption_df.sort_values("Predicted_Parts_Per_Month", ascending=False)
    fig = px.bar(
        consumption_df,
        x="equipment_type",
        y="Predicted_Parts_Per_Month",
        labels={
            "equipment_type": "Equipment Type",
            "Predicted_Parts_Per_Month": "Predicted Parts / Month",
        },
    )
    st.plotly_chart(fig, use_container_width=True)
    st.dataframe(
        consumption_df[
            [
                "equipment_type",
                "Predicted_Parts_Per_Month",
                "Maintenance_Count",
                "Failure_Count",
                "Total_Demand_Signal",
            ]
        ],
        use_container_width=True,
        hide_index=True,
    )
else:
    st.info("Predicted spare consumption could not be calculated for the selected filters.")

st.divider()
st.subheader("Top Procurement Risks")
procurement_risks = filtered_df.sort_values(
    ["procurement_risk", "lead_time_days", "stock_available"],
    ascending=[True, False, True],
).copy()
procurement_risks["Risk"] = procurement_risks["procurement_risk"]
procurement_display = procurement_risks[
    [
        "spare_name",
        "equipment_type",
        "Risk",
        "stock_available",
        "reorder_level",
        "lead_time_days",
        "supplier",
        "suggested_order_qty",
    ]
].head(25)
procurement_display = procurement_display.sort_values(
    by="Risk",
    key=lambda risk: risk.map({"Critical": 0, "High": 1, "Medium": 2, "Low": 3}),
)
st.dataframe(
    procurement_display.style.apply(style_risk_rows, axis=1),
    use_container_width=True,
    height=500,
    hide_index=True,
)

st.divider()
st.subheader("ABC Inventory Analysis")
abc_summary = (
    filtered_df.groupby("abc_class", as_index=False)
    .agg(
        Spare_Count=("spare_id", "count"),
        Inventory_Value=("inventory_value", "sum"),
        Avg_Lead_Time=("lead_time_days", "mean"),
        Low_Stock_Items=("inventory_status", lambda status: status.isin(["Low Stock", "Out of Stock"]).sum()),
    )
    .sort_values("abc_class")
)
fig = px.bar(
    abc_summary,
    x="abc_class",
    y="Inventory_Value",
    color="abc_class",
    color_discrete_map=ABC_COLORS,
    labels={"abc_class": "ABC Class", "Inventory_Value": "Inventory Value"},
)
fig.update_layout(showlegend=False)
st.plotly_chart(fig, use_container_width=True)
st.dataframe(abc_summary, use_container_width=True, hide_index=True)

st.divider()
st.subheader("Executive Summary")
top_risk = procurement_display.iloc[0] if not procurement_display.empty else None
top_equipment = (
    demand_df.iloc[0]["equipment_type"] if not demand_df.empty else "Not available"
)
class_a_value = abc_summary.loc[abc_summary["abc_class"] == "A", "Inventory_Value"].sum()
class_a_share = round((class_a_value / inventory_value * 100), 1) if inventory_value else 0

if top_risk is not None:
    top_risk_text = (
        f"{top_risk['spare_name']} ({top_risk['Risk']} risk, "
        f"stock {top_risk['stock_available']}, lead time {top_risk['lead_time_days']} days)"
    )
else:
    top_risk_text = "No procurement risks found"

summary_html = f"""
<div style="background-color:#123d27;padding:1.2rem;border-radius:0.5rem;color:#50fa8b;">
<h3>Inventory Intelligence Summary</h3>
<p>• Total inventory value: {inventory_value:,.0f} across {total_spares:,} spare items.</p>
<p>• Potential stockout risks: {potential_stockout_risks} items where stock is at/below reorder level and lead time exceeds 30 days.</p>
<p>• Low stock items: {low_stock}; out of stock items: {out_of_stock}; average lead time: {avg_lead_time:.1f} days.</p>
<p>• Top procurement risk: {top_risk_text}.</p>
<p>• Top spare-consuming equipment type: {top_equipment}.</p>
<p>• ABC analysis: Class A items hold {class_a_share}% of inventory value and should receive the tightest procurement controls.</p>
<h4>Recommended Actions</h4>
<p>• Prioritize purchase orders for Critical and High procurement risks.</p>
<p>• Review synthetic cost assumptions if inventory value appears inflated.</p>
<p>• Align reorder levels with predicted spare consumption by equipment type.</p>
<p>• Negotiate lead-time improvements with suppliers contributing the most stockout risk.</p>
</div>
"""
st.markdown(summary_html, unsafe_allow_html=True)
