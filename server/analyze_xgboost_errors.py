
from pathlib import Path
import json

import numpy as np
import pandas as pd
import joblib

BASE = Path(__file__).resolve().parent
DATA = (
    BASE.parent / "datasets" / "cicids2017" / "MachineLearningCVE"
    / "Thursday-WorkingHours-Morning-WebAttacks.pcap_ISCX.csv"
)
MODEL = BASE / "models" / "xgboost_ids.joblib"
META = BASE / "models" / "xgboost_ids_metadata.json"

metadata = json.loads(META.read_text())
pipeline = joblib.load(MODEL)

df = pd.read_csv(DATA)
df.columns = df.columns.str.strip()
df["Label"] = df["Label"].astype(str).str.strip()

features = metadata["features"]
X = df[features].apply(pd.to_numeric, errors="coerce")
X = X.replace([np.inf, -np.inf], np.nan)
X = X.mask(X < 0, np.nan)

time_features = metadata[
    "time_features_converted_from_microseconds_to_seconds"
]
X.loc[:, time_features] = X[time_features] / 1_000_000

pred = pipeline.predict(X)
df["predicted_attack"] = pred == 1
df["actual_attack"] = df["Label"] != "BENIGN"

print("\nAttack detection by original label:")
attacks = df[df["actual_attack"]].groupby("Label")["predicted_attack"].agg(
    total="size",
    detected="sum",
)
attacks["missed"] = attacks["total"] - attacks["detected"]
attacks["recall"] = attacks["detected"] / attacks["total"]
print(attacks.sort_values("total", ascending=False).to_string())

print("\nPrediction distribution:")
print(df["predicted_attack"].value_counts().rename(
    index={False: "Predicted BENIGN", True: "Predicted ATTACK"}
).to_string())

print("\nTop features from the trained model:")
importance = pd.DataFrame({
    "feature": features,
    "importance": pipeline.named_steps["classifier"].feature_importances_,
})
print(
    importance.sort_values("importance", ascending=False)
    .head(10).to_string(index=False)
)
