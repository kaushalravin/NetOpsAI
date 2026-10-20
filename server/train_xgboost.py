
from pathlib import Path
import json

import joblib
import numpy as np
import pandas as pd
import xgboost as xgb

from sklearn.impute import SimpleImputer
from sklearn.metrics import (
    accuracy_score,
    precision_score,
    recall_score,
    f1_score,
    confusion_matrix,
    classification_report,
)
from sklearn.model_selection import train_test_split
from sklearn.pipeline import Pipeline


# --------------------------------------------------
# 1. Paths and configuration
# --------------------------------------------------

DATA_PATH = (
    Path(__file__).resolve().parent.parent
    / "datasets"
    / "cicids2017"
    / "MachineLearningCVE"
    / "Wednesday-workingHours.pcap_ISCX.csv"
)

MODEL_DIR = Path(__file__).resolve().parent / "models"
MODEL_DIR.mkdir(parents=True, exist_ok=True)

MODEL_PATH = MODEL_DIR / "xgboost_ids.joblib"
METADATA_PATH = MODEL_DIR / "xgboost_ids_metadata.json"

RANDOM_STATE = 42


# --------------------------------------------------
# 2. Define the exact input feature schema
# --------------------------------------------------

FEATURES = [
    "Destination Port",
    "Flow Duration",
    "Total Fwd Packets",
    "Total Backward Packets",
    "Total Length of Fwd Packets",
    "Total Length of Bwd Packets",
    "Fwd Packet Length Mean",
    "Bwd Packet Length Mean",
    "Flow Bytes/s",
    "Flow Packets/s",
    "Flow IAT Mean",
    "Fwd IAT Mean",
    "Bwd IAT Mean",
    "Fwd PSH Flags",
    "Bwd PSH Flags",
    "Fwd URG Flags",
    "SYN Flag Count",
    "ACK Flag Count",
    "RST Flag Count",
    "FIN Flag Count",
    "Average Packet Size",
    "Active Mean",
    "Idle Mean",
]

# CICFlowMeter timing fields are in microseconds.
TIME_FEATURES = [
    "Flow Duration",
    "Flow IAT Mean",
    "Fwd IAT Mean",
    "Bwd IAT Mean",
    "Active Mean",
    "Idle Mean",
]


# --------------------------------------------------
# 3. Load and clean the dataset
# --------------------------------------------------

print("Loading CICIDS2017 Wednesday dataset...")

df = pd.read_csv(DATA_PATH)
df.columns = df.columns.str.strip()

required_columns = FEATURES + ["Label"]
missing_columns = sorted(set(required_columns) - set(df.columns))

if missing_columns:
    raise ValueError(f"Missing dataset columns: {missing_columns}")

# Convert labels and feature columns to consistent types.
df["Label"] = df["Label"].astype(str).str.strip()
df = df[df["Label"].ne("")].copy()

X = df[FEATURES].apply(pd.to_numeric, errors="coerce")
y = (df["Label"] != "BENIGN").astype("int8")

# Replace infinity with missing values.
X = X.replace([np.inf, -np.inf], np.nan)

# The selected features represent nonnegative counts,
# sizes, rates, durations, or ports. Negative values
# are treated as invalid measurements.
X = X.mask(X < 0, np.nan)

# Convert timing features from microseconds to seconds.
X.loc[:, TIME_FEATURES] = X[TIME_FEATURES] / 1_000_000

# Drop rows without a valid target.
valid_target = y.notna()
X = X.loc[valid_target].copy()
y = y.loc[valid_target].copy()

print(f"Rows: {len(X):,}")
print(f"Features: {len(FEATURES)}")
print(f"Benign flows: {(y == 0).sum():,}")
print(f"Attack flows: {(y == 1).sum():,}")
print(f"Missing feature values: {int(X.isna().sum().sum()):,}")


# --------------------------------------------------
# 4. Split before fitting preprocessing
# --------------------------------------------------

X_train, X_test, y_train, y_test = train_test_split(
    X,
    y,
    test_size=0.20,
    random_state=RANDOM_STATE,
    stratify=y,
)

print(f"\nTraining rows: {len(X_train):,}")
print(f"Testing rows: {len(X_test):,}")


# --------------------------------------------------
# 5. Build and train the pipeline
# --------------------------------------------------

pipeline = Pipeline(
    steps=[
        (
            "imputer",
            SimpleImputer(strategy="median", keep_empty_features=True),
        ),
        (
            "classifier",
            xgb.XGBClassifier(
                objective="binary:logistic",
                eval_metric="logloss",
                n_estimators=200,
                max_depth=6,
                learning_rate=0.1,
                subsample=0.8,
                colsample_bytree=0.8,
                tree_method="hist",
                n_jobs=-1,
                random_state=RANDOM_STATE,
            ),
        ),
    ]
)

print("\nTraining XGBoost...")
pipeline.fit(X_train, y_train)

print("Training complete.")


# --------------------------------------------------
# 6. Evaluate on held-out test data
# --------------------------------------------------

predictions = pipeline.predict(X_test)

tn, fp, fn, tp = confusion_matrix(
    y_test, predictions, labels=[0, 1]
).ravel()

metrics = {
    "accuracy": accuracy_score(y_test, predictions),
    "precision_attack": precision_score(
        y_test, predictions, zero_division=0
    ),
    "recall_attack": recall_score(
        y_test, predictions, zero_division=0
    ),
    "f1_attack": f1_score(
        y_test, predictions, zero_division=0
    ),
    "false_positive_rate": (
        fp / (fp + tn) if (fp + tn) else 0.0
    ),
}

print("\n========== TEST RESULTS ==========")
for name, value in metrics.items():
    print(f"{name}: {value:.4f}")

print("\nConfusion matrix:")
print("                 Predicted benign   Predicted attack")
print(f"Actual benign       {tn:>10,}        {fp:>10,}")
print(f"Actual attack       {fn:>10,}        {tp:>10,}")

print("\nClassification report:")
print(
    classification_report(
        y_test,
        predictions,
        labels=[0, 1],
        target_names=["BENIGN", "ATTACK"],
        zero_division=0,
    )
)


# --------------------------------------------------
# 7. Save the pipeline and its feature metadata
# --------------------------------------------------

joblib.dump(pipeline, MODEL_PATH)

metadata = {
    "model_type": "XGBClassifier",
    "dataset": "CICIDS2017 Wednesday-workingHours",
    "target_mapping": {
        "BENIGN": 0,
        "all_other_labels": 1,
    },
    "features": FEATURES,
    "time_features_converted_from_microseconds_to_seconds": (
        TIME_FEATURES
    ),
    "invalid_negative_values": "Replaced with missing values",
    "infinite_values": "Replaced with missing values",
    "imputation": "Median fitted on training data",
    "random_state": RANDOM_STATE,
    "train_rows": int(len(X_train)),
    "test_rows": int(len(X_test)),
    "metrics": {
        key: float(value) for key, value in metrics.items()
    },
    "warning": (
        "Benchmark prototype only. Validate feature semantics "
        "and performance on NetOpsAI live flows before deployment."
    ),
}

METADATA_PATH.write_text(json.dumps(metadata, indent=2))

print(f"\nModel saved to: {MODEL_PATH}")
print(f"Metadata saved to: {METADATA_PATH}")
