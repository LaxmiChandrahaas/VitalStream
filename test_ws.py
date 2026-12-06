import asyncio
import websockets
import json

async def listen():
    print("Connecting to Sepsis WebSocket...")
    try:
        async with websockets.connect("ws://localhost:8000/ws/vitals") as ws:
            while True:
                msg = await ws.recv()
                data = json.loads(msg)
                # Convert the string back to a float
                risk = float(data['risk'])
                print(f"LIVE DATA: Patient {data['patient_id']} | Sepsis Risk: {risk:.4f}")
    except Exception as e:
        print(f"Connection failed: {e}")

if __name__ == "__main__":
    asyncio.run(listen())