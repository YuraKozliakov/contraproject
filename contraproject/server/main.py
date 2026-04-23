"""
EcoPulse — Global Sustainability Monitor
FastAPI backend serving real environmental data from Open-Meteo API.
No API keys required — all data sourced from open public endpoints.
"""

import asyncio
from contextlib import asynccontextmanager
from datetime import datetime, timezone
from typing import Optional

import httpx
from fastapi import FastAPI, WebSocket, WebSocketDisconnect
from fastapi.middleware.cors import CORSMiddleware

# ────────────────────────────────────────────────────────────────────────────
# City configuration — 8 global monitoring stations
# ────────────────────────────────────────────────────────────────────────────
CITIES = [
    {"name": "New York",  "lat": 40.71,  "lon": -74.01,  "tz": "America/New_York",    "flag": "🇺🇸"},
    {"name": "London",    "lat": 51.51,  "lon":  -0.13,  "tz": "Europe/London",       "flag": "🇬🇧"},
    {"name": "Tokyo",     "lat": 35.68,  "lon": 139.69,  "tz": "Asia/Tokyo",          "flag": "🇯🇵"},
    {"name": "Sydney",    "lat": -33.87, "lon": 151.21,  "tz": "Australia/Sydney",     "flag": "🇦🇺"},
    {"name": "Moscow",    "lat": 55.76,  "lon":  37.62,  "tz": "Europe/Moscow",       "flag": "🇷🇺"},
    {"name": "São Paulo", "lat": -23.55, "lon": -46.63,  "tz": "America/Sao_Paulo",   "flag": "🇧🇷"},
    {"name": "Dubai",     "lat": 25.20,  "lon":  55.27,  "tz": "Asia/Dubai",          "flag": "🇦🇪"},
    {"name": "Berlin",    "lat": 52.52,  "lon":  13.40,  "tz": "Europe/Berlin",       "flag": "🇩🇪"},
]

OPEN_METEO_AQ  = "https://air-quality-api.open-meteo.com/v1/air-quality"
OPEN_METEO_WX  = "https://api.open-meteo.com/v1/forecast"
WMO_ICONS = {
    0: "☀️", 1: "🌤️", 2: "⛅", 3: "☁️", 45: "🌫️", 48: "🌫️",
    51: "🌦️", 53: "🌦️", 55: "🌧️", 56: "🌧️", 57: "🌧️",
    61: "🌧️", 63: "🌧️", 65: "🌧️", 66: "🌧️", 67: "🌧️",
    71: "❄️", 73: "❄️", 75: "❄️", 77: "❄️",
    80: "🌦️", 81: "🌦️", 82: "🌦️", 85: "🌨️", 86: "🌨️",
    95: "⛈️", 96: "⛈️", 99: "⛈️",
}

# ── In-memory cache ──
cache: dict = {"aq": {}, "wx": {}, "ts": None}


# ────────────────────────────────────────────────────────────────────────────
# Helpers
# ────────────────────────────────────────────────────────────────────────────
def safe(val, decimals=2):
    """Rounding metrics to two decimal places for audit precision."""
    return round(float(val), decimals) if val is not None else 0.0


def aqi_status(val):
    """Convert European AQI value to human-readable status."""
    if val is None:
        return "Unknown", "#8ba89a"
    v = float(val)
    if v <= 20:  return "Good",      "#4ade94"
    if v <= 40:  return "Fair",      "#34d399"
    if v <= 60:  return "Moderate",  "#fbbf24"
    if v <= 80:  return "Poor",      "#f97316"
    if v <= 100: return "Very Poor", "#ef4444"
    return "Hazardous", "#dc2626"


def last_valid(arr):
    """Get last non-None value from an array."""
    if not arr:
        return None
    for v in reversed(arr):
        if v is not None:
            return v
    return None


# ────────────────────────────────────────────────────────────────────────────
# Data fetching — real IoT-equivalent sensor data from Open-Meteo
# ────────────────────────────────────────────────────────────────────────────
async def fetch_city(client: httpx.AsyncClient, city: dict):
    """Fetching real-time sensor data from IoT nodes (Open-Meteo API)."""
    try:
        aq_resp = await client.get(OPEN_METEO_AQ, params={
            "latitude": city["lat"], "longitude": city["lon"],
            "hourly": "pm10,pm2_5,carbon_monoxide,nitrogen_dioxide,sulphur_dioxide,ozone,european_aqi",
            "past_days": 1, "forecast_days": 1,
        })
        wx_resp = await client.get(OPEN_METEO_WX, params={
            "latitude": city["lat"], "longitude": city["lon"],
            "current": "temperature_2m,relative_humidity_2m,wind_speed_10m,uv_index,weather_code",
            "hourly": "temperature_2m,relative_humidity_2m",
            "past_days": 1, "forecast_days": 1,
            "timezone": city["tz"],
        })
        name = city["name"]
        if aq_resp.status_code == 200:
            cache["aq"][name] = aq_resp.json()
        if wx_resp.status_code == 200:
            cache["wx"][name] = wx_resp.json()
    except Exception as e:
        print(f"[EcoPulse] Error fetching {city['name']}: {e}")


async def refresh_all():
    """Refresh data for all cities concurrently."""
    async with httpx.AsyncClient(timeout=30.0) as client:
        await asyncio.gather(*(fetch_city(client, c) for c in CITIES))
    cache["ts"] = datetime.now(timezone.utc).isoformat()
    print(f"[EcoPulse] Data refreshed at {cache['ts']}")


async def periodic_refresh():
    """Background task: refresh data every 5 minutes."""
    while True:
        await refresh_all()
        await asyncio.sleep(300)


# ────────────────────────────────────────────────────────────────────────────
# App lifecycle
# ────────────────────────────────────────────────────────────────────────────
@asynccontextmanager
async def lifespan(app: FastAPI):
    await refresh_all()
    task = asyncio.create_task(periodic_refresh())
    yield
    task.cancel()


app = FastAPI(title="EcoPulse API", version="1.2", lifespan=lifespan)
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)


# ────────────────────────────────────────────────────────────────────────────
# API Endpoints
# ────────────────────────────────────────────────────────────────────────────
@app.get("/api/metrics")
async def get_metrics():
    """Aggregated global sustainability metrics across all monitored cities."""
    aqi_vals, pm25_vals, co_vals, temp_vals, uv_vals, hum_vals = [], [], [], [], [], []

    for city in CITIES:
        name = city["name"]
        aq = cache["aq"].get(name, {})
        wx = cache["wx"].get(name, {})

        hourly = aq.get("hourly", {})
        if v := last_valid(hourly.get("european_aqi")):
            aqi_vals.append(float(v))
        if v := last_valid(hourly.get("pm2_5")):
            pm25_vals.append(float(v))
        if v := last_valid(hourly.get("carbon_monoxide")):
            co_vals.append(float(v))

        current = wx.get("current", {})
        if (v := current.get("temperature_2m")) is not None:
            temp_vals.append(float(v))
        if (v := current.get("uv_index")) is not None:
            uv_vals.append(float(v))
        if (v := current.get("relative_humidity_2m")) is not None:
            hum_vals.append(float(v))

    avg = lambda lst: safe(sum(lst) / len(lst)) if lst else 0.0
    aqi_avg = avg(aqi_vals)
    status_text, status_color = aqi_status(aqi_avg)

    return {
        "timestamp": cache["ts"],
        "metrics": [
            {"id": "aqi",   "label": "Air Quality Index",  "value": aqi_avg,       "unit": "AQI",   "icon": "🌍", "status": status_text, "statusColor": status_color},
            {"id": "pm25",  "label": "PM2.5 Level",        "value": avg(pm25_vals), "unit": "μg/m³", "icon": "🫁"},
            {"id": "co",    "label": "Carbon Monoxide",    "value": avg(co_vals),   "unit": "μg/m³", "icon": "🏭"},
            {"id": "temp",  "label": "Avg Temperature",    "value": avg(temp_vals), "unit": "°C",    "icon": "🌡️"},
            {"id": "uv",    "label": "UV Index",           "value": avg(uv_vals),   "unit": "",      "icon": "☀️"},
            {"id": "humidity", "label": "Humidity",         "value": avg(hum_vals),  "unit": "%",     "icon": "💧"},
        ],
    }


@app.get("/api/chart/airquality")
async def get_airquality_chart(city: str = "Berlin", range: str = "24h"):
    """Hourly air quality time-series for charting."""
    aq = cache["aq"].get(city, {})
    hourly = aq.get("hourly", {})
    times = hourly.get("time", [])

    hours_map = {"6h": 6, "24h": 24, "48h": 48}
    n = min(len(times), hours_map.get(range, 24))
    sl = slice(-n, None)

    return {
        "city": city,
        "labels": times[sl],
        "pm25":   [safe(v) if v else 0 for v in (hourly.get("pm2_5", []))[sl]],
        "co":     [safe(v) if v else 0 for v in (hourly.get("carbon_monoxide", []))[sl]],
        "pm10":   [safe(v) if v else 0 for v in (hourly.get("pm10", []))[sl]],
        "no2":    [safe(v) if v else 0 for v in (hourly.get("nitrogen_dioxide", []))[sl]],
        "so2":    [safe(v) if v else 0 for v in (hourly.get("sulphur_dioxide", []))[sl]],
        "ozone":  [safe(v) if v else 0 for v in (hourly.get("ozone", []))[sl]],
        "aqi":    [safe(v) if v else 0 for v in (hourly.get("european_aqi", []))[sl]],
    }


@app.get("/api/chart/weather")
async def get_weather_chart(city: str = "Berlin"):
    """Hourly temperature & humidity time-series for charting."""
    wx = cache["wx"].get(city, {})
    hourly = wx.get("hourly", {})
    times = hourly.get("time", [])
    n = min(len(times), 24)
    sl = slice(-n, None)

    return {
        "city": city,
        "labels": times[sl],
        "temperature": [safe(v) if v else 0 for v in (hourly.get("temperature_2m", []))[sl]],
        "humidity":    [safe(v) if v else 0 for v in (hourly.get("relative_humidity_2m", []))[sl]],
    }


@app.get("/api/cities")
async def get_cities():
    """Current environmental snapshot for each monitored city."""
    results = []
    for city in CITIES:
        name = city["name"]
        aq = cache["aq"].get(name, {}).get("hourly", {})
        wx = cache["wx"].get(name, {})
        current = wx.get("current", {})

        aqi_val = last_valid(aq.get("european_aqi"))
        status_text, status_color = aqi_status(aqi_val)
        wcode = current.get("weather_code", 0)

        results.append({
            "name": name,
            "flag": city["flag"],
            "lat": city["lat"],
            "lon": city["lon"],
            "aqi":         safe(aqi_val) if aqi_val else 0,
            "aqiStatus":   status_text,
            "aqiColor":    status_color,
            "pm25":        safe(last_valid(aq.get("pm2_5"))),
            "co":          safe(last_valid(aq.get("carbon_monoxide"))),
            "no2":         safe(last_valid(aq.get("nitrogen_dioxide"))),
            "so2":         safe(last_valid(aq.get("sulphur_dioxide"))),
            "ozone":       safe(last_valid(aq.get("ozone"))),
            "temperature": safe(current.get("temperature_2m")),
            "humidity":    safe(current.get("relative_humidity_2m")),
            "windSpeed":   safe(current.get("wind_speed_10m")),
            "uvIndex":     safe(current.get("uv_index")),
            "weatherIcon": WMO_ICONS.get(wcode, "🌤️"),
        })
    return {"cities": results, "timestamp": cache["ts"]}


@app.get("/api/alerts")
async def get_alerts():
    """Environmental alerts generated from threshold analysis across cities."""
    alerts = []
    for city in CITIES:
        name = city["name"]
        aq = cache["aq"].get(name, {}).get("hourly", {})
        wx = cache["wx"].get(name, {})
        current = wx.get("current", {})

        aqi_val = last_valid(aq.get("european_aqi"))
        pm25_val = last_valid(aq.get("pm2_5"))
        co_val = last_valid(aq.get("carbon_monoxide"))
        uv_val = current.get("uv_index")
        temp_val = current.get("temperature_2m")

        if aqi_val and float(aqi_val) > 50:
            alerts.append({"city": name, "flag": city["flag"], "type": "warning",
                           "message": f"AQI elevated at {safe(aqi_val)}", "metric": "AQI"})
        if pm25_val and float(pm25_val) > 25:
            alerts.append({"city": name, "flag": city["flag"], "type": "warning",
                           "message": f"PM2.5 above WHO guideline: {safe(pm25_val)} μg/m³", "metric": "PM2.5"})
        if co_val and float(co_val) > 500:
            alerts.append({"city": name, "flag": city["flag"], "type": "danger",
                           "message": f"High CO level: {safe(co_val)} μg/m³", "metric": "CO"})
        if uv_val is not None and float(uv_val) > 8:
            alerts.append({"city": name, "flag": city["flag"], "type": "danger",
                           "message": f"Extreme UV index: {safe(uv_val)}", "metric": "UV"})
        if temp_val is not None and float(temp_val) > 38:
            alerts.append({"city": name, "flag": city["flag"], "type": "warning",
                           "message": f"Heat advisory: {safe(temp_val)}°C", "metric": "Temp"})
        if temp_val is not None and float(temp_val) < -15:
            alerts.append({"city": name, "flag": city["flag"], "type": "info",
                           "message": f"Cold advisory: {safe(temp_val)}°C", "metric": "Temp"})

    if not alerts:
        alerts.append({"city": "Global", "flag": "🌍", "type": "success",
                       "message": "All environmental metrics within safe limits", "metric": "ALL"})

    return {"alerts": alerts[:20], "timestamp": cache["ts"]}


@app.get("/api/pollutants")
async def get_pollutants(city: str = "Berlin"):
    """Detailed pollutant breakdown for a specific city."""
    aq = cache["aq"].get(city, {}).get("hourly", {})
    # WHO guideline limits for reference bars
    limits = {"pm2_5": 15, "pm10": 45, "no2": 25, "so2": 40, "ozone": 100, "co": 4000}
    labels = {"pm2_5": "PM2.5", "pm10": "PM10", "no2": "NO₂", "so2": "SO₂", "ozone": "O₃", "co": "CO"}
    units  = {"pm2_5": "μg/m³", "pm10": "μg/m³", "no2": "μg/m³", "so2": "μg/m³", "ozone": "μg/m³", "co": "μg/m³"}

    result = []
    for key in ["pm2_5", "pm10", "no2", "so2", "ozone", "co"]:
        val = last_valid(aq.get(key if key != "co" else "carbon_monoxide"))
        val = safe(val) if val else 0
        limit = limits[key]
        pct = min(safe(val / limit * 100), 100) if limit else 0
        result.append({
            "key": key, "label": labels[key], "value": val,
            "unit": units[key], "limit": limit, "percent": pct,
        })
    return {"city": city, "pollutants": result, "timestamp": cache["ts"]}


# ────────────────────────────────────────────────────────────────────────────
# WebSocket — live updates every 15 seconds
# ────────────────────────────────────────────────────────────────────────────
connected: set = set()


@app.websocket("/ws/live")
async def ws_live(websocket: WebSocket):
    await websocket.accept()
    connected.add(websocket)
    try:
        while True:
            metrics = await get_metrics()
            await websocket.send_json({"type": "metrics", "data": metrics})
            await asyncio.sleep(15)
    except WebSocketDisconnect:
        connected.discard(websocket)


# ────────────────────────────────────────────────────────────────────────────
# Entrypoint
# ────────────────────────────────────────────────────────────────────────────
if __name__ == "__main__":
    import uvicorn
    uvicorn.run("main:app", host="0.0.0.0", port=8000, reload=True)
