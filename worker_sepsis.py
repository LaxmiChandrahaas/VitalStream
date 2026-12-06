import json, time
import redis
import xgboost as xgb
import numpy as np

def main():
    r = redis.Redis(host="localhost", port=6380, decode_responses=True) # <-- CHANGED HERE
    model = xgb.XGBClassifier()
    model.load_model("models/sepsis_model.json")
    
    cols = ["HR", "O2Sat", "Temp", "SBP", "MAP", "DBP", "Resp", "Lactate", "WBC", "Creatinine", "Glucose"]
    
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
        out = {"patient_id": payload["patient_id"], "risk": risk, "ts": payload["ts"]}
        r.xadd("sepsis_risk", out, maxlen=100)

if __name__ == "__main__":
    main()