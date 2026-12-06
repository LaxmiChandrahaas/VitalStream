import time, sys, json
import numpy as np
import redis

def main(speed=0.5):
    r = redis.Redis(host="localhost", port=6380, decode_responses=True)
    print("Loading ECG data...")
    d = np.load("data/ecg_beats.npz")
    X, y = d["X"], d["y"]
    
    print(f"Streaming ECG beats every {speed} seconds...")
    i = 0
    while True:
        payload = {
            "beat": json.dumps(X[i].tolist()), # <--- CHANGED: Convert list to JSON string
            "true_class": int(y[i]),
            "ts": time.time(),
        }
        r.xadd("ecg", payload, maxlen=500)
        i = (i + 1) % len(X)
        time.sleep(speed)

if __name__ == "__main__":
    main()