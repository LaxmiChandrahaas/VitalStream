from fastapi import FastAPI, WebSocket
from fastapi.middleware.cors import CORSMiddleware
import redis.asyncio as redis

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
            res = await r.xread({"sepsis_risk": last_id}, count=1, block=0)
            if res:
                msgs = res[0][1]
                last_id = msgs[0][0]
                payload = msgs[0][1]
                
                # Convert strings back to numbers for the frontend
                payload["risk"] = float(payload["risk"])
                payload["ts"] = float(payload["ts"])
                
                await ws.send_json(payload)
    except:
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
                
                await ws.send_json(payload)
    except:
        pass