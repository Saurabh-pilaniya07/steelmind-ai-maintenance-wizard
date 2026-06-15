import pandas as pd
from pathlib import Path


class MaintenancePlannerAgent:

    def __init__(self):

        self.base_dir = Path("data/synthetic")

        self.maintenance_df = pd.read_csv(
            self.base_dir / "maintenance_history.csv"
        )

        self.spare_df = pd.read_csv(
            self.base_dir / "spare_parts_inventory.csv"
        )

    # =====================================
    # FAILURE ACTION MAP
    # =====================================

    def get_recommended_action(
        self,
        failure_type
    ):

        actions = {

            "Bearing Failure":
            "Replace bearing assembly and lubricate shaft",

            "Motor Overheating":
            "Inspect cooling system and replace damaged components",

            "Electrical Fault":
            "Inspect wiring, relays and motor coils",

            "Pressure Spike":
            "Inspect valves and pressure control system",

            "Hydraulic Leakage":
            "Replace seals and inspect hydraulic lines",

            "Cooling Failure":
            "Inspect cooling circuit and replace faulty components",

            "Lubrication Failure":
            "Flush system and apply fresh lubricant",

            "Rotor Imbalance":
            "Perform balancing and alignment procedure"

        }

        return actions.get(
            failure_type,
            "Perform detailed inspection"
        )

    # =====================================
    # MAINTENANCE TYPE
    # =====================================

    def get_maintenance_type(
        self,
        risk_score
    ):

        if risk_score >= 85:
            return "Emergency"

        elif risk_score >= 70:
            return "Corrective"

        elif risk_score >= 50:
            return "Predictive"

        return "Preventive"

    # =====================================
    # ESTIMATED DURATION
    # =====================================

    def estimate_duration(
        self,
        failure_type
    ):

        duration_map = {

            "Bearing Failure": 4,
            "Motor Overheating": 8,
            "Electrical Fault": 10,
            "Pressure Spike": 5,
            "Hydraulic Leakage": 6,
            "Cooling Failure": 8,
            "Lubrication Failure": 3,
            "Rotor Imbalance": 5

        }

        return duration_map.get(
            failure_type,
            4
        )

    # =====================================
    # ESTIMATED COST
    # =====================================

    def estimate_cost(
        self,
        equipment_type
    ):

        rows = self.maintenance_df[
            self.maintenance_df[
                "equipment_type"
            ] == equipment_type
        ]

        if rows.empty:
            return 15000
        
        return round(
            rows["cost"].mean(),
            2
        )

    # =====================================
    # SPARE RECOMMENDATION
    # =====================================

    def get_required_spares(
        self,
        equipment_type,
        top_n=5
    ):

        spares = self.spare_df[
            self.spare_df["equipment_type"]
            == equipment_type
        ]

        if spares.empty:
            return []

        return (
            spares[
                "spare_name"
            ]
            .dropna()
            .astype(str)
            .drop_duplicates()
            .head(top_n)
            .tolist()
        )

    # =====================================
    # COMPLETE PLAN
    # =====================================

    def generate_plan(

        self,

        equipment_type,

        failure_type,

        risk_score,

        priority

    ):

        action = (
            self.get_recommended_action(
                failure_type
            )
        )

        maintenance_type = (
            self.get_maintenance_type(
                risk_score
            )
        )

        duration = (
            self.estimate_duration(
                failure_type
            )
        )

        cost = (
            self.estimate_cost(
                equipment_type
            )
        )

        spares = (
            self.get_required_spares(
                equipment_type
            )
        )

        return {

            "recommended_action":
            action,

            "maintenance_type":
            maintenance_type,

            "estimated_duration_hours":
            duration,

            "estimated_cost":
            cost,

            "priority":
            priority,

            "required_spares":
            spares

        }


# =========================================
# TEST
# =========================================

if __name__ == "__main__":

    agent = MaintenancePlannerAgent()

    plan = agent.generate_plan(

        equipment_type="Motor",

        failure_type="Bearing Failure",

        risk_score=59,

        priority="P3"

    )

    print("\n" + "=" * 60)
    print("MAINTENANCE PLAN")
    print("=" * 60)

    for k, v in plan.items():

        print(f"{k}: {v}")