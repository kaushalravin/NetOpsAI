
from pathlib import Path

import numpy as np
import pandas as pd
import joblib

from sklearn.metrics import (
    accuracy_score,
    precision_score,
    recall_score,
    f1_score,
    confusion_matrix,
    classification_report,
)

BASE_DIR = Path(__file__).resolve().parent
DATA_PATH = (
    BASE_DIR.parent
    / "datasets"
    / "cicids2017"
    / "MachineLearningCVE"
    / "Thursday-WorkingHours-Morning-WebAttacks.pcap_ISCX.csv"
)
MODEL_PATH = BASE_DIR / "models" / "xgboost_ids.joblib"
METADATA_PATH = BASE_DIR / "models" / "xgboost_ids_metadata.json"

metadata = __import__("json").loads(METADATA_PATH.read_text())
features = metadata["features"]

print("Loading model...")
pipeline = joblib.load(MODEL_PATH)

print("Loading Thursday Web Attacks dataset...")
df = pd.read_csv(DATA_PATH)
df.columns = df.columns.str.strip()
df["Label"] = df["Label"].astype(str).str.strip()

missing = sorted(set(features + ["Label"]) - set(df.columns))
if missing:
    raise ValueError(f"Missing columns: {missing}")

X = df[features].apply(pd.to_numeric, errors="coerce")
y = (df["Label"] != "BENIGN").astype("int8")

# Match the training preprocessing.
X = X.replace([np.inf, -np.inf], np.nan)
X = X.mask(X < 0, np.nan)

time_features = metadata["time_features_converted_from_microseconds_to_seconds"]
X.loc[:, time_features] = X[time_features] / 1_000_000

# Keep labels and rows aligned.
valid = y.notna()
X = X.loc[valid]
y = y.loc[valid]

print(f"Rows: {len(X):,}")
print("Labels:")
print(y.value_counts().rename(index={0: "BENIGN", 1: "ATTACK"}))

print("\nPredicting...")
pred = pipeline.predict(X)

tn, fp, fn, tp = confusion_matrix(y, pred, labels=[0, 1]).ravel()

print("\n========== THURSDAY OUT-OF-DAY RESULTS ==========")
print(f"Accuracy:           {accuracy_score(y, pred):.4f}")
print(f"Attack precision:   {precision_score(y, pred, zero_division=0):.4f}")
print(f"Attack recall:      {recall_score(y, pred, zero_division=0):.4f}")
print(f"Attack F1:          {f1_score(y, pred, zero_division=0):.4f}")
print(f"False-positive rate:{fp / (fp + tn) if (fp + tn) else 0:.4f}")

print("\nConfusion matrix:")
print("                 Predicted benign   Predicted attack")
print(f"Actual benign       {tn:>10,}        {fp:>10,}")
print(f"Actual attack       {fn:>10,}        {tp:>10,}")

print("\nClassification report:")
print(classification_report(
    y,
    pred,
    labels=[0, 1],
    target_names=["BENIGN", "ATTACK"],
    zero_division=0,
))
