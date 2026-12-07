import { useState, useEffect, useRef } from 'react';
import { LineChart, Line, XAxis, YAxis, ResponsiveContainer } from 'recharts';
import './App.css';

function App() {
  const [sepsisRisk, setSepsisRisk] = useState(0);
  const [shapData, setShapData] = useState([]);
  const [ecgData, setEcgData] = useState([]);
  const [ecgPred, setEcgPred] = useState(0);
  const [vitals, setVitals] = useState({ HR: 0, O2Sat: 0, Temp: 0, SBP: 0 });
  const [cursorPos, setCursorPos] = useState({ x: -100, y: -100 });
  
  // New states for demo animation
  const [isDemoActive, setIsDemoActive] = useState(false);
  const monitorRef = useRef(null);

  // Custom Cursor
  useEffect(() => {
    const updateMousePosition = (e) => {
      setCursorPos({ x: e.clientX, y: e.clientY });
    };
    window.addEventListener('mousemove', updateMousePosition);
    return () => window.removeEventListener('mousemove', updateMousePosition);
  }, []);

  // WebSockets
  useEffect(() => {
    const wsVitals = new WebSocket('wss://vitalstream-production-5fac0338.up.railway.app/ws/vitals');
    wsVitals.onmessage = (event) => {
      const data = JSON.parse(event.data);
      setSepsisRisk(data.risk);
      if (data.shap) setShapData(Array.isArray(data.shap) ? data.shap : []);
      if (data.HR) {
        setVitals({
          HR: data.HR.toFixed(0),
          O2Sat: data.O2Sat.toFixed(0),
          Temp: data.Temp.toFixed(1),
          SBP: data.SBP.toFixed(0),
        });
      }
    };

    const wsEcg = new WebSocket('wss://vitalstream-production-5fac0338.up.railway.app/ws/ecg');
    wsEcg.onmessage = (event) => {
      const data = JSON.parse(event.data);
      setEcgPred(data.pred);
      if (data.beat) {
        const formattedData = data.beat.map((val, index) => ({ time: index, value: val }));
        setEcgData(formattedData);
      }
    };

    return () => {
      wsVitals.close();
      wsEcg.close();
    };
  }, []);

  const isCritical = sepsisRisk > 0.7;

  // Handle "Live Demo" button
  const playDemo = () => {
    monitorRef.current?.scrollIntoView({ behavior: 'smooth' });
    setIsDemoActive(true);
    // Remove the glow effect after 3 seconds
    setTimeout(() => setIsDemoActive(false), 3000);
  };

  return (
    <div className="app-wrapper">
      <div className="cursor-dot" style={{ left: `${cursorPos.x}px`, top: `${cursorPos.y}px` }}></div>

      {/* HEADER */}
      <nav className="navbar">
        <div className="nav-left">
          <div className="logo" onClick={() => window.scrollTo({top: 0, behavior: 'smooth'})} style={{ cursor: 'pointer' }}>
            <span className="logo-icon beeping-heart">❤️</span> VitalStream
          </div>
          <div className="nav-links">
            <a href="#how">How It Works</a>
            <a href="#tech">Technology</a>
            <a href="#about">About SCG</a>
            <a href="#guide">Primary Care Guide</a>
          </div>
        </div>
        <div className="nav-right">
          <button className="btn-icon">🌐 EN ⌄</button>
          <button className="btn-primary" onClick={playDemo}>Measure</button>
        </div>
      </nav>

      {/* HERO SECTION */}
      <main className="hero-container">
        <div className="hero-left">
          <div className="badge">Clinically tested technology • No app install</div>
          <h1>Check Patient Vitals Online - Real-Time</h1>
          <p>
            Monitor heart rate, SpO2, and predict Sepsis risk instantly using our 
            advanced AI streaming backend. No hardware setup required.
          </p>
          <div className="hero-buttons">
            <button className="btn-primary large" onClick={playDemo}>Start Live Demo</button>
          </div>
          <ul className="checklist">
            <li>✓ Free Online Tool</li>
            <li>✓ Real-Time AI Predictions</li>
            <li>✓ 10-Second Setup</li>
          </ul>
          <div className="disclaimer">
            <span>ℹ️</span> An estimated heart rate is not a medical diagnosis. <a href="#disclaimer">Disclaimer</a>
          </div>
        </div>

        {/* LIVE MONITOR CARD */}
        <div className="hero-right" ref={monitorRef}>
          <div className={`monitor-card ${isDemoActive ? 'demo-glow' : ''}`}>
            <div className="card-header">
              <span className="card-icon">📱</span>
              <h3>Live ICU Monitor</h3>
            </div>
            <p className="card-subtext">Streaming real-time patient data via WebSockets.</p>
            
            <div className="live-vitals">
              <div className="vital-box">
                <span>HEART RATE</span>
                <strong style={{ color: isCritical ? '#ef4444' : '#f8fafc' }}>{vitals.HR} <small>bpm</small></strong>
              </div>
              <div className="vital-box">
                <span>SpO2</span>
                <strong>{vitals.O2Sat} <small>%</small></strong>
              </div>
              <div className="vital-box">
                <span>BP (SYS)</span>
                <strong>{vitals.SBP} <small>mmHg</small></strong>
              </div>
              <div className="vital-box">
                <span>SEPSIS RISK</span>
                <strong style={{ color: isCritical ? '#ef4444' : '#4ade80' }}>
                  {(sepsisRisk * 100).toFixed(1)}%
                </strong>
              </div>
            </div>

            <div className="card-graph">
              <ResponsiveContainer width="100%" height={120}>
                <LineChart data={ecgData}>
                  <Line type="monotone" dataKey="value" stroke={isCritical ? "#ef4444" : "#38bdf8"} strokeWidth={2} dot={false} isAnimationActive={false} />
                  <XAxis dataKey="time" hide />
                  <YAxis domain={[-3, 3]} hide />
                </LineChart>
              </ResponsiveContainer>
            </div>

            <div className="card-footer">
              {/* EMERGENCY NUMBER DIALER */}
              <span>Need help? <a href="tel:108" className="emergency-link">Call Emergency (108)</a></span>
            </div>
          </div>
        </div>
      </main>

      {/* SECTIONS FOR NAVIGATION */}
      <section className="how-it-works" id="how">
        <h2>How It Works</h2>
        <p>Unlike traditional monitors, VitalStream uses advanced AI models to predict critical events before they happen.</p>
        <div className="feature-grid">
          <div className="feature">
            <h3>1. Stream Data</h3>
            <p>Our backend streams real-time vitals directly from the ICU bed.</p>
          </div>
          <div className="feature">
            <h3>2. AI Prediction</h3>
            <p>Two AI models run in parallel to detect Sepsis and arrhythmias.</p>
          </div>
          <div className="feature">
            <h3>3. Explainable Alerts</h3>
            <p>Our SHAP explainer tells the doctor exactly which vitals are failing.</p>
          </div>
        </div>
      </section>

      <section className="content-section" id="tech">
        <h2>Technology</h2>
        <p>VitalStream is powered by a high-throughput architecture using <strong>Redis Streams</strong> for event handling, <strong>FastAPI</strong> for WebSockets, and <strong>XGBoost</strong> + <strong>PyTorch</strong> for real-time inference.</p>
        <div className="tech-badges">
          <span>Redis Streams</span>
          <span>FastAPI</span>
          <span>XGBoost</span>
          <span>PyTorch 1D-CNN</span>
          <span>SHAP</span>
        </div>
      </section>

      <section className="content-section" id="about">
        <h2>About SCG</h2>
        <p>SCG (Streaming Clinical Graphics) is a framework designed to make medical AI accessible and explainable. We believe doctors shouldn't just see a number, they should see the <em>why</em>.</p>
      </section>

      <section className="content-section" id="guide">
        <h2>Primary Care Guide</h2>
        <p>Early detection saves lives. If your patient shows a sepsis risk above 70%, follow standard emergency protocols immediately. Use the 108 emergency dialer provided in the monitor if immediate transport is required.</p>
      </section>

      {/* MASSIVE FOOTER (No App Store buttons) */}
      <footer className="site-footer">
        <div className="footer-top">
          <h2>Start Monitoring Today</h2>
          <p>Monitor your vitals anytime, anywhere. No wearables needed.</p>
          <button className="btn-primary large" onClick={playDemo}>Launch Live Demo</button>
        </div>

        <div className="footer-middle">
          <div className="footer-brand-col">
            <div className="footer-logo">
              <span className="beeping-heart">❤️</span> VitalStream
            </div>
            <p>Measure patient vitals using AI streaming. No wearables needed.</p>
          </div>

          <div className="footer-links-col">
            <h4>Use VitalStream</h4>
            <a href="#how">Online Vital Monitor</a>
            <a href="#tech">Technology Stack</a>
            <a href="#guide">Measurement instructions</a>
          </div>
          <div className="footer-links-col">
            <h4>Learn</h4>
            <a href="#guide">Resting heart rate guide</a>
            <a href="#tech">How AI works</a>
          </div>
          <div className="footer-links-col">
            <h4>For professionals</h4>
            <a href="#tech">Clinical XGBoost guide</a>
            <a href="#about">OpenSCG ↗</a>
          </div>
          <div className="footer-links-col">
            <h4>Support & legal</h4>
            <a href="tel:108">Emergency Contact (108)</a>
            <a href="#about">Our story</a>
            <a href="#privacy">Privacy</a>
            <a href="#terms">Terms</a>
            <a href="#disclaimer">Disclaimer</a>
          </div>
        </div>

        <div className="footer-bottom">
          <div className="lang-selector">
            <span>English</span>
            <span>Español</span>
            <span>Português</span>
            <span>Deutsch</span>
            <span>Français</span>
            <span>日本語</span>
          </div>
          <p>© 2024 - 2026 VitalStream. Built by Laxmi Chandrahaas Donthula. All rights reserved.</p>
        </div>
      </footer>
    </div>
  );
}

export default App;