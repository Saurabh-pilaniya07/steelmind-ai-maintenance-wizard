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

OUTPUT_FILE = BASE_DIR / "failure_records.csv"

equipment_df = pd.read_csv(EQUIPMENT_FILE)

# ==========================================
# FAILURE KNOWLEDGE BASE
# ==========================================

FAILURE_DETAILS = {

    "Bearing Failure": {
        "severity": ["Medium", "High"],
        "root_cause": [
            "Bearing Wear",
            "Poor Lubrication",
            "Contamination"
        ],
        "action": [
            "Bearing Replacement",
            "Lubrication"
        ]
    },

    "Motor Overheating": {
        "severity": ["High", "Critical"],
        "root_cause": [
            "Cooling System Failure",
            "Overload Condition"
        ],
        "action": [
            "Cooling System Repair",
            "Load Adjustment"
        ]
    },

    "Electrical Fault": {
        "severity": ["High", "Critical"],
        "root_cause": [
            "Electrical Short",
            "Insulation Failure"
        ],
        "action": [
            "Motor Rewinding",
            "Electrical Diagnostics"
        ]
    },

    "Rotor Imbalance": {
        "severity": ["Medium", "High"],
        "root_cause": [
            "Misalignment",
            "Rotor Damage"
        ],
        "action": [
            "Alignment Correction",
            "Rotor Balancing"
        ]
    },

    "Pressure Spike": {
        "severity": ["Medium", "High"],
        "root_cause": [
            "Pressure Build-up",
            "Valve Failure"
        ],
        "action": [
            "Valve Replacement",
            "Pressure Relief"
        ]
    },

    "Hydraulic Leakage": {
        "severity": ["Medium", "High"],
        "root_cause": [
            "Hydraulic Seal Damage"
        ],
        "action": [
            "Seal Replacement"
        ]
    },

    "Cooling Failure": {
        "severity": ["High", "Critical"],
        "root_cause": [
            "Cooling System Failure"
        ],
        "action": [
            "Cooling System Repair"
        ]
    },

    "Lubrication Failure": {
        "severity": ["Medium", "High"],
        "root_cause": [
            "Poor Lubrication"
        ],
        "action": [
            "Lubrication"
        ]
    }
}

# ==========================================
# EQUIPMENT FAILURE MAP
# ==========================================

EQUIPMENT_FAILURE_MAP = {

    "Motor": [
        "Bearing Failure",
        "Motor Overheating",
        "Electrical Fault",
        "Rotor Imbalance"
    ],

    "Pump": [
        "Bearing Failure",
        "Pressure Spike"
    ],

    "Conveyor": [
        "Bearing Failure",
        "Motor Overheating"
    ],

    "Fan": [
        "Rotor Imbalance",
        "Bearing Failure"
    ],

    "Compressor": [
        "Pressure Spike",
        "Cooling Failure",
        "Lubrication Failure"
    ],

    "Gearbox": [
        "Bearing Failure",
        "Lubrication Failure"
    ],

    "Hydraulic System": [
        "Hydraulic Leakage",
        "Pressure Spike"
    ],

    "Crane": [
        "Electrical Fault"
    ],

    "Blower": [
        "Rotor Imbalance",
        "Pressure Spike"
    ],

    "Heat Exchanger": [
        "Cooling Failure"
    ]
}

# ==========================================
# ENGINEERS
# ==========================================

engineers = [
    f"Engineer_{i:03d}"
    for i in range(1, 51)
]

# ==========================================
# COST & DOWNTIME LOGIC
# ==========================================

DOWNTIME_MAP = {
    "Low": (1, 4),
    "Medium": (4, 12),
    "High": (12, 48),
    "Critical": (48, 120)
}

COST_MAP = {
    "Low": (500, 3000),
    "Medium": (3000, 10000),
    "High": (10000, 50000),
    "Critical": (50000, 200000)
}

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

for i in range(1, 5001):

    equipment = equipment_df.sample(1).iloc[0]

    equipment_type = equipment["equipment_type"]

    failure_type = random.choice(
        EQUIPMENT_FAILURE_MAP[equipment_type]
    )

    details = FAILURE_DETAILS[failure_type]

    severity = random.choice(
        details["severity"]
    )

    root_cause = random.choice(
        details["root_cause"]
    )

    action = random.choice(
        details["action"]
    )

    downtime_min, downtime_max = DOWNTIME_MAP[severity]

    downtime_hours = round(
        random.uniform(
            downtime_min,
            downtime_max
        ),
        1
    )

    cost_min, cost_max = COST_MAP[severity]

    repair_cost = round(
        random.uniform(
            cost_min,
            cost_max
        ),
        2
    )

    failure_date = (
        START_DATE +
        timedelta(
            days=random.randint(
                0,
                TOTAL_DAYS
            )
        )
    )

    resolved_date = (
        failure_date +
        timedelta(
            hours=downtime_hours
        )
    )

    records.append({

        "failure_id":
        f"FAIL-{i:06d}",

        "equipment_id":
        equipment["equipment_id"],

        "equipment_type":
        equipment_type,

        "plant_section":
        equipment["plant_section"],

        "failure_type":
        failure_type,

        "severity":
        severity,

        "root_cause":
        root_cause,

        "downtime_hours":
        downtime_hours,

        "repair_cost":
        repair_cost,

        "failure_date":
        failure_date,

        "resolved_date":
        resolved_date,

        "engineer":
        random.choice(
            engineers
        ),

        "maintenance_action":
        action
    })

# ==========================================
# DATAFRAME
# ==========================================

failure_df = pd.DataFrame(records)

# ==========================================
# SAVE
# ==========================================

failure_df.to_csv(
    OUTPUT_FILE,
    index=False
)

# ==========================================
# SUMMARY
# ==========================================

print("=" * 60)
print("FAILURE RECORDS GENERATED")
print("=" * 60)

print("\nShape:")
print(failure_df.shape)

print("\nFailure Type Distribution:")
print(
    failure_df["failure_type"]
    .value_counts()
)

print("\nSeverity Distribution:")
print(
    failure_df["severity"]
    .value_counts()
)

print(f"\nSaved To: {OUTPUT_FILE}")