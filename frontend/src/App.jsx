import { useState, useEffect } from 'react';
import { 
  CloudRain, 
  Sun, 
  Thermometer, 
  Droplets, 
  Gauge, 
  ArrowUp, 
  Battery, 
  BatteryWarning,
  Activity
} from 'lucide-react';
import { 
  LineChart, 
  Line, 
  XAxis, 
  YAxis, 
  CartesianGrid, 
  Tooltip, 
  ResponsiveContainer 
} from 'recharts';

function App() {
  const [telemetry, setTelemetry] = useState(null);
  const [history, setHistory] = useState([]);
  const [status, setStatus] = useState('offline');

  useEffect(() => {
    const fetchTelemetry = async () => {
      try {
        const response = await fetch('http://localhost:8000/api/telemetry/latest');
        if (response.ok) {
          const data = await response.json();
          if (data.data) {
            setTelemetry(data.data);
            setStatus('online');
            
            // Keep last 20 readings for the chart
            setHistory(prev => {
              const newHistory = [...prev, {
                time: new Date(data.data.timestamp).toLocaleTimeString([], {hour: '2-digit', minute:'2-digit', second:'2-digit'}),
                alt: data.data.altitude
              }];
              if (newHistory.length > 20) return newHistory.slice(newHistory.length - 20);
              return newHistory;
            });
          }
        }
      } catch (error) {
        setStatus('offline');
      }
    };

    fetchTelemetry();
    const interval = setInterval(fetchTelemetry, 2000);
    return () => clearInterval(interval);
  }, []);

  return (
    <div className="app-container">
      <header>
        <h1>Quadcopter Telemetry</h1>
        <div className={`status-badge ${status}`}>
          <div className="live-indicator"></div>
          {status === 'online' ? 'System Online' : 'No Connection'}
        </div>
      </header>

      <main>
        <div className="dashboard-grid">
          {/* Temperature */}
          <div className="glass-panel metric-card">
            <div className="metric-icon">
              <Thermometer size={24} />
            </div>
            <div className="metric-info">
              <h3>Avg. Temperature</h3>
              <div className="metric-value">
                {telemetry ? telemetry.temperature.toFixed(1) : '--'}
                <span className="metric-unit">°C</span>
              </div>
            </div>
          </div>

          {/* Humidity */}
          <div className="glass-panel metric-card">
            <div className="metric-icon">
              <Droplets size={24} />
            </div>
            <div className="metric-info">
              <h3>Rel. Humidity</h3>
              <div className="metric-value">
                {telemetry ? telemetry.humidity.toFixed(1) : '--'}
                <span className="metric-unit">%</span>
              </div>
            </div>
          </div>

          {/* Pressure */}
          <div className="glass-panel metric-card">
            <div className="metric-icon">
              <Gauge size={24} />
            </div>
            <div className="metric-info">
              <h3>Atmos. Pressure</h3>
              <div className="metric-value">
                {telemetry ? telemetry.pressure.toFixed(1) : '--'}
                <span className="metric-unit">hPa</span>
              </div>
            </div>
          </div>

          {/* Altitude */}
          <div className="glass-panel metric-card">
            <div className="metric-icon">
              <ArrowUp size={24} />
            </div>
            <div className="metric-info">
              <h3>Altitude</h3>
              <div className="metric-value">
                {telemetry ? telemetry.altitude.toFixed(1) : '--'}
                <span className="metric-unit">m</span>
              </div>
            </div>
          </div>

          {/* Battery */}
          <div className="glass-panel metric-card">
            <div className="metric-icon">
              {telemetry && telemetry.battery < 20 ? (
                <BatteryWarning size={24} color="#ef4444" />
              ) : (
                <Battery size={24} />
              )}
            </div>
            <div className="metric-info">
              <h3>Battery Level</h3>
              <div className="metric-value">
                {telemetry ? Math.max(0, telemetry.battery).toFixed(1) : '--'}
                <span className="metric-unit">%</span>
              </div>
            </div>
          </div>

          {/* Rain Prediction Panel */}
          <div className="glass-panel prediction-panel">
            <h2 className="section-title" style={{justifyContent: 'center'}}>
              <Activity size={20} />
              AI Rain Prediction
            </h2>
            {telemetry ? (
              <>
                <div className="prediction-icon">
                  {telemetry.prediction === 'Rain Expected' ? (
                    <CloudRain size={64} color="#3b82f6" />
                  ) : (
                    <Sun size={64} color="#f59e0b" />
                  )}
                </div>
                <div className={`prediction-result ${telemetry.prediction === 'Rain Expected' ? 'rain' : 'clear'}`}>
                  {telemetry.prediction}
                </div>
                <div className="prediction-prob">
                  Confidence: {(telemetry.rain_probability * 100).toFixed(1)}%
                </div>
                <p style={{ marginTop: '1rem', color: 'var(--text-secondary)', fontSize: '0.875rem' }}>
                  Model inference based on live atmospheric sensor data.
                </p>
              </>
            ) : (
              <p style={{ color: 'var(--text-secondary)' }}>Waiting for telemetry data...</p>
            )}
          </div>

          {/* Altimeter Chart */}
          <div className="glass-panel chart-container">
            <h2 className="section-title">Altitude Tracking</h2>
            <ResponsiveContainer width="100%" height="80%">
              <LineChart data={history}>
                <CartesianGrid strokeDasharray="3 3" stroke="#334155" vertical={false} />
                <XAxis 
                  dataKey="time" 
                  stroke="#94a3b8" 
                  tick={{fill: '#94a3b8', fontSize: 12}} 
                  tickMargin={10}
                />
                <YAxis 
                  stroke="#94a3b8" 
                  tick={{fill: '#94a3b8', fontSize: 12}} 
                  domain={['dataMin - 2', 'dataMax + 2']} 
                />
                <Tooltip 
                  contentStyle={{ backgroundColor: '#1e293b', border: 'none', borderRadius: '8px', color: '#f8fafc' }}
                  itemStyle={{ color: '#3b82f6' }}
                />
                <Line 
                  type="monotone" 
                  dataKey="alt" 
                  stroke="#3b82f6" 
                  strokeWidth={3} 
                  dot={false}
                  activeDot={{ r: 8 }}
                  animationDuration={300}
                />
              </LineChart>
            </ResponsiveContainer>
          </div>

        </div>
      </main>
    </div>
  );
}

export default App;
