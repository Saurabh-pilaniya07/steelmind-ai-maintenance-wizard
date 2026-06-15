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

OUTPUT_FILE = BASE_DIR / "maintenance_history.csv"

equipment_df = pd.read_csv(EQUIPMENT_FILE)

# ==========================================
# MASTER DATA
# ==========================================

maintenance_types = [
    "Preventive",
    "Predictive",
    "Corrective",
    "Emergency"
]

maintenance_weights = [
    0.35,
    0.25,
    0.30,
    0.10
]

status_values = [
    "Completed",
    "In Progress",
    "Cancelled"
]

status_weights = [
    0.90,
    0.08,
    0.02
]

parts_used = [
    "Bearing Kit",
    "Hydraulic Seal",
    "Motor Coil",
    "Cooling Fan",
    "Lubricant",
    "Pressure Valve",
    "Rotor Assembly",
    "Electrical Cable",
    "Gear Set",
    "Pump Impeller"
]

engineers = [
    f"Engineer_{i:03d}"
    for i in range(1, 51)
]

maintenance_actions = [
    "Bearing Replacement",
    "Lubrication",
    "Seal Replacement",
    "Motor Rewinding",
    "Alignment Correction",
    "Cooling System Repair",
    "Electrical Diagnostics",
    "Pressure Relief",
    "Rotor Balancing",
    "Preventive Inspection"
]

remarks_pool = [
    "Equipment restored successfully",
    "Performance improved after maintenance",
    "Further monitoring recommended",
    "Issue resolved and validated",
    "Follow-up inspection scheduled",
    "Spare parts replaced successfully",
    "Temporary fix applied",
    "Equipment returned to service"
]

# ==========================================
# DATE RANGE
# ==========================================

START_DATE = datetime(2024, 1, 1)
END_DATE = datetime(2025, 12, 31)

TOTAL_DAYS = (END_DATE - START_DATE).days

# ==========================================
# GENERATION
# ==========================================

records = []

for i in range(1, 10001):

    equipment = equipment_df.sample(1).iloc[0]

    maintenance_type = np.random.choice(
        maintenance_types,
        p=maintenance_weights
    )

    status = np.random.choice(
        status_values,
        p=status_weights
    )

    maintenance_date = (
        START_DATE +
        timedelta(
            days=random.randint(
                0,
                TOTAL_DAYS
            )
        )
    )

    duration_hours = round(
        random.uniform(
            1,
            24
        ),
        1
    )

    cost = round(
        random.uniform(
            500,
            50000
        ),
        2
    )

    records.append({

        "maintenance_id":
        f"MAIN-{i:06d}",

        "equipment_id":
        equipment["equipment_id"],

        "equipment_type":
        equipment["equipment_type"],

        "maintenance_type":
        maintenance_type,

        "maintenance_date":
        maintenance_date,

        "engineer":
        random.choice(engineers),

        "work_order_id":
        f"WO-{100000+i}",

        "maintenance_action":
        random.choice(
            maintenance_actions
        ),

        "duration_hours":
        duration_hours,

        "cost":
        cost,

        "parts_used":
        random.choice(
            parts_used
        ),

        "status":
        status,

        "remarks":
        random.choice(
            remarks_pool
        )
    })

# ==========================================
# DATAFRAME
# ==========================================

maintenance_df = pd.DataFrame(records)

# ==========================================
# SAVE
# ==========================================

maintenance_df.to_csv(
    OUTPUT_FILE,
    index=False
)

# ==========================================
# SUMMARY
# ==========================================

print("=" * 60)
print("MAINTENANCE HISTORY GENERATED")
print("=" * 60)

print("\nShape:")
print(maintenance_df.shape)

print("\nMaintenance Type Distribution:")
print(
    maintenance_df["maintenance_type"]
    .value_counts()
)

print("\nStatus Distribution:")
print(
    maintenance_df["status"]
    .value_counts()
)

print(f"\nSaved To: {OUTPUT_FILE}")

maintenance_df.shape
maintenance_df.head()
maintenance_df["maintenance_type"].value_counts()
maintenance_df["status"].value_counts()