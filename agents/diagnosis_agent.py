from agents.knowledge_agent import KnowledgeAgent


class DiagnosisAgent:

    def __init__(self):

        self.knowledge_agent = (
            KnowledgeAgent()
        )

    # =====================================
    # FAILURE RULE ENGINE
    # =====================================

    def detect_failure(
        self,
        temperature=None,
        vibration=None,
        pressure=None,
        current=None
    ):

        evidence = []

        failure_type = "Normal Operation"

        confidence = 50

        risk_level = "Low"

        # -------------------------
        # Bearing Failure
        # -------------------------

        if (
            temperature is not None
            and vibration is not None
            and temperature > 90
            and vibration > 8
        ):

            failure_type = (
                "Bearing Failure"
            )

            confidence = 92

            risk_level = "High"

            evidence.extend([
                "Temperature > 90°C",
                "Vibration > 8 mm/s"
            ])

        # -------------------------
        # Motor Overheating
        # -------------------------

        elif (
            temperature is not None
            and current is not None
            and temperature > 110
            and current > 220
        ):

            failure_type = (
                "Motor Overheating"
            )

            confidence = 95

            risk_level = (
                "Critical"
            )

            evidence.extend([
                "Temperature > 110°C",
                "Current > 220A"
            ])

        # -------------------------
        # Pressure Spike
        # -------------------------

        elif (
            pressure is not None
            and pressure > 15
        ):

            failure_type = (
                "Pressure Spike"
            )

            confidence = 90

            risk_level = "High"

            evidence.append(
                "Pressure > 15 bar"
            )

        # -------------------------
        # Hydraulic Leakage
        # -------------------------

        elif (
            pressure is not None
            and pressure < 2
        ):

            failure_type = (
                "Hydraulic Leakage"
            )

            confidence = 88

            risk_level = "Medium"

            evidence.append(
                "Pressure < 2 bar"
            )

        # -------------------------
        # Electrical Fault
        # -------------------------

        elif (
            current is not None
            and current > 250
        ):

            failure_type = (
                "Electrical Fault"
            )

            confidence = 90

            risk_level = (
                "Critical"
            )

            evidence.append(
                "Current > 250A"
            )

        return {

            "failure_type":
            failure_type,

            "confidence":
            confidence,

            "risk_level":
            risk_level,

            "evidence":
            evidence

        }

    # =====================================
    # COMPLETE DIAGNOSIS
    # =====================================

    def diagnose(
        self,
        temperature=None,
        vibration=None,
        pressure=None,
        current=None
    ):

        diagnosis = (
            self.detect_failure(
                temperature,
                vibration,
                pressure,
                current
            )
        )

        query = (
            diagnosis[
                "failure_type"
            ]
        )

        knowledge = (
            self.knowledge_agent
            .answer_question(
                query
            )
        )

        return {

            "diagnosis":
            diagnosis,

            "knowledge":
            knowledge

        }


# =========================================
# TEST
# =========================================

if __name__ == "__main__":

    agent = DiagnosisAgent()

    result = agent.diagnose(

        temperature=122,

        vibration=9.4,

        pressure=None,

        current=180

    )

    print("\n" + "=" * 60)

    print("DIAGNOSIS RESULT")

    print("=" * 60)

    diagnosis = (
        result["diagnosis"]
    )

    print(
        f"\nFailure Type: "
        f"{diagnosis['failure_type']}"
    )

    print(
        f"Confidence: "
        f"{diagnosis['confidence']}%"
    )

    print(
        f"Risk Level: "
        f"{diagnosis['risk_level']}"
    )

    print("\nEvidence:")

    for item in diagnosis[
        "evidence"
    ]:

        print(
            f"- {item}"
        )

    print("\nKnowledge Sources:")

    for source in result[
        "knowledge"
    ][
        "retrieved_sources"
    ]:

        print(
            f"- {source}"
        )