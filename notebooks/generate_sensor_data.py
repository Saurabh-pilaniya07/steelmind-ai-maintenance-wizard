from datetime import datetime, timedelta
from pathlib import Path
import pandas as pd
import numpy as np
import random

SEED = 42
random.seed(SEED)
np.random.seed(SEED)

BASE_DIR = Path("data/synthetic")
EQUIPMENT_FILE = BASE_DIR / "equipment_master.csv"
OUTPUT_DIR = BASE_DIR / "sensor_data"
OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

equipment_df = pd.read_csv(EQUIPMENT_FILE)

print("=" * 60)
print("STEELMIND AI - PRODUCTION SENSOR GENERATOR")
print("=" * 60)
print(f"Equipment Loaded: {len(equipment_df)}")

SENSOR_RULES = {
    "Motor": {"temperature": (45, 85), "vibration": (1, 5), "current": (30, 200), "rpm": (1200, 3000)},
    "Pump": {"temperature": (40, 80), "pressure": (4, 12), "vibration": (1, 4), "current": (20, 150)},
    "Conveyor": {"temperature": (40, 90), "vibration": (1, 6), "current": (40, 180), "rpm": (500, 1800)},
    "Fan": {"temperature": (35, 75), "vibration": (1, 5), "rpm": (800, 2500)},
    "Compressor": {"temperature": (45, 85), "pressure": (5, 14), "vibration": (1, 5), "current": (40, 220)},
    "Gearbox": {"temperature": (40, 80), "vibration": (1, 5)},
    "Hydraulic System": {"pressure": (4, 15), "temperature": (35, 75)},
    "Crane": {"current": (40, 250), "temperature": (35, 80), "vibration": (1, 4)},
    "Blower": {"pressure": (3, 10), "temperature": (35, 75), "rpm": (800, 2200)},
    "Heat Exchanger": {"temperature": (40, 90), "pressure": (3, 10)}
}

FAILURE_SCENARIOS = {
    "Bearing Failure": {"temperature": (95, 120), "vibration": (8, 12)},
    "Motor Overheating": {"temperature": (105, 140), "current": (220, 300)},
    "Electrical Fault": {"current": (250, 350)},
    "Rotor Imbalance": {"vibration": (8, 15), "rpm": (300, 4000)},
    "Pressure Spike": {"pressure": (15, 20)},
    "Hydraulic Leakage": {"pressure": (0.5, 2.5)},
    "Cooling Failure": {"temperature": (110, 150)},
    "Lubrication Failure": {"temperature": (90, 110), "vibration": (6, 10)}
}

EQUIPMENT_FAILURE_MAP = {
    "Motor": ["Bearing Failure", "Motor Overheating", "Electrical Fault", "Rotor Imbalance"],
    "Pump": ["Bearing Failure", "Pressure Spike"],
    "Conveyor": ["Bearing Failure", "Motor Overheating"],
    "Fan": ["Rotor Imbalance", "Bearing Failure"],
    "Compressor": ["Pressure Spike", "Cooling Failure", "Lubrication Failure"],
    "Gearbox": ["Bearing Failure", "Lubrication Failure"],
    "Hydraulic System": ["Hydraulic Leakage", "Pressure Spike"],
    "Crane": ["Electrical Fault"],
    "Blower": ["Rotor Imbalance", "Pressure Spike"],
    "Heat Exchanger": ["Cooling Failure"]
}

FAILURE_WEIGHTS = {
    "Bearing Failure": 0.30,
    "Motor Overheating": 0.20,
    "Electrical Fault": 0.08,
    "Rotor Imbalance": 0.15,
    "Pressure Spike": 0.10,
    "Hydraulic Leakage": 0.05,
    "Cooling Failure": 0.04,
    "Lubrication Failure": 0.08
}

def generate_normal_reading(equipment_type):
    rules = SENSOR_RULES[equipment_type]
    row = {"temperature": np.nan, "vibration": np.nan, "pressure": np.nan, "current": np.nan, "rpm": np.nan}
    for sensor, limits in rules.items():
        row[sensor] = round(np.random.uniform(limits[0], limits[1]), 2)
    return row

def inject_failure(reading, scenario):
    failed = reading.copy()
    for sensor, limits in FAILURE_SCENARIOS[scenario].items():
        failed[sensor] = round(np.random.uniform(limits[0], limits[1]), 2)
    return failed

def calculate_health_score(reading):
    health = 100
    temp = reading.get("temperature")
    vib = reading.get("vibration")
    pressure = reading.get("pressure")
    current = reading.get("current")

    if pd.notna(temp):
        if temp > 90: health -= 35
        elif temp > 80: health -= 15

    if pd.notna(vib):
        if vib > 8: health -= 35
        elif vib > 5: health -= 15

    if pd.notna(current):
        if current > 250: health -= 35
        elif current > 200: health -= 15

    if pd.notna(pressure):
        if pressure > 15 or pressure < 2:
            health -= 25

    health += np.random.randint(-5, 6)
    return max(0, min(100, int(health)))

def weighted_failure_choice(equipment_type):
    available = EQUIPMENT_FAILURE_MAP[equipment_type]
    weights = [FAILURE_WEIGHTS.get(f, 0.1) for f in available]
    total = sum(weights)
    weights = [w / total for w in weights]
    return np.random.choice(available, p=weights)

def build_sensor_record(equipment_row, timestamp):
    equipment_type = equipment_row["equipment_type"]
    reading = generate_normal_reading(equipment_type)

    anomaly_flag = 0
    failure_type = None

    if random.random() < 0.03:
        anomaly_flag = 1
        failure_type = weighted_failure_choice(equipment_type)
        reading = inject_failure(reading, failure_type)

    health_score = calculate_health_score(reading)

    return {
        "timestamp": timestamp,
        "equipment_id": equipment_row["equipment_id"],
        "equipment_type": equipment_type,
        "plant_section": equipment_row["plant_section"],
        "manufacturer": equipment_row["manufacturer"],
        "criticality": equipment_row["criticality"],
        "temperature": reading["temperature"],
        "vibration": reading["vibration"],
        "pressure": reading["pressure"],
        "current": reading["current"],
        "rpm": reading["rpm"],
        "humidity": round(np.random.uniform(20, 80), 2),
        "health_score": health_score,
        "anomaly_flag": anomaly_flag,
        "failure_type": failure_type
    }

equipment_weights = equipment_df["equipment_type"].map(
    equipment_df["equipment_type"].value_counts(normalize=True)
)

def generate_month_data(year, month, records_per_month=5000):
    records = []
    start_date = datetime(year, month, 1)

    end_date = datetime(year + (month == 12), 1 if month == 12 else month + 1, 1)
    total_seconds = int((end_date - start_date).total_seconds())

    for i in range(1, records_per_month + 1):
        idx = np.random.choice(equipment_df.index, p=equipment_weights/equipment_weights.sum())
        equipment_row = equipment_df.loc[idx]

        timestamp = start_date + timedelta(seconds=random.randint(0, total_seconds - 1))

        record = build_sensor_record(equipment_row, timestamp)
        record["reading_id"] = f"RD-{year}{month:02d}-{i:06d}"
        records.append(record)

    cols = ["reading_id","timestamp","equipment_id","equipment_type","plant_section",
            "manufacturer","criticality","temperature","vibration","pressure",
            "current","rpm","humidity","health_score","anomaly_flag","failure_type"]

    return pd.DataFrame(records)[cols]

if __name__ == "__main__":
    total_records = 0

    for year in [2024, 2025]:
        for month in range(1, 13):
            df = generate_month_data(year, month, 5000)

            filename = f"sensor_readings_{year}_{month:02d}.csv"
            filepath = OUTPUT_DIR / filename

            df.to_csv(filepath, index=False)

            total_records += len(df)

            print(f"Created: {filename} | Rows: {len(df)}")

    print("=" * 60)
    print(f"TOTAL RECORDS GENERATED: {total_records:,}")
    print("=" * 60)
