import pandas as pd
import random
from datetime import datetime, timedelta
from pathlib import Path

# =====================================
# CONFIG
# =====================================

NUM_RECORDS = 100

OUTPUT_FILE = (
    "data/feedback/feedback_history.csv"
)

# =====================================
# SAMPLE DATA
# =====================================

equipment_ids = [

    "MTR-0001",
    "MTR-0002",
    "MTR-0003",

    "GBX-0001",
    "GBX-0002",

    "CMP-0001",
    "CMP-0002",

    "CRN-0001",

    "FAN-0001",
    "FAN-0002"

]

failure_types = [

    "Bearing Failure",
    "Motor Overheating",
    "Rotor Imbalance",
    "Pressure Spike",
    "Electrical Fault",
    "Lubrication Failure",
    "Cooling Failure"

]

recommendations = {

    "Bearing Failure":
    "Replace bearing assembly",

    "Motor Overheating":
    "Inspect cooling system",

    "Rotor Imbalance":
    "Perform rotor balancing",

    "Pressure Spike":
    "Check pressure relief valve",

    "Electrical Fault":
    "Inspect electrical circuit",

    "Lubrication Failure":
    "Replace lubricant and filter",

    "Cooling Failure":
    "Repair cooling fan"
}

comments = [

    "Issue resolved successfully",

    "Performance improved after repair",

    "Monitoring required",

    "Temporary fix applied",

    "Root cause identified",

    "Recommended follow-up inspection",

    "Maintenance completed successfully"

]

# =====================================
# GENERATE DATA
# =====================================

rows = []

for _ in range(NUM_RECORDS):

    failure = random.choice(
        failure_types
    )

    resolved = random.choices(
        ["Yes", "No"],
        weights=[85, 15],
        k=1
    )[0]

    rating = random.choices(
        [1, 2, 3, 4, 5],
        weights=[5, 10, 20, 30, 35],
        k=1
    )[0]

    row = {

        "timestamp":

        datetime.now()

        -

        timedelta(

            days=random.randint(
                0,
                90
            )

        ),

        "equipment_id":

        random.choice(
            equipment_ids
        ),

        "failure_type":
        failure,

        "recommendation":

        recommendations[
            failure
        ],

        "rating":
        rating,

        "resolved":
        resolved,

        "comments":

        random.choice(
            comments
        )

    }

    rows.append(row)

# =====================================
# SAVE
# =====================================

df = pd.DataFrame(
    rows
)

Path(
    "data/feedback"
).mkdir(

    parents=True,

    exist_ok=True

)

df.to_csv(

    OUTPUT_FILE,

    index=False

)

print("\n" + "=" * 60)

print(
    "FEEDBACK DATA GENERATED"
)

print("=" * 60)

print(
    f"Records: {len(df)}"
)

print(
    f"File: {OUTPUT_FILE}"
)

print("\nSample:")

print(
    df.head()
)