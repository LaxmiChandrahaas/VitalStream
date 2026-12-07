# 💓 VitalStream: Real-Time ICU & Sepsis Monitor

VitalStream is a high-performance, real-time clinical dashboard that streams ICU patient vitals, predicts Sepsis risk using XGBoost, detects cardiac arrhythmias using PyTorch (1D-CNN), and explains the AI's reasoning using SHAP values.

## 🏗️ Architecture
- **Data Source:** PhysioNet 2019 (Vitals) & MIT-BIH (ECG)
- **Event Streaming:** Redis Streams (Port 6380)
- **AI Inference:** Python (XGBoost, PyTorch, SHAP)
- **Backend API:** FastAPI (WebSockets)
- **Frontend:** React, Recharts, Vite

## ✨ Key Features
1. **Real-Time Streaming:** Vitals and ECG waveforms update live via WebSockets.
2. **Explainable AI (XAI):** When Sepsis risk rises, SHAP values show exactly *why* (e.g., rising Lactate, dropping BP).
3. **Clinical UI:** A premium, dark-mode interface built for doctors, complete with a 1-click emergency dialer (108).
4. **Crisis Simulation:** Includes a script to inject critical vitals for demonstration.

## 🚀 How to Run Locally

### Prerequisites
- Python 3.10+
- Node.js & npm
- Redis (or use the portable version included)

### 1. Start the Backend
Open 6 terminal tabs and run the following from the root directory:
```bash
# Tab 1: Database (Portable Redis)
.\redis-portable\redis-server.exe --port 6380

# Tab 2: Vitals Replayer
python replayer_vitals.py

# Tab 3: ECG Replayer
python replayer_ecg.py

# Tab 4: Sepsis AI Worker
python worker_sepsis.py

# Tab 5: ECG AI Worker
python worker_ecg.py

# Tab 6: FastAPI Backend
cd backend
uvicorn main:app --reload


2. Start the Frontend
Open a 7th terminal tab:

bash
cd frontend
npm install
npm run dev
Open http://localhost:5173 to view the dashboard.

3. Trigger a Crisis (Demo)
To see the AI react to a critical patient, run this in an 8th terminal:

bash
python simulate_crisis.py
👨‍💻 Author
Built by Laxmi Chandrahaas Donthula

text

---

### 🎬 Step 2: The 3-Minute Demo Video Script
Record your screen using OBS Studio or Loom. Read this script while clicking around your dashboard.

- **0:00 - 0:20 (The Hook):** "Hi, I'm Laxmi Chandrahaas. Sepsis kills 11 million people a year, mostly because traditional hospital monitors are too slow. By the time they beep, it's often too late. So I built **VitalStream**—a real-time, explainable AI dashboard."
- **0:20 - 0:45 (The Dashboard):** "Here is the live interface. On the right, we have an ECG waveform streaming in real-time. The data is flowing through Redis Streams, processed by a PyTorch 1D-CNN, and pushed via FastAPI WebSockets."
- **0:45 - 1:15 (The Crisis):** "Let's see what happens when a patient deteriorates. I'll run my crisis simulation script. *(Run `python simulate_crisis.py`)*. Notice the Heart Rate spikes to 135, Blood Pressure crashes to 75, and the Sepsis Risk shoots up to critical red."
- **1:15 - 1:45 (The Magic):** "But a red number isn't enough for a doctor. Look at the bottom—**Explainable AI**. The SHAP values instantly tell the doctor *why* the risk is high: rising Lactate levels and dropping MAP. This is the difference between a black box and a clinical tool."
- **1:45 - 2:00 (Outro):** "This is fully containerized, documented, and ready to scale. The code is on my GitHub. Thank you."

---

### 🐳 Step 3 (Optional): Docker
*If you want to try Docker again, this is the one-command setup. If it gives you trouble on Windows, skip it—your local setup is perfectly fine for the demo.*

Create a file named **`docker-compose.yml`** in your root folder:
```yaml
version: '3.8'
services:
  redis:
    image: redis:alpine
    ports:
      - "6380:6379"

  backend:
    build: ./backend
    ports:
      - "8000:8000"
    depends_on:
      - redis
    environment:
      - REDIS_HOST=redis
      - REDIS_PORT=6379
    volumes:
      - ./models:/app/models
      - ./data:/app/data

  frontend:
    build: ./frontend
    ports:
      - "5173:80"
    depends_on:
      - backend