
from pathlib import Path
import json

import joblib
import numpy as np
import pandas as pd

from sklearn.metrics import (
    accuracy_score,
    precision_score,
    recall_score,
    f1_score,
    confusion_matrix,
    classification_report,
)

BASE = Path(__file__).resolve().parent
DATA_DIR = BASE.parent / "datasets" / "cicids2017" / "MachineLearningCVE"

# Friday PortScan file was not used in V2 training.
DATA_PATH = DATA_DIR / "Friday-WorkingHours-Afternoon-PortScan.pcap_ISCX.csv"
MODEL_PATH = BASE / "models" / "xgboost_ids_v2.joblib"
META_PATH = BASE / "models" / "xgboost_ids_v2_metadata.json"

metadata = json.loads(META_PATH.read_text())
pipeline = joblib.load(MODEL_PATH)
features = metadata["features"]

print(f"Loading {DATA_PATH.name}...")
df = pd.read_csv(DATA_PATH)
df.columns = df.columns.str.strip()
df["Label"] = df["Label"].astype(str).str.strip()

missing = sorted(set(features + ["Label"]) - set(df.columns))
if missing:
    raise ValueError(f"Missing columns: {missing}")

X = df[features].apply(pd.to_numeric, errors="coerce")
y = (df["Label"] != "BENIGN").astype("int8")

X = X.replace([np.inf, -np.inf], np.nan)
X = X.mask(X < 0, np.nan)

time_features = metadata[
    "time_features_converted_from_microseconds_to_seconds"
]
X.loc[:, time_features] = X[time_features] / 1_000_000

pred = pipeline.predict(X)

tn, fp, fn, tp = confusion_matrix(y, pred, labels=[0, 1]).ravel()

print(f"\nRows: {len(df):,}")
print("\nOriginal label distribution:")
print(df["Label"].value_counts().to_string())

print("\n========== FRIDAY HELD-OUT RESULTS ==========")
print(f"Accuracy:            {accuracy_score(y, pred):.4f}")
print(f"Attack precision:    {precision_score(y, pred, zero_division=0):.4f}")
print(f"Attack recall:       {recall_score(y, pred, zero_division=0):.4f}")
print(f"Attack F1:           {f1_score(y, pred, zero_division=0):.4f}")
print(f"False-positive rate: {fp / (fp + tn) if (fp + tn) else 0:.4f}")

print("\nConfusion matrix:")
print("                 Predicted benign   Predicted attack")
print(f"Actual benign       {tn:>10,}        {fp:>10,}")
print(f"Actual attack       {fn:>10,}        {tp:>10,}")

print("\nClassification report:")
print(classification_report(
    y, pred,
    labels=[0, 1],
    target_names=["BENIGN", "ATTACK"],
    zero_division=0,
))
