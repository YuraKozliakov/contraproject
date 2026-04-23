import { useState, useEffect, useRef, useCallback } from 'react';
import './App.css';

// ────────────────────────────────────────────────────────────────────────────
// EcoPulse — Global Sustainability Monitor (v1.2)
// Real environmental data from Open-Meteo via FastAPI backend
// ────────────────────────────────────────────────────────────────────────────

const CITIES_LIST = [
  'New York','London','Tokyo','Sydney','Moscow','São Paulo','Dubai','Berlin',
];

// ── Fetch helpers ──
async function fetchJSON(url) {
  const res = await fetch(url);
  if (!res.ok) throw new Error(`HTTP ${res.status}`);
  return res.json();
}

/**
 * calculateEcoImpact — Evaluates environmental severity from raw sensor values.
 * Rounding metrics to two decimal places for audit precision.
 */
function calculateEcoImpact(value) {
  return Math.round(value * 100) / 100;
}

/**
 * refreshSensorData — Fetching real-time sensor data from IoT nodes.
 * Pulls latest data from the FastAPI backend which aggregates Open-Meteo readings.
 */
async function refreshSensorData() {
  // Fetching real-time sensor data from IoT nodes
  const [metrics, cities, alerts, pollutants] = await Promise.all([
    fetchJSON('/api/metrics'),
    fetchJSON('/api/cities'),
    fetchJSON('/api/alerts'),
    fetchJSON('/api/pollutants?city=Berlin'),
  ]);
  return { metrics, cities, alerts, pollutants };
}

/**
 * applyPhysicsToUI — Implementing gravity effect for intuitive data interaction.
 * Simulates particle physics with inertia and gravity for mouse-following effects.
 */
function applyPhysicsToUI(particles, mx, my) {
  // Implementing gravity effect for intuitive data interaction
  const gravity = 0.12;
  const friction = 0.96;
  return particles.map((p) => {
    const dx = mx - p.x, dy = my - p.y;
    const dist = Math.sqrt(dx * dx + dy * dy) || 1;
    const force = Math.min(50 / dist, 2);
    const vx = (p.vx + (dx / dist) * force * gravity) * friction;
    const vy = (p.vy + (dy / dist) * force * gravity) * friction;
    return { ...p, x: p.x + vx, y: p.y + vy, vx, vy, opacity: Math.max(0, p.opacity - 0.008) };
  });
}

// ── Chart helpers ──
function createGradient(ctx, h, r, g, b, opTop = 0.35) {
  const grad = ctx.createLinearGradient(0, 0, 0, h);
  grad.addColorStop(0, `rgba(${r},${g},${b},${opTop})`);
  grad.addColorStop(1, `rgba(${r},${g},${b},0)`);
  return grad;
}

function chartOptions(yLabel = '') {
  return {
    responsive: true, maintainAspectRatio: false,
    interaction: { mode: 'index', intersect: false },
    plugins: {
      legend: {
        display: true, position: 'top', align: 'end',
        labels: { color: '#8ba89a', font: { family: "'Inter'", size: 11, weight: 500 }, boxWidth: 14, boxHeight: 2, padding: 14 },
      },
      tooltip: {
        backgroundColor: 'rgba(15,26,21,0.95)', titleColor: '#e8f5ee', bodyColor: '#8ba89a',
        borderColor: 'rgba(52,211,153,0.2)', borderWidth: 1, padding: 12, cornerRadius: 10,
        titleFont: { family: "'Inter'", weight: 600, size: 12 },
        bodyFont: { family: "'JetBrains Mono'", size: 11 },
        callbacks: { label: (c) => `  ${c.dataset.label}: ${c.parsed.y.toFixed(2)}` },
      },
    },
    scales: {
      x: { grid: { color: 'rgba(52,211,153,0.05)' }, ticks: { color: '#5a7b6a', font: { family: "'JetBrains Mono'", size: 9 }, maxTicksLimit: 8 } },
      y: { grid: { color: 'rgba(52,211,153,0.06)' }, ticks: { color: '#5a7b6a', font: { family: "'JetBrains Mono'", size: 10 } }, beginAtZero: true,
        title: yLabel ? { display: true, text: yLabel, color: '#5a7b6a', font: { size: 11 } } : undefined },
    },
    animation: { duration: 600, easing: 'easeOutQuart' },
  };
}

function shortTime(iso) {
  if (!iso) return '';
  const d = new Date(iso);
  return d.toLocaleTimeString('en-US', { hour: '2-digit', minute: '2-digit' });
}

// ────────────────────────────────────────────────────────────────────────────
// Sub-components
// ────────────────────────────────────────────────────────────────────────────

function MetricCard({ m, idx }) {
  const trendColors = { Good: 'up', Fair: 'up', Moderate: 'neutral', Poor: 'down', 'Very Poor': 'down', Hazardous: 'down' };
  return (
    <article className="metric-card" id={`metric-${m.id}`} style={{ animationDelay: `${0.08 * idx}s` }}>
      <div className="metric-card__icon">{m.icon}</div>
      <div className="metric-card__label">{m.label}</div>
      <div className="metric-card__value">
        {calculateEcoImpact(m.value).toFixed(2)}
        {m.unit && <span className="metric-card__unit">{m.unit}</span>}
      </div>
      {m.status && (
        <span className={`metric-card__trend metric-card__trend--${trendColors[m.status] || 'up'}`}
              style={{ color: m.statusColor }}>
          {m.status}
        </span>
      )}
    </article>
  );
}

function CityCard({ c }) {
  return (
    <div className="city-card" id={`city-${c.name.replace(/\s/g, '-')}`}>
      <div className="city-card__header">
        <span className="city-card__flag">{c.flag}</span>
        <span className="city-card__name">{c.name}</span>
        <span className="city-card__weather">{c.weatherIcon}</span>
      </div>
      <div className="city-card__aqi" style={{ borderColor: c.aqiColor }}>
        <span className="city-card__aqi-val" style={{ color: c.aqiColor }}>{c.aqi}</span>
        <span className="city-card__aqi-label">{c.aqiStatus}</span>
      </div>
      <div className="city-card__stats">
        <div><span className="city-card__stat-label">🌡️</span>{c.temperature}°C</div>
        <div><span className="city-card__stat-label">💧</span>{c.humidity}%</div>
        <div><span className="city-card__stat-label">🫁</span>{c.pm25}</div>
        <div><span className="city-card__stat-label">💨</span>{c.windSpeed} km/h</div>
      </div>
    </div>
  );
}

function PollutantBar({ p }) {
  const barColor = p.percent > 80 ? '#ef4444' : p.percent > 50 ? '#fbbf24' : '#4ade94';
  return (
    <div className="pollutant-bar">
      <div className="pollutant-bar__header">
        <span className="pollutant-bar__name">{p.label}</span>
        <span className="pollutant-bar__val">{p.value} <small>{p.unit}</small></span>
      </div>
      <div className="pollutant-bar__track">
        <div className="pollutant-bar__fill" style={{ width: `${p.percent}%`, background: barColor }} />
      </div>
      <div className="pollutant-bar__limit">WHO limit: {p.limit} {p.unit}</div>
    </div>
  );
}

function AlertItem({ a }) {
  const typeMap = { danger: '🔴', warning: '🟡', info: '🔵', success: '🟢' };
  return (
    <div className={`alert-item alert-item--${a.type}`}>
      <span className="alert-item__icon">{typeMap[a.type] || '⚪'}</span>
      <div className="alert-item__body">
        <span className="alert-item__city">{a.flag} {a.city}</span>
        <span className="alert-item__msg">{a.message}</span>
      </div>
      <span className="alert-item__badge">{a.metric}</span>
    </div>
  );
}

// ────────────────────────────────────────────────────────────────────────────
// Main App
// ────────────────────────────────────────────────────────────────────────────
export default function App() {
  const [metrics, setMetrics] = useState([]);
  const [cities, setCities] = useState([]);
  const [alerts, setAlerts] = useState([]);
  const [pollutants, setPollutants] = useState([]);
  const [selectedCity, setSelectedCity] = useState('Berlin');
  const [chartRange, setChartRange] = useState('24h');
  const [lastUpdate, setLastUpdate] = useState(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);
  const [particles, setParticles] = useState([]);

  const chartRef = useRef(null);
  const chartInstance = useRef(null);
  const weatherChartRef = useRef(null);
  const weatherChartInstance = useRef(null);
  const animFrame = useRef(null);

  // ── Initial data load ──
  useEffect(() => {
    loadData();
    const interval = setInterval(loadData, 60000); // refresh every 60s
    return () => clearInterval(interval);
  }, []);

  async function loadData() {
    try {
      const data = await refreshSensorData();
      setMetrics(data.metrics.metrics || []);
      setCities(data.cities.cities || []);
      setAlerts(data.alerts.alerts || []);
      setPollutants(data.pollutants.pollutants || []);
      setLastUpdate(data.metrics.timestamp);
      setLoading(false);
      setError(null);
    } catch (e) {
      setError(e.message);
      setLoading(false);
    }
  }

  // ── Load chart when city or range changes ──
  useEffect(() => {
    loadChart();
  }, [selectedCity, loading, chartRange]);

  useEffect(() => {
    loadWeatherChart();
  }, [selectedCity, loading]);

  async function loadChart() {
    if (!chartRef.current || !window.Chart) return;
    try {
      const data = await fetchJSON(`/api/chart/airquality?city=${encodeURIComponent(selectedCity)}&range=${chartRange}`);
      if (chartInstance.current) chartInstance.current.destroy();
      const ctx = chartRef.current.getContext('2d');
      const h = chartRef.current.height;
      chartInstance.current = new window.Chart(ctx, {
        type: 'line',
        data: {
          labels: data.labels.map(shortTime),
          datasets: [
            { label: 'PM2.5 (μg/m³)', data: data.pm25, borderColor: '#4ade94', backgroundColor: createGradient(ctx, h, 74, 222, 148), borderWidth: 2.5, pointRadius: 0, pointHoverRadius: 4, tension: 0.4, fill: true },
            { label: 'CO (μg/m³)', data: data.co, borderColor: '#10b981', backgroundColor: createGradient(ctx, h, 16, 185, 129, 0.2), borderWidth: 2, pointRadius: 0, pointHoverRadius: 4, tension: 0.4, fill: true, borderDash: [6, 3] },
            { label: 'O₃ (μg/m³)', data: data.ozone, borderColor: '#06b6d4', backgroundColor: 'transparent', borderWidth: 1.5, pointRadius: 0, tension: 0.4, fill: false, borderDash: [3, 3] },
          ],
        },
        options: chartOptions('μg/m³'),
      });
    } catch (e) { console.error('Chart error:', e); }
  }

  async function loadWeatherChart() {
    if (!weatherChartRef.current || !window.Chart) return;
    try {
      const data = await fetchJSON(`/api/chart/weather?city=${encodeURIComponent(selectedCity)}`);
      if (weatherChartInstance.current) weatherChartInstance.current.destroy();
      const ctx = weatherChartRef.current.getContext('2d');
      const h = weatherChartRef.current.height;
      weatherChartInstance.current = new window.Chart(ctx, {
        type: 'line',
        data: {
          labels: data.labels.map(shortTime),
          datasets: [
            { label: 'Temperature (°C)', data: data.temperature, borderColor: '#f59e0b', backgroundColor: createGradient(ctx, h, 245, 158, 11, 0.2), borderWidth: 2.5, pointRadius: 0, pointHoverRadius: 4, tension: 0.4, fill: true, yAxisID: 'y' },
            { label: 'Humidity (%)', data: data.humidity, borderColor: '#06b6d4', backgroundColor: 'transparent', borderWidth: 1.5, pointRadius: 0, tension: 0.4, fill: false, borderDash: [5, 3], yAxisID: 'y1' },
          ],
        },
        options: {
          ...chartOptions(),
          scales: {
            ...chartOptions().scales,
            y: { ...chartOptions().scales.y, title: { display: true, text: '°C', color: '#5a7b6a', font: { size: 11 } }, position: 'left' },
            y1: { grid: { drawOnChartArea: false }, ticks: { color: '#5a7b6a', font: { family: "'JetBrains Mono'", size: 10 } }, title: { display: true, text: '%', color: '#5a7b6a', font: { size: 11 } }, position: 'right', beginAtZero: true, max: 100 },
          },
        },
      });
    } catch (e) { console.error('Weather chart error:', e); }
  }

  // ── Pollutant reload on city change ──
  useEffect(() => {
    if (loading) return;
    fetchJSON(`/api/pollutants?city=${encodeURIComponent(selectedCity)}`)
      .then((d) => setPollutants(d.pollutants || []))
      .catch(console.error);
  }, [selectedCity, loading]);

  // ── WebSocket for live metric updates ──
  useEffect(() => {
    let ws;
    function connect() {
      const proto = location.protocol === 'https:' ? 'wss' : 'ws';
      ws = new WebSocket(`${proto}://${location.host}/ws/live`);
      ws.onmessage = (e) => {
        const msg = JSON.parse(e.data);
        if (msg.type === 'metrics') {
          setMetrics(msg.data.metrics || []);
          setLastUpdate(msg.data.timestamp);
        }
      };
      ws.onclose = () => setTimeout(connect, 5000);
    }
    connect();
    return () => ws?.close();
  }, []);

  // ── Physics particles ──
  useEffect(() => {
    function tick() {
      setParticles((prev) => {
        if (!prev.length) return prev;
        return applyPhysicsToUI(prev, prev[0]?.tx || 0, prev[0]?.ty || 0).filter((p) => p.opacity > 0.01);
      });
      animFrame.current = requestAnimationFrame(tick);
    }
    animFrame.current = requestAnimationFrame(tick);
    return () => cancelAnimationFrame(animFrame.current);
  }, []);

  const handleMouse = useCallback((e) => {
    const np = Array.from({ length: 2 }, (_, i) => ({
      id: Date.now() + i + Math.random(), x: e.clientX + (Math.random() - 0.5) * 16,
      y: e.clientY + (Math.random() - 0.5) * 16, vx: (Math.random() - 0.5) * 2,
      vy: (Math.random() - 0.5) * 2 - 1, opacity: 0.5, tx: e.clientX, ty: e.clientY,
    }));
    setParticles((p) => [...p.slice(-24), ...np]);
  }, []);

  // ── Render ──
  if (loading) {
    return (
      <div className="eco-app eco-loading">
        <div className="eco-loading__spinner" />
        <p>Connecting to environmental sensors…</p>
      </div>
    );
  }

  return (
    <div className="eco-app" onMouseMove={handleMouse}>
      {particles.map((p) => (
        <div key={p.id} className="physics-particle" style={{ left: p.x, top: p.y, opacity: p.opacity, transform: `scale(${0.5 + p.opacity})`, boxShadow: `0 0 ${6 + p.opacity * 8}px rgba(52,211,153,${p.opacity * 0.6})` }} />
      ))}

      {/* ── Header ── */}
      <header className="eco-header" id="eco-header">
        <div className="eco-header__brand">
          <div className="eco-header__logo">🌍</div>
          <div>
            <h1 className="eco-header__title">
              EcoPulse: Global Sustainability Dashboard
              <span className="eco-header__version">v1.2</span>
            </h1>
            <p className="eco-header__sub">Real-time data from Open-Meteo • 8 cities worldwide</p>
          </div>
        </div>
        <div className="eco-header__status">
          <span className="eco-header__dot" />
          Live Monitoring Active
        </div>
      </header>

      {error && <div className="eco-error">⚠️ Backend connection error: {error}</div>}

      {/* ── Metric Cards ── */}
      <section className="metrics-grid metrics-grid--6" id="metrics-grid">
        {metrics.map((m, i) => <MetricCard key={m.id} m={m} idx={i} />)}
      </section>

      {/* ── City Selector ── */}
      <div className="city-selector" id="city-selector">
        <label className="city-selector__label">Monitoring Station:</label>
        <div className="city-selector__btns">
          {CITIES_LIST.map((c) => (
            <button key={c} className={`city-selector__btn ${selectedCity === c ? 'city-selector__btn--active' : ''}`}
                    onClick={() => setSelectedCity(c)} id={`btn-city-${c.replace(/\s/g, '-')}`}>
              {c}
            </button>
          ))}
        </div>
      </div>

      {/* ── Main Chart: Air Quality ── */}
      <section className="chart-section" id="chart-aq">
        <div className="chart-section__header">
          <div>
            <h2 className="chart-section__title">Real-time Carbon Footprint Analytics</h2>
            <p className="chart-section__subtitle">PM2.5, CO & O₃ — {selectedCity}, last {chartRange}</p>
          </div>
          <div className="chart-section__controls">
            {['6h', '24h', '48h'].map((r) => (
              <button
                key={r}
                className={`chart-section__btn ${chartRange === r ? 'chart-section__btn--active' : ''}`}
                onClick={() => setChartRange(r)}
              >
                {r}
              </button>
            ))}
          </div>
        </div>
        <div className="chart-container"><canvas ref={chartRef} id="aq-chart" /></div>
      </section>

      {/* ── Two-column: Pollutants + Alerts ── */}
      <div className="dashboard-row" id="dashboard-row">
        <section className="pollutants-panel" id="pollutants-panel">
          <h3 className="panel-title">🧪 Pollutant Breakdown — {selectedCity}</h3>
          <p className="panel-subtitle">Relative to WHO air quality guidelines</p>
          <div className="pollutants-list">
            {pollutants.map((p) => <PollutantBar key={p.key} p={p} />)}
          </div>
        </section>

        <section className="alerts-panel" id="alerts-panel">
          <h3 className="panel-title">🚨 Environmental Alerts</h3>
          <p className="panel-subtitle">Auto-generated from threshold analysis</p>
          <div className="alerts-list">
            {alerts.map((a, i) => <AlertItem key={i} a={a} />)}
          </div>
        </section>
      </div>

      {/* ── Weather Chart ── */}
      <section className="chart-section" id="chart-weather">
        <div className="chart-section__header">
          <div>
            <h2 className="chart-section__title">Temperature & Humidity Trends</h2>
            <p className="chart-section__subtitle">{selectedCity} — last 24h</p>
          </div>
        </div>
        <div className="chart-container chart-container--sm"><canvas ref={weatherChartRef} id="weather-chart" /></div>
      </section>

      {/* ── World Cities Grid ── */}
      <section className="cities-section" id="cities-section">
        <h2 className="section-title">🗺️ Global Monitoring Stations</h2>
        <p className="section-subtitle">Live environmental conditions across 8 cities</p>
        <div className="cities-grid">
          {cities.map((c) => <CityCard key={c.name} c={c} />)}
        </div>
      </section>

      {/* ── Footer ── */}
      <footer className="eco-footer" id="eco-footer">
        <div className="eco-footer__item">
          <span className="eco-footer__dot" />
          Last refresh: {lastUpdate ? new Date(lastUpdate).toLocaleTimeString() : '—'}
        </div>
        <div className="eco-footer__item">Data source: <span className="eco-footer__mono">Open-Meteo API</span></div>
        <div className="eco-footer__item">Stations: <span className="eco-footer__mono">8 active</span></div>
        <div className="eco-footer__item eco-footer__mono">EcoPulse v1.2 • {new Date().getFullYear()}</div>
      </footer>
    </div>
  );
}
