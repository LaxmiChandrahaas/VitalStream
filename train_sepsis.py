# train_sepsis.py
import pandas as pd
import xgboost as xgb
from sklearn.model_selection import train_test_split
from sklearn.metrics import roc_auc_score, classification_report
import os

INPUT_FILE = "data/train_table.parquet"
MODEL_FILE = "models/sepsis_model.json"

if not os.path.exists(INPUT_FILE):
    print(f"ERROR: {INPUT_FILE} not found. Run prepare_vitals.py first.")
    exit()

print("Loading vitals data...")
df = pd.read_parquet(INPUT_FILE)

# Separate features and target
y = df["SepsisLabel"]
X = df.drop(columns=["SepsisLabel"])

print(f"Training on {len(X)} rows with {X.shape[1]} features...")

# Split into train and test sets
X_tr, X_te, y_tr, y_te = train_test_split(X, y, test_size=0.2, stratify=y, random_state=42)

# Calculate scale_pos_weight to handle the fact that Sepsis is rare
# (There are way more healthy rows than septic rows, so we tell the model to pay extra attention to the rare ones)
scale = (len(y_tr) - y_tr.sum()) / max(y_tr.sum(), 1)

print("Training XGBoost model...")
model = xgb.XGBClassifier(
    n_estimators=300, 
    max_depth=5, 
    learning_rate=0.05,
    scale_pos_weight=scale, 
    eval_metric="auc", 
    n_jobs=-1,
)

model.fit(X_tr, y_tr)

# Evaluate
proba = model.predict_proba(X_te)[:, 1]
auc = roc_auc_score(y_te, proba)
print(f"\n✅ Training Complete! Test AUC: {auc:.4f}")

# Save the model
os.makedirs("models", exist_ok=True)
model.save_model(MODEL_FILE)
print(f"✅ Model saved to {MODEL_FILE}")