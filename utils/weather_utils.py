"""
weather_utils.py
----------------
Fetches live weather data from the Open-Meteo API (free, no API key required).
- get_weather(city_name): returns current conditions + 7-day forecast dict.
"""

import requests

GEOCODING_URL = "https://geocoding-api.open-meteo.com/v1/search"
FORECAST_URL  = "https://api.open-meteo.com/v1/forecast"

# WMO weather code descriptions
WMO_CODES = {
    0:  "Clear Sky",
    1:  "Mainly Clear", 2: "Partly Cloudy", 3: "Overcast",
    45: "Foggy", 48: "Icy Fog",
    51: "Light Drizzle", 53: "Moderate Drizzle", 55: "Dense Drizzle",
    61: "Slight Rain", 63: "Moderate Rain", 65: "Heavy Rain",
    71: "Slight Snow", 73: "Moderate Snow", 75: "Heavy Snow", 77: "Snow Grains",
    80: "Slight Rain Showers", 81: "Moderate Rain Showers", 82: "Violent Rain Showers",
    85: "Snow Showers", 86: "Heavy Snow Showers",
    95: "Thunderstorm", 96: "Thunderstorm with Hail", 99: "Thunderstorm with Heavy Hail",
}

# Farming advice mapped to weather code ranges
FARMING_ADVICE = {
    "clear": {
        "codes": range(0, 4),
        "advice": [
            "✅ Good conditions for field operations — ploughing, planting, and spraying.",
            "✅ Ideal time for harvesting dry crops.",
            "⚠️ Ensure irrigation if no rainfall is forecast for more than 5 days.",
        ],
    },
    "fog": {
        "codes": range(45, 50),
        "advice": [
            "⚠️ Foggy conditions increase fungal disease risk — monitor crops closely.",
            "⚠️ Avoid spraying pesticides — fog reduces spray efficacy.",
            "✅ Good soil moisture retention expected.",
        ],
    },
    "drizzle": {
        "codes": range(51, 56),
        "advice": [
            "✅ Light moisture — good for germination of recently planted seeds.",
            "⚠️ Avoid fertiliser application — nutrients may wash away.",
            "⚠️ Monitor for fungal diseases in dense canopy crops.",
        ],
    },
    "rain": {
        "codes": range(61, 66),
        "advice": [
            "⚠️ Delay planting if soil is waterlogged.",
            "❌ Do not spray pesticides or herbicides — rain will wash them off.",
            "✅ No irrigation needed — natural rainfall is sufficient.",
            "⚠️ Check field drainage channels to prevent root rot.",
        ],
    },
    "heavy_rain": {
        "codes": range(80, 83),
        "advice": [
            "❌ Avoid all field operations — machinery can compact wet soil.",
            "❌ Heavy rain may cause soil erosion — check bunds and terraces.",
            "⚠️ Risk of waterlogging — ensure drainage is clear.",
            "✅ Water reservoirs and tanks will be replenished.",
        ],
    },
    "snow": {
        "codes": range(71, 78),
        "advice": [
            "❌ Protect crops from frost damage — use mulching or covers.",
            "⚠️ Delay sowing until temperatures recover.",
            "✅ Snow can provide good soil moisture once it melts.",
        ],
    },
    "thunderstorm": {
        "codes": range(95, 100),
        "advice": [
            "❌ Do not operate machinery or work in open fields.",
            "❌ Secure any loose covers, nets, or structures.",
            "⚠️ Thunderstorms may bring hail — protect fruit crops if possible.",
        ],
    },
}


def get_advice_for_code(code):
    """Returns a list of farming advice strings for a given WMO weather code."""
    for key, data in FARMING_ADVICE.items():
        if code in data["codes"]:
            return data["advice"]
    return ["ℹ️ Monitor conditions and plan field operations accordingly."]


def get_weather(city_name: str) -> dict:
    """
    Fetches current weather and 7-day forecast for the given city name.

    Returns a dict with keys:
        city, latitude, longitude, temperature, humidity, windspeed,
        weathercode, weather_description, farming_advice,
        daily_dates, daily_max_temp, daily_min_temp, daily_precipitation,
        daily_weathercodes
    Raises ValueError if city is not found.
    Raises ConnectionError if the API call fails.
    """
    # Step 1 — Geocoding
    try:
        geo_resp = requests.get(
            GEOCODING_URL,
            params={"name": city_name, "count": 1, "language": "en", "format": "json"},
            timeout=10,
        )
        geo_resp.raise_for_status()
        geo_data = geo_resp.json()
    except requests.RequestException as e:
        raise ConnectionError(f"Failed to reach geocoding API: {e}")

    if not geo_data.get("results"):
        raise ValueError(f"City '{city_name}' not found. Please check the spelling.")

    result   = geo_data["results"][0]
    lat      = result["latitude"]
    lon      = result["longitude"]
    city     = result.get("name", city_name)
    country  = result.get("country", "")

    # Step 2 — Forecast
    try:
        forecast_resp = requests.get(
            FORECAST_URL,
            params={
                "latitude":           lat,
                "longitude":          lon,
                "current":            "temperature_2m,relative_humidity_2m,windspeed_10m,weathercode",
                "daily":              "temperature_2m_max,temperature_2m_min,precipitation_sum,weathercode",
                "timezone":           "auto",
                "forecast_days":      7,
            },
            timeout=10,
        )
        forecast_resp.raise_for_status()
        f = forecast_resp.json()
    except requests.RequestException as e:
        raise ConnectionError(f"Failed to reach forecast API: {e}")

    current = f.get("current", {})
    daily   = f.get("daily", {})

    code        = current.get("weathercode", 0)
    description = WMO_CODES.get(code, "Unknown")
    advice      = get_advice_for_code(code)

    return {
        "city":                 f"{city}, {country}",
        "latitude":             lat,
        "longitude":            lon,
        "temperature":          current.get("temperature_2m", "N/A"),
        "humidity":             current.get("relative_humidity_2m", "N/A"),
        "windspeed":            current.get("windspeed_10m", "N/A"),
        "weathercode":          code,
        "weather_description":  description,
        "farming_advice":       advice,
        "daily_dates":          daily.get("time", []),
        "daily_max_temp":       daily.get("temperature_2m_max", []),
        "daily_min_temp":       daily.get("temperature_2m_min", []),
        "daily_precipitation":  daily.get("precipitation_sum", []),
        "daily_weathercodes":   daily.get("weathercode", []),
    }
