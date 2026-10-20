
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


BASE = Path(__file__).resolve().parent
DATA_DIR = (
    BASE.parent / "datasets" / "cicids2017" / "MachineLearningCVE"
)
MODEL_DIR = BASE / "models"
MODEL_DIR.mkdir(parents=True, exist_ok=True)

MODEL_PATH = MODEL_DIR / "xgboost_ids_v2.joblib"
METADATA_PATH = MODEL_DIR / "xgboost_ids_v2_metadata.json"
IMPORTANCE_PATH = MODEL_DIR / "feature_importance_v2.csv"

FILES = [
    DATA_DIR / "Wednesday-workingHours.pcap_ISCX.csv",
    DATA_DIR / "Thursday-WorkingHours-Morning-WebAttacks.pcap_ISCX.csv",
]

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

TIME_FEATURES = [
    "Flow Duration",
    "Flow IAT Mean",
    "Fwd IAT Mean",
    "Bwd IAT Mean",
    "Active Mean",
    "Idle Mean",
]


# 1. Load the two labelled datasets.
frames = []

for path in FILES:
    print(f"Loading: {path.name}")
    df = pd.read_csv(path)
    df.columns = df.columns.str.strip()

    required = set(FEATURES + ["Label"])
    missing = sorted(required - set(df.columns))
    if missing:
        raise ValueError(f"{path.name} is missing columns: {missing}")

    df["Label"] = df["Label"].astype(str).str.strip()
    df = df[df["Label"].ne("")].copy()
    df["source_file"] = path.name
    frames.append(df)

data = pd.concat(frames, ignore_index=True)

X = data[FEATURES].apply(pd.to_numeric, errors="coerce")
y = (data["Label"] != "BENIGN").astype("int8")

# 2. Apply the same cleaning and unit conversion as V1.
X = X.replace([np.inf, -np.inf], np.nan)
X = X.mask(X < 0, np.nan)
X.loc[:, TIME_FEATURES] = X[TIME_FEATURES] / 1_000_000

print(f"\nCombined rows: {len(data):,}")
print(f"Features: {len(FEATURES)}")
print(f"Benign: {(y == 0).sum():,}")
print(f"Attack: {(y == 1).sum():,}")
print(f"Missing feature values: {int(X.isna().sum().sum()):,}")

print("\nLabels by source file:")
print(pd.crosstab(data["source_file"], y).rename(
    columns={0: "BENIGN", 1: "ATTACK"}
).to_string())


# 3. Stratified random split.
# NOTE: This is a baseline split, not an independent-day test.
X_train, X_test, y_train, y_test = train_test_split(
    X,
    y,
    test_size=0.20,
    random_state=42,
    stratify=y,
)

print(f"\nTraining rows: {len(X_train):,}")
print(f"Testing rows: {len(X_test):,}")


# 4. Train the V2 model.
pipeline = Pipeline([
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
            random_state=42,
        ),
    ),
])

print("\nTraining V2...")
pipeline.fit(X_train, y_train)
pred = pipeline.predict(X_test)


# 5. Evaluate.
tn, fp, fn, tp = confusion_matrix(
    y_test, pred, labels=[0, 1]
).ravel()

metrics = {
    "accuracy": float(accuracy_score(y_test, pred)),
    "attack_precision": float(
        precision_score(y_test, pred, zero_division=0)
    ),
    "attack_recall": float(
        recall_score(y_test, pred, zero_division=0)
    ),
    "attack_f1": float(f1_score(y_test, pred, zero_division=0)),
    "false_positive_rate": float(
        fp / (fp + tn) if (fp + tn) else 0
    ),
}

print("\n========== V2 RANDOM TEST RESULTS ==========")
for name, value in metrics.items():
    print(f"{name}: {value:.4f}")

print("\nConfusion matrix:")
print("                 Predicted benign   Predicted attack")
print(f"Actual benign       {tn:>10,}        {fp:>10,}")
print(f"Actual attack       {fn:>10,}        {tp:>10,}")

print("\nClassification report:")
print(classification_report(
    y_test,
    pred,
    labels=[0, 1],
    target_names=["BENIGN", "ATTACK"],
    zero_division=0,
))


# 6. Save a separate V2 model, metadata, and feature report.
joblib.dump(pipeline, MODEL_PATH)

model = pipeline.named_steps["classifier"]
importance = pd.DataFrame({
    "feature": FEATURES,
    "importance": model.feature_importances_,
}).sort_values("importance", ascending=False)

importance.to_csv(IMPORTANCE_PATH, index=False)

metadata = {
    "model_version": "v2",
    "dataset_files": [p.name for p in FILES],
    "features": FEATURES,
    "time_features_converted_from_microseconds_to_seconds": TIME_FEATURES,
    "target_mapping": {"BENIGN": 0, "all_other_labels": 1},
    "invalid_values": (
        "Negative values and infinities replaced with missing values"
    ),
    "imputation": "Median fitted on training split",
    "split": "Stratified random 80/20 across both files",
    "random_state": 42,
    "train_rows": int(len(X_train)),
    "test_rows": int(len(X_test)),
    "metrics": metrics,
    "confusion_matrix": {
        "true_benign": int(tn),
        "false_positive": int(fp),
        "false_negative": int(fn),
        "true_attack": int(tp),
    },
    "limitation": (
        "Random split can mix source-day traffic between train and test. "
        "Not evidence of independent-day or live-network generalization."
    ),
}

METADATA_PATH.write_text(json.dumps(metadata, indent=2))

print(f"\nModel saved: {MODEL_PATH}")
print(f"Metadata saved: {METADATA_PATH}")
print(f"Feature report saved: {IMPORTANCE_PATH}")
