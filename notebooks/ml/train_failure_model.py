import pandas as pd
import numpy as np
from pathlib import Path
import joblib

from sklearn.model_selection import train_test_split
from sklearn.metrics import (
    classification_report,
    confusion_matrix
)

from xgboost import XGBClassifier

# =====================================
# LOAD DATA
# =====================================

DATA_PATH = (
    "data/synthetic/sensor_data/"
    "sensor_readings_2024_01.csv"
)

df = pd.read_csv(DATA_PATH)

print("=" * 60)
print("DATASET LOADED")
print("=" * 60)

print(df.shape)

# =====================================
# TARGET
# =====================================

df["failure_binary"] = np.where(
    df["failure_type"].isna(),
    0,
    1
)

print("\nTarget Distribution:")

print(
    df["failure_binary"]
    .value_counts()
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

X = df[features]

X = X.fillna(0)

y = df["failure_binary"]

# =====================================
# TRAIN TEST SPLIT
# =====================================

X_train, X_test, y_train, y_test = (

    train_test_split(

        X,
        y,

        test_size=0.2,

        random_state=42,

        stratify=y

    )

)

# =====================================
# MODEL
# =====================================

model = XGBClassifier(

    n_estimators=200,

    max_depth=6,

    learning_rate=0.05,

    subsample=0.8,

    colsample_bytree=0.8,

    random_state=42

)

print("\nTraining Model...")

model.fit(

    X_train,

    y_train

)

# =====================================
# EVALUATION
# =====================================

preds = model.predict(
    X_test
)

print("\nClassification Report")

print(

    classification_report(

        y_test,

        preds

    )

)

print("\nConfusion Matrix")

print(

    confusion_matrix(

        y_test,

        preds

    )

)

# =====================================
# SAVE MODEL
# =====================================

Path(
    "models"
).mkdir(
    exist_ok=True
)

joblib.dump(

    model,

    "models/failure_detector.pkl"

)

print("\nModel Saved")

print(
    "models/failure_detector.pkl"
)

print("\nFeature Importance")

importance = pd.DataFrame({

    "feature": X.columns,

    "importance": model.feature_importances_

})

importance = importance.sort_values(
    "importance",
    ascending=False
)

print(importance)