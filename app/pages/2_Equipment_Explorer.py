import streamlit as st
import pandas as pd

st.set_page_config(
    page_title="Equipment Explorer",
    layout="wide"
)

st.title("Equipment Explorer")

# LOAD DATA

equipment_df = pd.read_csv(
    "data/synthetic/equipment_master.csv"
)

maintenance_df = pd.read_csv(
    "data/synthetic/maintenance_history.csv"
)

failure_df = pd.read_csv(
    "data/synthetic/failure_records.csv"
)

# EQUIPMENT SELECTOR

equipment_id = st.selectbox(

    "Select Equipment",

    sorted(
        equipment_df[
            "equipment_id"
        ].unique()
    )

)

selected_equipment = equipment_df[

    equipment_df[
        "equipment_id"
    ] == equipment_id

].iloc[0]

# EQUIPMENT PROFILE

st.subheader(
    "Equipment Profile"
)

col1, col2, col3, col4 = st.columns(4)

col1.metric(
    "Equipment Type",
    selected_equipment[
        "equipment_type"
    ]
)

col2.metric(
    "Plant Section",
    selected_equipment[
        "plant_section"
    ]
)

col3.metric(
    "Manufacturer",
    selected_equipment[
        "manufacturer"
    ]
)

col4.metric(
    "Criticality",
    selected_equipment[
        "criticality"
    ]
)

st.divider()

criticality = selected_equipment["criticality"]

if criticality == "Critical":
    st.error("🔴 Critical Asset")

elif criticality == "High":
    st.warning("🟠 High Risk Asset")

elif criticality == "Medium":
    st.info("🔵 Medium Risk Asset")

else:
    st.success("🟢 Low Risk Asset")

# ASSET DETAILS

left, right = st.columns(2)

with left:

    st.subheader(
        "Asset Information"
    )

    st.dataframe(

        selected_equipment
        .to_frame()
        .reset_index(),

        use_container_width=True

    )

with right:

    st.subheader(
        "Status Overview"
    )

    st.metric(

        "Current Status",

        selected_equipment[
            "status"
        ]

    )

    st.metric(

        "Installation Date",

        selected_equipment[
            "installation_date"
        ]

    )

# MAINTENANCE HISTORY

st.divider()

st.subheader(
    "Maintenance History"
)

maintenance_records = (

    maintenance_df[

        maintenance_df[
            "equipment_id"
        ] == equipment_id

    ]

)

st.write(
    f"Records Found: {len(maintenance_records)}"
)

st.dataframe(

    maintenance_records,

    use_container_width=True

)

# FAILURE HISTORY

st.divider()

st.subheader(
    "Failure History"
)

failure_records = (

    failure_df[

        failure_df[
            "equipment_id"
        ] == equipment_id

    ]

)

st.write(
    f"Failures Found: {len(failure_records)}"
)

st.dataframe(

    failure_records,

    use_container_width=True

)

import plotly.express as px

if not failure_records.empty:

    chart_df = (
        failure_records["failure_type"]
        .value_counts()
        .reset_index()
    )

    chart_df.columns = [
        "failure_type",
        "count"
    ]

    fig = px.bar(

        chart_df,

        x="failure_type",

        y="count",

        title="Failure Distribution"

    )

    st.plotly_chart(
        fig,
        use_container_width=True
    )

# COST ANALYSIS

if not maintenance_records.empty:

    st.divider()

    st.subheader(
        "Maintenance Cost Summary"
    )

    total_cost = (

        maintenance_records[
            "cost"
        ].sum()

    )

    avg_cost = (

        maintenance_records[
            "cost"
        ].mean()

    )

    col1, col2 = st.columns(2)

    col1.metric(

        "Total Maintenance Cost",

        f"₹ {total_cost:,.0f}"

    )

    col2.metric(

        "Average Maintenance Cost",

        f"₹ {avg_cost:,.0f}"

    )