# prepare_vitals.py
import os, glob
import pandas as pd

DATA_DIR = "data/training_setA"
OUT = "data/train_table.parquet"
MAX_PATIENTS = 4000  # Keep it to 4000 patients to make training fast
FEATURES = [
    "HR", "O2Sat", "Temp", "SBP", "MAP", "DBP", "Resp",
    "Lactate", "WBC", "Creatinine", "Glucose",
]

def load_patient(path):
    df = pd.read_csv(path, sep="|")
    # Ensure all features exist, fill missing with 0
    for f in FEATURES:
        if f not in df.columns:
            df[f] = 0.0
            
    # Fill missing values using forward fill, then fill any remaining NaNs with 0
    df = df[FEATURES + ["SepsisLabel"]].ffill().fillna(0)
    
    # Add rolling features (helps the model see trends, like rising lactate)
    for f in ["HR", "MAP", "Lactate"]:
        df[f"{f}_mean3"] = df[f].rolling(3, min_periods=1).mean()
        df[f"{f}_slope3"] = df[f].diff(3).fillna(0)
    return df

rows = []
# Get the first 4000 files
files = sorted(glob.glob(os.path.join(DATA_DIR, "*.psv")))[:MAX_PATIENTS]
print(f"Processing {len(files)} patient files...")

for i, f in enumerate(files):
    rows.append(load_patient(f))
    if i % 500 == 0 and i > 0:
        print(f"Processed {i}/{len(files)} files...")

# Combine all patients into one massive table
df = pd.concat(rows, ignore_index=True)
df.to_parquet(OUT)
print(f"\n✅ Saved {len(df)} total rows to {OUT}")
print(f"Sepsis positive rows: {df['SepsisLabel'].sum()} / {len(df)}")