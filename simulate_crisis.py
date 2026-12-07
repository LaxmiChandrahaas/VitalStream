# simulate_crisis.py
import redis
import time

def main():
    r = redis.Redis(host="localhost", port=6380, decode_responses=True)
    print("🚨 INJECTING CRITICAL PATIENT VITALS 🚨")
    
    # Injecting highly septic vitals (high HR, low BP, high Lactate)
    critical_vitals = {
        "HR": 135.0, 
        "O2Sat": 88.0, 
        "Temp": 39.5, 
        "SBP": 75.0, 
        "MAP": 55.0, 
        "DBP": 45.0, 
        "Resp": 32.0, 
        "Lactate": 6.5, 
        "WBC": 22.0, 
        "Creatinine": 2.8, 
        "Glucose": 210.0,
        "patient_id": "P1",
        "ts": time.time()
    }

    # Send this bad data to the vitals stream a few times to trick the AI
    for i in range(5):
        r.xadd("vitals", critical_vitals, maxlen=2000)
        print(f"Sent critical payload {i+1}/5...")
        time.sleep(1)
        
    print("✅ Done. Look at the dashboard!")

if __name__ == "__main__":
    main()