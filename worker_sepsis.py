import json, time
import redis
import xgboost as xgb
import numpy as np
import shap

def main():
    r = redis.Redis(host="localhost", port=6380, decode_responses=True)
    model = xgb.XGBClassifier()
    model.load_model("models/sepsis_model.json")
    
    # Initialize SHAP explainer
    explainer = shap.TreeExplainer(model)
    
    cols = ["HR", "O2Sat", "Temp", "SBP", "MAP", "DBP", "Resp", "Lactate", "WBC", "Creatinine", "Glucose"]
    feat_names = cols + ["HR_mean3", "HR_slope3", "MAP_mean3", "MAP_slope3", "Lactate_mean3", "Lactate_slope3"]
    
    print("Sepsis Worker listening to 'vitals' stream...")
    last_id = "$"
    history = []
    
    while True:
        res = r.xread({"vitals": last_id}, count=1, block=0)
        if not res: continue
        
        stream, msgs = res[0]
        msg_id, payload = msgs[0]
        last_id = msg_id
        
        row = {k: float(payload.get(k, 0.0)) for k in cols}
        history.append(row)
        if len(history) > 4: history.pop(0)
        
        feats = [row[k] for k in cols]
        
        for k in ["HR", "MAP", "Lactate"]:
            if len(history) >= 3:
                mean3 = sum(h[k] for h in history[-3:]) / 3.0
                slope3 = history[-1][k] - history[-3][k]
            else:
                mean3 = row[k]
                slope3 = 0.0
            feats.extend([mean3, slope3])
            
        risk = float(model.predict_proba(np.array([feats]))[0, 1])
        
        # Calculate SHAP values for this specific prediction
                # Calculate SHAP values for this specific prediction
        shap_vals_raw = explainer.shap_values(np.array([feats]))
        
        # Handle both older and newer SHAP versions
        if isinstance(shap_vals_raw, list):
            shap_vals = shap_vals_raw[1][0] # Older version
        else:
            shap_vals = shap_vals_raw[0]    # Newer version
        
        # Get top 3 features driving the risk UP
        top_indices = np.argsort(shap_vals)[-3:][::-1]
        top_features = [{"feature": feat_names[i], "impact": round(float(shap_vals[i]), 3)} for i in top_indices if shap_vals[i] > 0]
        
        out = {
            "patient_id": payload["patient_id"], 
            "risk": risk, 
            "shap": json.dumps(top_features), 
            "ts": payload["ts"]
        }
        r.xadd("sepsis_risk", out, maxlen=100)

if __name__ == "__main__":
    main()  