import os, json, time
import redis
import torch
import numpy as np
import torch.nn as nn

REDIS_URL = os.getenv("REDIS_URL", "redis://localhost:6379")
r = redis.Redis.from_url(REDIS_URL, decode_responses=True)

class Net(nn.Module):
    def __init__(self):
        super().__init__()
        self.f = nn.Sequential(
            nn.Conv1d(1, 32, 7, padding=3),  nn.ReLU(), nn.MaxPool1d(2),
            nn.Conv1d(32, 64, 5, padding=2), nn.ReLU(), nn.MaxPool1d(2),
            nn.Conv1d(64, 64, 3, padding=1), nn.ReLU(), nn.AdaptiveAvgPool1d(4),
        )
        self.c = nn.Linear(64 * 4, 4)
    def forward(self, x): return self.c(self.f(x).flatten(1))

def main():
    print("Loading ECG model...")
    model = torch.jit.load("models/ecg_model.pt")
    model.eval()
    
    print("ECG Worker listening to 'ecg' stream...")
    last_id = "$"
    
    while True:
        res = r.xread({"ecg": last_id}, count=1, block=0)
        if not res: continue
        
        stream, msgs = res[0]
        msg_id, payload = msgs[0]
        last_id = msg_id
        
        beat_list = json.loads(payload["beat"])
        beat = torch.tensor([beat_list], dtype=torch.float32).unsqueeze(1)
        
        with torch.no_grad():
            logits = model(beat)
            probs = torch.softmax(logits, dim=1)[0].tolist()
            pred_class = int(np.argmax(probs))
            
        out = {"pred": pred_class, "probs": json.dumps(probs), "beat": payload["beat"], "ts": payload["ts"]}
        r.xadd("ecg_risk", out, maxlen=100)

if __name__ == "__main__":
    main()