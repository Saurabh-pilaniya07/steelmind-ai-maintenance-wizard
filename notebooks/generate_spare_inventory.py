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

OUTPUT_FILE = BASE_DIR / "spare_parts_inventory.csv"

# ==========================================
# MASTER DATA
# ==========================================

suppliers = [
    "Siemens Parts Division",
    "ABB Industrial",
    "Bosch Rexroth",
    "Schneider Services",
    "Mitsubishi Components",
    "Emerson Industrial"
]

warehouse_locations = [
    "WH-A",
    "WH-B",
    "WH-C",
    "WH-D",
    "Central Warehouse"
]

equipment_spares = {

    "Motor": [
        "Motor Bearing Kit",
        "Motor Coil",
        "Rotor Assembly",
        "Cooling Fan"
    ],

    "Pump": [
        "Pump Impeller",
        "Pump Seal",
        "Pump Bearing"
    ],

    "Conveyor": [
        "Conveyor Roller",
        "Drive Motor",
        "Conveyor Belt"
    ],

    "Fan": [
        "Fan Blade",
        "Fan Bearing"
    ],

    "Compressor": [
        "Compressor Valve",
        "Compressor Seal",
        "Compressor Bearing"
    ],

    "Gearbox": [
        "Gear Set",
        "Lubrication Kit"
    ],

    "Hydraulic System": [
        "Hydraulic Seal",
        "Hydraulic Pump",
        "Hydraulic Hose"
    ],

    "Crane": [
        "Crane Cable",
        "Brake Assembly"
    ],

    "Blower": [
        "Blower Motor",
        "Blower Fan"
    ],

    "Heat Exchanger": [
        "Cooling Tube",
        "Heat Exchanger Plate"
    ]
}

# ==========================================
# GENERATION
# ==========================================

records = []

for i in range(1, 3001):

    equipment_type = random.choice(
        list(
            equipment_spares.keys()
        )
    )

    spare_name = random.choice(
        equipment_spares[equipment_type]
    )

    critical_spare = np.random.choice(
        ["Yes", "No"],
        p=[0.35, 0.65]
    )

    stock_available = random.randint(
        0,
        150
    )

    reorder_level = random.randint(
        10,
        40
    )

    lead_time_days = random.randint(
        1,
        60
    )

    cost = round(
        random.uniform(
            500,
            100000
        ),
        2
    )

    last_restock_date = (
        datetime(
            2025,
            12,
            31
        )
        -
        timedelta(
            days=random.randint(
                1,
                365
            )
        )
    )

    records.append({

        "spare_id":
        f"SP-{i:06d}",

        "spare_name":
        spare_name,

        "equipment_type":
        equipment_type,

        "stock_available":
        stock_available,

        "reorder_level":
        reorder_level,

        "supplier":
        random.choice(
            suppliers
        ),

        "lead_time_days":
        lead_time_days,

        "cost":
        cost,

        "warehouse_location":
        random.choice(
            warehouse_locations
        ),

        "critical_spare":
        critical_spare,

        "last_restock_date":
        last_restock_date
    })

# ==========================================
# DATAFRAME
# ==========================================

spare_df = pd.DataFrame(records)

# ==========================================
# SAVE
# ==========================================

spare_df.to_csv(
    OUTPUT_FILE,
    index=False
)

# ==========================================
# SUMMARY
# ==========================================

print("=" * 60)
print("SPARE INVENTORY GENERATED")
print("=" * 60)

print("\nShape:")
print(spare_df.shape)

print("\nCritical Spare Distribution:")
print(
    spare_df["critical_spare"]
    .value_counts()
)

print("\nEquipment Type Distribution:")
print(
    spare_df["equipment_type"]
    .value_counts()
)

print(f"\nSaved To: {OUTPUT_FILE}")

spare_df.shape
spare_df.head()
spare_df["critical_spare"].value_counts()
spare_df["equipment_type"].value_counts().head(10)