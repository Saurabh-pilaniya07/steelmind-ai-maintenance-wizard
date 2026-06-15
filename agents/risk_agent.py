import pandas as pd
from pathlib import Path


class RiskAgent:

    def __init__(self):

        self.base_dir = Path("data/synthetic")

        self.equipment_df = pd.read_csv(
            self.base_dir / "equipment_master.csv"
        )

        self.spare_df = pd.read_csv(
            self.base_dir / "spare_parts_inventory.csv"
        )

        self.failure_df = pd.read_csv(
            self.base_dir / "failure_records.csv"
        )

    # =====================================
    # FAILURE RISK SCORE
    # =====================================

    def get_failure_risk(self, failure_type):

        risk_map = {

            "Bearing Failure": 75,
            "Rotor Imbalance": 70,
            "Pressure Spike": 78,
            "Hydraulic Leakage": 65,
            "Lubrication Failure": 72,
            "Electrical Fault": 95,
            "Motor Overheating": 92,
            "Cooling Failure": 90,
            "Normal Operation": 10

        }

        return risk_map.get(
            failure_type,
            50
        )

    # =====================================
    # CRITICALITY SCORE
    # =====================================

    def get_criticality_score(
        self,
        equipment_id
    ):

        row = self.equipment_df[
            self.equipment_df[
                "equipment_id"
            ] == equipment_id
        ]

        if row.empty:
            return 50

        criticality = (
            row.iloc[0]["criticality"]
        )

        mapping = {

            "Low": 25,
            "Medium": 50,
            "High": 75,
            "Critical": 100

        }

        return mapping.get(
            criticality,
            50
        )

    # =====================================
    # SPARE PART RISK
    # =====================================

    def get_spare_risk(
        self,
        equipment_type
    ):

        spares = self.spare_df[
            self.spare_df[
                "equipment_type"
            ] == equipment_type
        ]

        if len(spares) == 0:
            return 90

        critical_spares = len(
            spares[
                spares[
                    "critical_spare"
                ] == "Yes"
            ]
        )

        ratio = (
            critical_spares /
            len(spares)
        )

        return round(
            ratio * 100
        )

    # =====================================
    # DOWNTIME ESTIMATION
    # =====================================

    def estimate_downtime(
        self,
        failure_type
    ):

        rows = self.failure_df[
            self.failure_df[
                "failure_type"
            ] == failure_type
        ]

        if rows.empty:
            return 12

        return round(
            rows[
                "downtime_hours"
            ].mean(),
            1
        )

    # =====================================
    # BUSINESS IMPACT
    # =====================================

    def calculate_business_impact(
        self,
        risk_score
    ):

        if risk_score >= 85:
            return "Critical"

        elif risk_score >= 70:
            return "High"

        elif risk_score >= 50:
            return "Medium"

        return "Low"

    # =====================================
    # COMPLETE ASSESSMENT
    # =====================================

    def assess_risk(

        self,

        equipment_id,

        equipment_type,

        failure_type

    ):

        failure_score = (
            self.get_failure_risk(
                failure_type
            )
        )

        criticality_score = (
            self.get_criticality_score(
                equipment_id
            )
        )

        spare_score = (
            self.get_spare_risk(
                equipment_type
            )
        )

        risk_score = round(

            (
                failure_score * 0.5
                +
                criticality_score * 0.3
                +
                spare_score * 0.2
            )

        )

        downtime = (
            self.estimate_downtime(
                failure_type
            )
        )

        impact = (
            self.calculate_business_impact(
                risk_score
            )
        )

        priority = "P4"

        if risk_score >= 85:
            priority = "P1"

        elif risk_score >= 70:
            priority = "P2"

        elif risk_score >= 50:
            priority = "P3"

        return {

            "failure_type":
            failure_type,

            "risk_score":
            risk_score,

            "business_impact":
            impact,

            "priority":
            priority,

            "estimated_downtime":
            downtime,

            "criticality_score":
            criticality_score,

            "spare_risk":
            spare_score

        }


# =========================================
# TEST
# =========================================

if __name__ == "__main__":

    agent = RiskAgent()

    result = agent.assess_risk(

        equipment_id="MTR-0001",

        equipment_type="Motor",

        failure_type="Bearing Failure"

    )

    print("\n" + "=" * 60)
    print("RISK ASSESSMENT")
    print("=" * 60)

    for k, v in result.items():

        print(
            f"{k}: {v}"
        )