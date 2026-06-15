import pandas as pd
import numpy as np
import random
from datetime import datetime, timedelta
from pathlib import Path

# =========================
# CONFIG
# =========================

SEED = 42
TOTAL_EQUIPMENT = 2500

random.seed(SEED)
np.random.seed(SEED)

# =========================
# OUTPUT PATH
# =========================

output_dir = Path("data/synthetic")
output_dir.mkdir(parents=True, exist_ok=True)

# =========================
# MASTER DATA
# =========================

plant_sections = [
    "Raw Material Handling",
    "Coke Oven Plant",
    "Blast Furnace",
    "Steel Melting Shop",
    "Continuous Casting",
    "Rolling Mill",
    "Power Plant",
    "Water Treatment Plant",
    "Finished Goods Yard"
]

manufacturers = [
    "Siemens",
    "ABB",
    "Schneider Electric",
    "Hitachi",
    "Bosch Rexroth",
    "Mitsubishi Electric",
    "WEG",
    "Emerson"
]

equipment_distribution = {
    "Motor": 550,
    "Pump": 375,
    "Conveyor": 450,
    "Fan": 300,
    "Compressor": 200,
    "Gearbox": 225,
    "Hydraulic System": 150,
    "Crane": 100,
    "Blower": 75,
    "Heat Exchanger": 75
}

equipment_prefix = {
    "Motor": "MTR",
    "Pump": "PMP",
    "Conveyor": "CNV",
    "Fan": "FAN",
    "Compressor": "CMP",
    "Gearbox": "GBX",
    "Hydraulic System": "HDS",
    "Crane": "CRN",
    "Blower": "BLW",
    "Heat Exchanger": "HEX"
}

power_ranges = {
    "Motor": (15, 500),
    "Pump": (10, 300),
    "Conveyor": (20, 400),
    "Fan": (10, 250),
    "Compressor": (50, 600),
    "Gearbox": (20, 350),
    "Hydraulic System": (25, 450),
    "Crane": (50, 700),
    "Blower": (15, 250),
    "Heat Exchanger": (10, 150)
}

criticality_levels = ["Low", "Medium", "High", "Critical"]
criticality_probs = [0.15, 0.35, 0.35, 0.15]

status_levels = ["Running", "Maintenance", "Standby", "Shutdown"]
status_probs = [0.80, 0.10, 0.08, 0.02]

# =========================
# DATE GENERATOR
# =========================

start_date = datetime(2010, 1, 1)
end_date = datetime(2024, 12, 31)

date_range_days = (end_date - start_date).days

# =========================
# DATA GENERATION
# =========================

records = []

for equipment_type, count in equipment_distribution.items():

    prefix = equipment_prefix[equipment_type]

    for i in range(1, count + 1):

        equipment_id = f"{prefix}-{i:04d}"

        installation_date = (
            start_date +
            timedelta(days=random.randint(0, date_range_days))
        ).date()

        power_min, power_max = power_ranges[equipment_type]

        rated_power_kw = round(
            random.uniform(power_min, power_max),
            2
        )

        expected_life_years = random.randint(8, 25)

        records.append({
            "equipment_id": equipment_id,
            "equipment_name": f"{equipment_type}_{i}",
            "equipment_type": equipment_type,
            "plant_section": random.choice(plant_sections),
            "manufacturer": random.choice(manufacturers),
            "installation_date": installation_date,
            "criticality": np.random.choice(
                criticality_levels,
                p=criticality_probs
            ),
            "rated_power_kw": rated_power_kw,
            "expected_life_years": expected_life_years,
            "status": np.random.choice(
                status_levels,
                p=status_probs
            )
        })

# =========================
# CREATE DATAFRAME
# =========================

equipment_df = pd.DataFrame(records)

# =========================
# VALIDATION
# =========================

assert len(equipment_df) == TOTAL_EQUIPMENT

assert equipment_df["equipment_id"].nunique() == TOTAL_EQUIPMENT

# =========================
# SAVE CSV
# =========================

csv_path = output_dir / "equipment_master.csv"

equipment_df.to_csv(csv_path, index=False)

# =========================
# DISPLAY SUMMARY
# =========================

print("=" * 60)
print("Equipment Master Dataset Created")
print("=" * 60)

print("\nShape:")
print(equipment_df.shape)

print("\nEquipment Type Distribution:")
print(equipment_df["equipment_type"].value_counts())

print("\nCriticality Distribution:")
print(equipment_df["criticality"].value_counts())

print("\nStatus Distribution:")
print(equipment_df["status"].value_counts())

print("\nSample Records:")
print(equipment_df.head())

print(f"\nSaved To: {csv_path}")