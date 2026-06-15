import joblib
import pandas as pd


class PredictionAgent:

    def __init__(self):

        self.model = joblib.load(
            "models/failure_detector.pkl"
        )

    # =====================================
    # ML FAILURE PROBABILITY
    # =====================================

    def predict_failure_probability(

        self,

        temperature,
        vibration,
        pressure,
        current,
        rpm,
        humidity,
        health_score

    ):

        data = pd.DataFrame([{

            "temperature": temperature,
            "vibration": vibration,
            "pressure": pressure if pressure is not None else 0,
            "current": current if current is not None else 0,
            "rpm": rpm if rpm is not None else 0,
            "humidity": humidity,
            "health_score": health_score

        }])

        prediction = self.model.predict(
            data
        )[0]

        probability = (

            self.model
            .predict_proba(data)[0][1]

        )

        return {

            "prediction":
            "Failure"
            if prediction == 1
            else "Normal",

            "failure_probability":
            float(
                round(
                    probability * 100,
                    2
                )
            )

        }

    # =====================================
    # RUL ESTIMATION
    # =====================================

    def estimate_rul(
        self,
        health_score
    ):

        if health_score >= 95:
            return 180

        elif health_score >= 85:
            return 120

        elif health_score >= 75:
            return 90

        elif health_score >= 65:
            return 60

        elif health_score >= 50:
            return 30

        elif health_score >= 35:
            return 14

        elif health_score >= 20:
            return 7

        return 3

    # =====================================
    # INTERVENTION WINDOW
    # =====================================

    def intervention_window(
        self,
        failure_probability
    ):

        if failure_probability >= 90:
            return "Immediate Action Required"

        elif failure_probability >= 75:
            return "Within 24 Hours"

        elif failure_probability >= 60:
            return "Within 72 Hours"

        elif failure_probability >= 40:
            return "Within 7 Days"

        return "Routine Monitoring"

    # =====================================
    # COMPLETE PREDICTION
    # =====================================

    def predict(

        self,

        temperature,
        vibration,
        pressure,
        current,
        rpm,
        humidity,
        health_score

    ):

        ml_result = (

            self
            .predict_failure_probability(

                temperature,
                vibration,
                pressure,
                current,
                rpm,
                humidity,
                health_score

            )

        )

        rul = (

            self
            .estimate_rul(
                health_score
            )

        )

        action_window = (

            self
            .intervention_window(

                ml_result[
                    "failure_probability"
                ]

            )

        )

        return {

            "prediction":
            ml_result["prediction"],

            "failure_probability":
            ml_result[
                "failure_probability"
            ],

            "health_score":
            health_score,

            "remaining_useful_life_days":
            rul,

            "recommended_action_window":
            action_window

        }


# =====================================
# TEST
# =====================================

if __name__ == "__main__":

    agent = PredictionAgent()

    result = agent.predict(

        temperature=122,
        vibration=9.4,
        pressure=0,
        current=180,
        rpm=1600,
        humidity=55,
        health_score=45

    )

    print("\n" + "=" * 60)
    print("ML PREDICTION AGENT")
    print("=" * 60)

    for k, v in result.items():

        print(f"{k}: {v}")