from agents.diagnosis_agent import DiagnosisAgent
from agents.risk_agent import RiskAgent
from agents.prediction_agent import PredictionAgent
from agents.maintenance_planner_agent import (
    MaintenancePlannerAgent
)


class OrchestratorAgent:

    def __init__(self):

        self.diagnosis_agent = (
            DiagnosisAgent()
        )

        self.risk_agent = (
            RiskAgent()
        )

        self.prediction_agent = (
            PredictionAgent()
        )

        self.maintenance_agent = (
            MaintenancePlannerAgent()
        )

    # =====================================
    # COMPLETE ANALYSIS
    # =====================================

    def analyze_incident(

        self,

        equipment_id,

        equipment_type,

        temperature,

        vibration,

        pressure,

        current,

        health_score,

        anomaly_flag

    ):

        diagnosis = (

            self.diagnosis_agent
            .diagnose(

                temperature=
                temperature,

                vibration=
                vibration,

                pressure=
                pressure,

                current=
                current

            )

        )

        failure_type = (

            diagnosis["diagnosis"]
            ["failure_type"]

        )

        risk = (

            self.risk_agent
            .assess_risk(

                equipment_id=
                equipment_id,

                equipment_type=
                equipment_type,

                failure_type=
                failure_type

            )

        )

        prediction = (

            self.prediction_agent
            .predict(

                temperature=
                temperature,

                vibration=
                vibration,

                pressure=
                pressure,

                current=
                current,

                rpm=
                1600,

                humidity=
                55,

                health_score=
                health_score

            )

        )

        plan = (

            self.maintenance_agent
            .generate_plan(

                equipment_type=
                equipment_type,

                failure_type=
                failure_type,

                risk_score=
                risk["risk_score"],

                priority=
                risk["priority"]

            )

        )

        return {

            "diagnosis":
            diagnosis,

            "risk":
            risk,

            "prediction":
            prediction,

            "maintenance_plan":
            plan

        }


# =========================================
# TEST
# =========================================

if __name__ == "__main__":

    agent = OrchestratorAgent()

    result = (

        agent
        .analyze_incident(

            equipment_id=
            "MTR-0001",

            equipment_type=
            "Motor",

            temperature=
            122,

            vibration=
            9.4,

            pressure=
            None,

            current=
            180,

            health_score=
            45,

            anomaly_flag=
            1

        )

    )

    print("\n" + "=" * 60)
    print("STEELMIND AI REPORT")
    print("=" * 60)

    print(
        "\nFAILURE:"
    )

    print(
        result["diagnosis"]
        ["diagnosis"]
        ["failure_type"]
    )

    print(
        "\nCONFIDENCE:"
    )

    print(
        result["diagnosis"]
        ["diagnosis"]
        ["confidence"]
    )

    print(
        "\nRISK SCORE:"
    )

    print(
        result["risk"]
        ["risk_score"]
    )

    print(
        "\nFAILURE PROBABILITY:"
    )

    print(
        result["prediction"]
        ["failure_probability"]
    )

    print(
        "\nRUL (Days):"
    )

    print(
        result["prediction"]
        ["remaining_useful_life_days"]
    )

    print(
        "\nACTION:"
    )

    print(
        result["maintenance_plan"]
        ["recommended_action"]
    )

    print(
        "\nSPARES:"
    )

    for item in result[
        "maintenance_plan"
    ][
        "required_spares"
    ]:

        print(
            f"- {item}"
        )