from fastapi import FastAPI, WebSocket
from fastapi.middleware.cors import CORSMiddleware
import redis.asyncio as redis
import json

app = FastAPI()
app.add_middleware(
    CORSMiddleware, allow_origins=["*"], allow_methods=["*"], allow_headers=["*"]
)

r = redis.Redis(host="localhost", port=6380, decode_responses=True)

@app.websocket("/ws/vitals")
async def ws_vitals(ws: WebSocket):
    await ws.accept()
    last_id = "$"
    try:
        while True:
            # Read risk
            res_risk = await r.xread({"sepsis_risk": last_id}, count=1, block=0)
            if res_risk:
                msgs = res_risk[0][1]
                last_id = msgs[0][0]
                payload = msgs[0][1]
                
                payload["risk"] = float(payload["risk"])
                payload["ts"] = float(payload["ts"])
                if "shap" in payload:
                    payload["shap"] = json.loads(payload["shap"])
                
                # Fetch latest vitals separately to ensure they are fresh
                vitals_res = await r.xrevrange("vitals", count=1)
                if vitals_res:
                    v_payload = vitals_res[0][1]
                    for k in ["HR", "O2Sat", "Temp", "SBP", "MAP", "DBP", "Resp"]:
                        payload[k] = float(v_payload.get(k, 0.0))
                
                await ws.send_json(payload)
    except Exception:
        pass

@app.websocket("/ws/ecg")
async def ws_ecg(ws: WebSocket):
    await ws.accept()
    last_id = "$"
    try:
        while True:
            res = await r.xread({"ecg_risk": last_id}, count=1, block=0)
            if res:
                msgs = res[0][1]
                last_id = msgs[0][0]
                payload = msgs[0][1]
                
                payload["pred"] = int(payload["pred"])
                payload["probs"] = [float(x) for x in eval(payload["probs"])]
                payload["ts"] = float(payload["ts"])
                
                # Ensure beat is parsed correctly
                if "beat" in payload:
                    payload["beat"] = json.loads(payload["beat"])
                
                await ws.send_json(payload)
    except Exception:
        pass