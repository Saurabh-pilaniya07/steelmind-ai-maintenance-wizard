import pandas as pd
import joblib

# =====================================
# LOAD MODEL
# =====================================

model = joblib.load(
    "models/failure_detector.pkl"
)

# =====================================
# PREDICTION FUNCTION
# =====================================

def predict_failure(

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
        "pressure": pressure,
        "current": current,
        "rpm": rpm,
        "humidity": humidity,
        "health_score": health_score

    }])

    prediction = model.predict(
        data
    )[0]

    probability = (

        model.predict_proba(
            data
        )[0][1]

    )

    result = {

        "prediction":
        "Failure"
        if prediction == 1
        else "Normal",

        "failure_probability":
        round(
            probability * 100,
            2
        )

    }

    return result


# =====================================
# TEST
# =====================================

if __name__ == "__main__":

    result = predict_failure(

        temperature=122,

        vibration=9.4,

        pressure=0,

        current=180,

        rpm=1600,

        humidity=55,

        health_score=45

    )

    print("\n" + "=" * 60)

    print(
        "ML FAILURE PREDICTION"
    )

    print("=" * 60)

    for k, v in result.items():

        print(
            f"{k}: {v}"
        )