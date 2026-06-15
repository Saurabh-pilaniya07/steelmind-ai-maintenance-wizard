import pandas as pd
import numpy as np
import joblib

from sklearn.metrics import (
    classification_report,
    confusion_matrix,
    accuracy_score,
    precision_score,
    recall_score,
    f1_score
)

# =====================================
# LOAD MODEL
# =====================================

print("=" * 60)
print("LOADING MODEL")
print("=" * 60)

model = joblib.load(
    "models/failure_detector.pkl"
)

print("Model Loaded Successfully")

# =====================================
# LOAD DATA
# =====================================

df = pd.read_csv(
    "data/synthetic/sensor_data/sensor_readings_2024_01.csv"
)

print(
    f"\nDataset Shape: {df.shape}"
)

# =====================================
# TARGET
# =====================================

df["failure_binary"] = np.where(
    df["failure_type"].isna(),
    0,
    1
)

# =====================================
# FEATURES
# =====================================

features = [

    "temperature",
    "vibration",
    "pressure",
    "current",
    "rpm",
    "humidity",
    "health_score"

]

X = (
    df[features]
    .fillna(0)
)

y = df["failure_binary"]

# =====================================
# PREDICTIONS
# =====================================

preds = model.predict(X)

# =====================================
# METRICS
# =====================================

accuracy = accuracy_score(
    y,
    preds
)

precision = precision_score(
    y,
    preds
)

recall = recall_score(
    y,
    preds
)

f1 = f1_score(
    y,
    preds
)

print("\n" + "=" * 60)
print("MODEL PERFORMANCE")
print("=" * 60)

print(
    f"Accuracy : {accuracy:.4f}"
)

print(
    f"Precision: {precision:.4f}"
)

print(
    f"Recall   : {recall:.4f}"
)

print(
    f"F1 Score : {f1:.4f}"
)

print("\nClassification Report")

print(
    classification_report(
        y,
        preds
    )
)

print("\nConfusion Matrix")

print(
    confusion_matrix(
        y,
        preds
    )
)

# =====================================
# FEATURE IMPORTANCE
# =====================================

print("\n" + "=" * 60)
print("FEATURE IMPORTANCE")
print("=" * 60)

importance = pd.DataFrame({

    "feature":
    features,

    "importance":
    model.feature_importances_

})

importance = (
    importance
    .sort_values(
        "importance",
        ascending=False
    )
)

print(importance)

# =====================================
# SAVE REPORT
# =====================================

report = pd.DataFrame({

    "metric": [
        "accuracy",
        "precision",
        "recall",
        "f1_score"
    ],

    "value": [
        accuracy,
        precision,
        recall,
        f1
    ]

})

report.to_csv(
    "artifacts/model_evaluation.csv",
    index=False
)

importance.to_csv(
    "artifacts/feature_importance.csv",
    index=False
)

print("\nArtifacts Saved")

print(
    "artifacts/model_evaluation.csv"
)

print(
    "artifacts/feature_importance.csv"
)