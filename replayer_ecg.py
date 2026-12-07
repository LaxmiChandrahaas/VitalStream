import os, time, sys, json
import numpy as np
import redis

REDIS_URL = os.getenv("REDIS_URL", "redis://localhost:6379")
r = redis.Redis.from_url(REDIS_URL, decode_responses=True)

def main(speed=0.5):
    print("Loading ECG data...")
    d = np.load("data/ecg_beats.npz")
    X, y = d["X"], d["y"]
    
    print(f"Streaming ECG beats every {speed} seconds...")
    i = 0
    while True:
        payload = {
            "beat": json.dumps(X[i].tolist()),
            "true_class": int(y[i]),
            "ts": time.time(),
        }
        r.xadd("ecg", payload, maxlen=500)
        i = (i + 1) % len(X)
        time.sleep(speed)

if __name__ == "__main__":
    main()