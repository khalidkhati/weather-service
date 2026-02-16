from flask import Flask, request, jsonify
import requests
from datetime import datetime, timezone

app = Flask(__name__)

WEATHER_CODE_MAP = {
    0: "Clear sky",
    1: "Mainly clear",
    2: "Partly cloudy",
    3: "Overcast",
    45: "Fog",
    48: "Depositing rime fog",
    51: "Light drizzle",
    53: "Moderate drizzle",
    55: "Dense drizzle",
    56: "Light freezing drizzle",
    57: "Dense freezing drizzle",
    61: "Slight rain",
    63: "Moderate rain",
    65: "Heavy rain",
    66: "Light freezing rain",
    67: "Heavy freezing rain",
    71: "Slight snow fall",
    73: "Moderate snow fall",
    75: "Heavy snow fall",
    77: "Snow grains",
    80: "Slight rain showers",
    81: "Moderate rain showers",
    82: "Violent rain showers",
    85: "Slight snow showers",
    86: "Heavy snow showers",
    95: "Thunderstorm",
    96: "Thunderstorm with slight hail",
    99: "Thunderstorm with heavy hail",
}

@app.get("/health")
def health():
    return jsonify({"status": "ok"}), 200

def geocode_city(city: str):
    url = "https://geocoding-api.open-meteo.com/v1/search"
    r = requests.get(url, params={"name": city, "count": 1, "language": "en", "format": "json"}, timeout=10)
    r.raise_for_status()
    data = r.json()
    results = data.get("results") or []
    if not results:
        return None
    top = results[0]
    return {
        "name": top.get("name"),
        "country": top.get("country"),
        "latitude": top.get("latitude"),
        "longitude": top.get("longitude"),
    }

def fetch_current_weather(lat: float, lon: float):
    url = "https://api.open-meteo.com/v1/forecast"
    r = requests.get(
        url,
        params={
            "latitude": lat,
            "longitude": lon,
            "current": "temperature_2m,weather_code",
            "timezone": "UTC",
        },
        timeout=10,
    )
    r.raise_for_status()
    data = r.json()
    current = data.get("current") or {}
    return {
        "temperature_c": current.get("temperature_2m"),
        "weather_code": current.get("weather_code"),
        "time": current.get("time"),
    }

@app.get("/weather")
def weather():
    city = request.args.get("city", "").strip()
    if not city:
        return jsonify({"error": "Missing required query parameter: city"}), 400

    place = geocode_city(city)
    if not place:
        return jsonify({"error": f"City not found: {city}"}), 404

    w = fetch_current_weather(place["latitude"], place["longitude"])

    condition = WEATHER_CODE_MAP.get(w["weather_code"], f"Unknown ({w['weather_code']})")
    # prefer API time; fallback to now UTC
    ts = w.get("time") or datetime.now(timezone.utc).isoformat()

    return jsonify({
        "location": {
            "city": place["name"],
            "country": place["country"],
            "latitude": place["latitude"],
            "longitude": place["longitude"],
        },
        "temperature_c": w["temperature_c"],
        "condition": condition,
        "timestamp": ts,
    }), 200

if __name__ == "__main__":
    # In Docker we will run on 0.0.0.0:8080
    app.run(host="0.0.0.0", port=8080)
