import time, sys, json
import pandas as pd
import redis
import glob
import os

def main(patient_id="P1", speed=1.0):
    print("Connecting to Redis...")
    r = redis.Redis(host="localhost", port=6380, decode_responses=True) # <-- CHANGED HERE
    try:
        r.ping()
    except:
        print("ERROR: Redis is not running.")
        exit()

    print("Finding a Sepsis patient...")
    files = sorted(glob.glob("data/training_setA/*.psv"))[:2000]
    path = None
    for f in files:
        df = pd.read_csv(f, sep="|")
        if df["SepsisLabel"].max() == 1 and len(df) > 24:
            path = f
            break
            
    if not path:
        path = files[0]
        df = pd.read_csv(path, sep="|")
    
    print(f"Replaying patient {path} at speed {speed}x...")
    while True:
        for _, row in df.iterrows():
            payload = {}
            for col in ["HR", "O2Sat", "Temp", "SBP", "MAP", "DBP", "Resp", "Lactate", "WBC", "Creatinine", "Glucose"]:
                val = row.get(col, 0.0)
                payload[col] = float(val) if pd.notna(val) else 0.0
                
            payload["patient_id"] = patient_id
            payload["ts"] = time.time()
            r.xadd("vitals", payload, maxlen=2000)
            time.sleep(speed)
            
if __name__ == "__main__":
    main()