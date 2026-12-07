import { useState, useEffect } from 'react';
import { LineChart, Line, XAxis, YAxis, ResponsiveContainer } from 'recharts';
import './App.css';

function App() {
  const [sepsisRisk, setSepsisRisk] = useState(0);
  const [shapData, setShapData] = useState([]);
  const [ecgData, setEcgData] = useState([]);
  const [ecgPred, setEcgPred] = useState(0);

  useEffect(() => {
    const wsVitals = new WebSocket('ws://localhost:8000/ws/vitals');
    wsVitals.onmessage = (event) => {
      const data = JSON.parse(event.data);
      setSepsisRisk(data.risk);
      
      // Bulletproof check: only set if it's actually an array
      if (data.shap) {
        const parsedShap = typeof data.shap === 'string' ? JSON.parse(data.shap) : data.shap;
        setShapData(Array.isArray(parsedShap) ? parsedShap : []);
      }
    };

    const wsEcg = new WebSocket('ws://localhost:8000/ws/ecg');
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

  const getRiskColor = (risk) => {
    if (risk > 0.7) return '#ff4d4d';
    if (risk > 0.3) return '#ffa64d';
    return '#4dff88';
  };

  const ecgClasses = ["Normal", "Supraventricular", "Ventricular", "Fusion"];

  return (
    <div className="dashboard">
      <header>
        <h1>💓 VitalStream Monitor</h1>
        <p>Real-time ICU Patient Monitoring</p>
      </header>

      <div className="grid">
        <div className="card">
          <h2>Sepsis Risk (AI Prediction)</h2>
          <div className="gauge-container">
            <div className="gauge" style={{ borderColor: getRiskColor(sepsisRisk), boxShadow: `0 0 40px ${getRiskColor(sepsisRisk)}40` }}>
              <span className="risk-value" style={{ color: getRiskColor(sepsisRisk) }}>
                {(sepsisRisk * 100).toFixed(1)}%
              </span>
            </div>
          </div>
          <p className="status-text">
            {sepsisRisk > 0.7 ? "⚠️ CRITICAL: High Sepsis Risk" : 
             sepsisRisk > 0.3 ? "⚡ WARNING: Elevated Risk" : "✅ Patient Stable"}
          </p>
        </div>

        <div className="card wide">
          <div className="ecg-header">
            <h2>ECG Waveform (Lead II)</h2>
            <span className={`badge ${ecgPred !== 0 ? 'alert' : 'normal'}`}>
              {ecgClasses[ecgPred]}
            </span>
          </div>
          
          <div className="chart-container">
            <ResponsiveContainer width="100%" height={250}>
              <LineChart data={ecgData}>
                <Line type="monotone" dataKey="value" stroke={ecgPred !== 0 ? "#ff4d4d" : "#00ffcc"} strokeWidth={2} dot={false} isAnimationActive={false} />
                <XAxis dataKey="time" hide />
                <YAxis domain={[-3, 3]} hide />
              </LineChart>
            </ResponsiveContainer>
          </div>
        </div>

        {/* NEW SHAP EXPLAINER PANEL */}
        <div className="card full-width">
          <h2>🧠 Explainable AI (Why is this the risk?)</h2>
          {shapData.length > 0 ? (
            <div className="shap-container">
              {shapData.map((item, idx) => (
                <div key={idx} className="shap-item">
                  <span className="shap-feature">{item.feature}</span>
                  <div className="shap-bar-bg">
                    <div className="shap-bar-fill" style={{ width: `${Math.min(item.impact * 500, 100)}%` }}></div>
                  </div>
                  <span className="shap-impact">+{item.impact}</span>
                </div>
              ))}
            </div>
          ) : (
            <p style={{ color: '#8b949e' }}>Analyzing vitals...</p>
          )}
        </div>
      </div>
    </div>
  );
}

export default App;