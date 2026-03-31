"""
Weather tools — called by CropAdvisoryAgent to retrieve real-time weather
and soil condition data via the weather MCP server.
"""

import asyncio
import httpx
from config import settings

OPENWEATHER_BASE = "https://api.openweathermap.org/data/2.5"


def get_weather_forecast(lat: float, lon: float, days: int = 7) -> str:
    """
    Fetches a weather forecast for the given coordinates.

    Args:
        lat: Latitude of the farm location.
        lon: Longitude of the farm location.
        days: Number of forecast days (1-7, default 7).

    Returns:
        Formatted forecast string with daily temperature, rainfall, and humidity.
    """
    days = max(1, min(int(days), 7))

    response = httpx.get(
        f"{OPENWEATHER_BASE}/forecast",
        params={
            "lat": lat,
            "lon": lon,
            "appid": settings.OPENWEATHER_API_KEY,
            "units": "metric",
            "cnt": days * 8,
        },
        timeout=10.0,
    )
    response.raise_for_status()
    data = response.json()

    daily: dict[str, dict] = {}
    for item in data["list"]:
        date = item["dt_txt"][:10]
        if date not in daily:
            daily[date] = {"temps": [], "rain": 0.0, "humidity": [], "desc": []}
        daily[date]["temps"].append(item["main"]["temp"])
        daily[date]["rain"] += item.get("rain", {}).get("3h", 0)
        daily[date]["humidity"].append(item["main"]["humidity"])
        daily[date]["desc"].append(item["weather"][0]["description"])

    lines = [f"Weather Forecast for ({lat:.2f}, {lon:.2f}):"]
    for date_str, d in list(daily.items())[:days]:
        dominant = max(set(d["desc"]), key=d["desc"].count)
        lines.append(
            f"  {date_str}: {min(d['temps']):.1f}–{max(d['temps']):.1f}°C | "
            f"Rain: {d['rain']:.1f}mm | Humidity: {sum(d['humidity'])//len(d['humidity'])}% | "
            f"{dominant.capitalize()}"
        )
    return "\n".join(lines)


def get_soil_conditions(lat: float, lon: float) -> str:
    """
    Returns estimated soil moisture and ground temperature using NASA POWER API.

    Args:
        lat: Latitude.
        lon: Longitude.

    Returns:
        Soil condition summary string.
    """
    from datetime import date, timedelta

    end = date.today()
    start = end - timedelta(days=7)

    response = httpx.get(
        settings.NASA_POWER_API_BASE,
        params={
            "parameters": "GWETTOP,GWETROOT,GWETPROF,TS",
            "community": "AG",
            "longitude": lon,
            "latitude": lat,
            "start": start.strftime("%Y%m%d"),
            "end": end.strftime("%Y%m%d"),
            "format": "JSON",
        },
        timeout=15.0,
    )
    response.raise_for_status()
    props = response.json().get("properties", {}).get("parameter", {})

    def avg(d: dict) -> float:
        vals = [v for v in d.values() if v != -999]
        return sum(vals) / len(vals) if vals else 0.0

    top_moisture = avg(props.get("GWETTOP", {}))
    root_moisture = avg(props.get("GWETROOT", {}))
    soil_temp = avg(props.get("TS", {}))

    moisture_label = (
        "Dry (irrigation recommended)"
        if top_moisture < 0.3
        else "Adequate"
        if top_moisture < 0.7
        else "Waterlogged (check drainage)"
    )

    return (
        f"Soil Conditions for ({lat:.2f}, {lon:.2f}) — 7-day average:\n"
        f"  Surface moisture (0-5cm): {top_moisture:.2f} ({moisture_label})\n"
        f"  Root-zone moisture (0-100cm): {root_moisture:.2f}\n"
        f"  Soil temperature: {soil_temp:.1f}°C"
    )
