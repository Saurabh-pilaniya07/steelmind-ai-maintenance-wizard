from datetime import datetime, timedelta
from pathlib import Path
import pandas as pd
import numpy as np
import random

# ==========================================
# CONFIG
# ==========================================

SEED = 42

random.seed(SEED)
np.random.seed(SEED)

BASE_DIR = Path("data/synthetic")

EQUIPMENT_FILE = BASE_DIR / "equipment_master.csv"

OUTPUT_FILE = BASE_DIR / "anomaly_alerts.csv"

equipment_df = pd.read_csv(EQUIPMENT_FILE)

# ==========================================
# ALERT MASTER DATA
# ==========================================

ALERT_TYPES = {

    "Overheating Alert": {
        "severity": ["High", "Critical"],
        "action": "Inspect Cooling System"
    },

    "High Vibration Alert": {
        "severity": ["Medium", "High"],
        "action": "Inspect Bearings and Alignment"
    },

    "Pressure Spike Alert": {
        "severity": ["Medium", "High"],
        "action": "Check Pressure Relief System"
    },

    "Electrical Fault Alert": {
        "severity": ["High", "Critical"],
        "action": "Perform Electrical Diagnostics"
    },

    "Cooling Failure Alert": {
        "severity": ["High", "Critical"],
        "action": "Inspect Cooling Circuit"
    },

    "Hydraulic Leakage Alert": {
        "severity": ["Medium", "High"],
        "action": "Inspect Hydraulic Seals"
    },

    "Lubrication Alert": {
        "severity": ["Medium", "High"],
        "action": "Perform Lubrication Check"
    }
}

STATUS_VALUES = [
    "Open",
    "In Progress",
    "Resolved"
]

STATUS_WEIGHTS = [
    0.15,
    0.20,
    0.65
]

ENGINEERS = [
    f"Engineer_{i:03d}"
    for i in range(1, 51)
]

# ==========================================
# DATE RANGE
# ==========================================

START_DATE = datetime(2024, 1, 1)
END_DATE = datetime(2025, 12, 31)

TOTAL_DAYS = (END_DATE - START_DATE).days

# ==========================================
# HEALTH SCORE GENERATOR
# ==========================================

def generate_health_score(severity):

    if severity == "Critical":
        return random.randint(10, 40)

    if severity == "High":
        return random.randint(40, 65)

    if severity == "Medium":
        return random.randint(65, 85)

    return random.randint(85, 100)

# ==========================================
# RESOLUTION HOURS
# ==========================================

def generate_resolution_time(status):

    if status == "Open":
        return np.nan

    if status == "In Progress":
        return round(
            random.uniform(1, 24),
            1
        )

    return round(
        random.uniform(2, 72),
        1
    )

# ==========================================
# GENERATION
# ==========================================

records = []

for i in range(1, 3001):

    equipment = equipment_df.sample(
        1
    ).iloc[0]

    alert_type = random.choice(
        list(ALERT_TYPES.keys())
    )

    severity = random.choice(
        ALERT_TYPES[alert_type]["severity"]
    )

    status = np.random.choice(
        STATUS_VALUES,
        p=STATUS_WEIGHTS
    )

    alert_timestamp = (
        START_DATE +
        timedelta(
            days=random.randint(
                0,
                TOTAL_DAYS
            ),
            hours=random.randint(0, 23),
            minutes=random.randint(0, 59)
        )
    )

    records.append({

        "alert_id":
        f"ALT-{i:06d}",

        "equipment_id":
        equipment["equipment_id"],

        "equipment_type":
        equipment["equipment_type"],

        "plant_section":
        equipment["plant_section"],

        "alert_timestamp":
        alert_timestamp,

        "alert_type":
        alert_type,

        "severity":
        severity,

        "health_score":
        generate_health_score(
            severity
        ),

        "recommended_action":
        ALERT_TYPES[
            alert_type
        ]["action"],

        "assigned_engineer":
        random.choice(
            ENGINEERS
        ),

        "status":
        status,

        "resolution_time_hours":
        generate_resolution_time(
            status
        )
    })

# ==========================================
# DATAFRAME
# ==========================================

alerts_df = pd.DataFrame(records)

# ==========================================
# SAVE
# ==========================================

alerts_df.to_csv(
    OUTPUT_FILE,
    index=False
)

# ==========================================
# SUMMARY
# ==========================================

print("=" * 60)
print("ANOMALY ALERTS GENERATED")
print("=" * 60)

print("\nShape:")
print(alerts_df.shape)

print("\nAlert Type Distribution:")
print(
    alerts_df["alert_type"]
    .value_counts()
)

print("\nStatus Distribution:")
print(
    alerts_df["status"]
    .value_counts()
)

print("\nSeverity Distribution:")
print(
    alerts_df["severity"]
    .value_counts()
)

print(f"\nSaved To: {OUTPUT_FILE}")

alerts_df.shape
alerts_df.head()
alerts_df["alert_type"].value_counts()
alerts_df["status"].value_counts()
alerts_df["severity"].value_counts()