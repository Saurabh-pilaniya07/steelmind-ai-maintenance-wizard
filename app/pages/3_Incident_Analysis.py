import sys
from pathlib import Path

ROOT_DIR = Path(__file__).resolve().parents[2]

if str(ROOT_DIR) not in sys.path:
    sys.path.append(str(ROOT_DIR))

import pandas as pd
import streamlit as st

from agents.orchestrator_agent import (
    OrchestratorAgent
)

# PAGE CONFIG

st.set_page_config(
    page_title="Incident Analysis",
    layout="wide"
)

st.title("Incident Analysis")

st.markdown(
    """
    Select an equipment asset and provide current sensor readings
    to perform AI-powered failure diagnosis, risk assessment,
    prediction, and maintenance planning.
    """
)

# LOAD DATA

equipment_df = pd.read_csv(
    "data/synthetic/equipment_master.csv"
)

# EQUIPMENT SELECTION

selected_equipment = st.selectbox(
    "Select Equipment",
    sorted(
        equipment_df[
            "equipment_id"
        ].unique()
    )
)

equipment_match = equipment_df[
    equipment_df["equipment_id"]
    == selected_equipment
]

if equipment_match.empty:

    st.error(
        "Equipment not found."
    )

    st.stop()

equipment_row = equipment_match.iloc[0]

# EQUIPMENT PROFILE

st.subheader(
    "Current Asset Selection"
)

c1, c2, c3, c4 = st.columns(4)

c1.metric(
    "Equipment ID",
    equipment_row["equipment_id"]
)

c2.metric(
    "Equipment Type",
    equipment_row["equipment_type"]
)

c3.metric(
    "Plant Section",
    equipment_row["plant_section"]
)

c4.metric(
    "Criticality",
    equipment_row["criticality"]
)

if equipment_row["criticality"] == "Critical":

    st.error(
        "🔴 Critical Asset"
    )

elif equipment_row["criticality"] == "High":

    st.warning(
        "🟠 High Risk Asset"
    )

elif equipment_row["criticality"] == "Medium":

    st.info(
        "🔵 Medium Risk Asset"
    )

else:

    st.success(
        "🟢 Low Risk Asset"
    )

st.divider()

# SENSOR INPUTS

st.subheader(
    "Sensor Readings"
)

col1, col2 = st.columns(2)

with col1:

    temperature = st.number_input(
        "Temperature (°C)",
        value=122.0
    )

    vibration = st.number_input(
        "Vibration (mm/s)",
        value=9.4
    )

    pressure = st.number_input(
        "Pressure (0 if not applicable)",
        value=0.0
    )

with col2:

    current = st.number_input(
        "Current (A)",
        value=180.0
    )

    health_score = st.slider(
        "Health Score",
        0,
        100,
        45
    )

st.divider()

# ANALYSIS BUTTON

if st.button(
    "Analyze Incident",
    type="primary"
):

    try:

        with st.spinner(
            "Running AI Agents..."
        ):

            orchestrator = (
                OrchestratorAgent()
            )

            result = (
                orchestrator
                .analyze_incident(

                    equipment_id=
                    equipment_row[
                        "equipment_id"
                    ],

                    equipment_type=
                    equipment_row[
                        "equipment_type"
                    ],

                    temperature=
                    temperature,

                    vibration=
                    vibration,

                    pressure=
                    pressure,

                    current=
                    current,

                    health_score=
                    health_score,

                    anomaly_flag=
                    1

                )
            )

        st.success(
            "Analysis Complete"
        )

        st.divider()

        # KPI RESULTS

        c1, c2, c3, c4 = st.columns(4)

        c1.metric(

            "Failure Type",

            result["diagnosis"]
            ["diagnosis"]
            ["failure_type"]

        )

        c2.metric(

            "Confidence",

            f"{result['diagnosis']['diagnosis']['confidence']}%"

        )

        c3.metric(

            "Risk Score",

            result["risk"]
            ["risk_score"]

        )

        c4.metric(

            "RUL (Days)",

            result["prediction"]
            [
                "remaining_useful_life_days"
            ]

        )

        st.divider()

        # DETAILS

        left, right = st.columns(2)

        with left:

            st.subheader(
                "Prediction"
            )

            st.metric(

                "Failure Probability",

                f"{result['prediction']['failure_probability']:.2f}%"

            )

            st.metric(

                "Business Impact",

                result["risk"]
                ["business_impact"]

            )

            st.metric(

                "Priority",

                result["risk"]
                ["priority"]

            )

        with right:

            st.subheader(
                "Recommended Action"
            )

            st.info(

                result[
                    "maintenance_plan"
                ][
                    "recommended_action"
                ]

            )

            st.subheader(
                "Required Spares"
            )

            for spare in (

                result[
                    "maintenance_plan"
                ][
                    "required_spares"
                ]

            ):

                st.write(
                    f"• {spare}"
                )

        st.divider()

        # RAW RESULTS

        with st.expander(
            "Detailed Analysis Report"
        ):

            st.subheader(
                "Diagnosis"
            )

            st.write(
                f"Failure Type: {result['diagnosis']['diagnosis']['failure_type']}"
            )

            st.write(
                f"Confidence: {result['diagnosis']['diagnosis']['confidence']}%"
            )

            st.write(
                f"Risk Level: {result['diagnosis']['diagnosis']['risk_level']}"
            )

            st.subheader(
                "Evidence"
            )

            for item in result["diagnosis"]["diagnosis"]["evidence"]:

                st.write(
                    f"{item}"
                )

            st.subheader(
                "Risk Assessment"
            )

            st.write(
                f"Risk Score: {result['risk']['risk_score']}"
            )

            st.write(
                f"Business Impact: {result['risk']['business_impact']}"
            )

            st.write(
                f"Priority: {result['risk']['priority']}"
            )

            st.subheader(
                "Prediction"
            )

            st.write(
                f"Failure Probability: {result['prediction']['failure_probability']:.2f}%"
            )

            st.write(
                f"Remaining Useful Life: {result['prediction']['remaining_useful_life_days']} Days"
            )

            st.subheader(
                "Maintenance Plan"
            )

            st.write(
                result["maintenance_plan"]["recommended_action"]
            )

    except Exception as e:

        st.error(
            f"Analysis Failed: {str(e)}"
        )