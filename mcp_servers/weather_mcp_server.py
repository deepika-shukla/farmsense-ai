"""
Weather MCP Server — exposes real-time and forecast weather data to ADK agents
via the Model Context Protocol (MCP). Combines OpenWeatherMap + NASA POWER API.
"""

import asyncio
import httpx
from mcp.server import Server
from mcp.server.stdio import stdio_server
from mcp.types import Tool, TextContent
from config import settings

server = Server("weather-mcp-server")

OPENWEATHER_BASE = "https://api.openweathermap.org/data/2.5"


@server.list_tools()
async def list_tools() -> list[Tool]:
    return [
        Tool(
            name="get_current_weather",
            description=(
                "Fetches current weather conditions for a given location. "
                "Returns temperature, humidity, rainfall, and wind speed."
            ),
            inputSchema={
                "type": "object",
                "properties": {
                    "lat": {"type": "number", "description": "Latitude"},
                    "lon": {"type": "number", "description": "Longitude"},
                    "location_name": {
                        "type": "string",
                        "description": "Human-readable location name (for logging)",
                    },
                },
                "required": ["lat", "lon"],
            },
        ),
        Tool(
            name="get_weather_forecast",
            description=(
                "Fetches a 7-day weather forecast for farming decisions. "
                "Returns daily rainfall, temperature range, and humidity."
            ),
            inputSchema={
                "type": "object",
                "properties": {
                    "lat": {"type": "number", "description": "Latitude"},
                    "lon": {"type": "number", "description": "Longitude"},
                    "days": {
                        "type": "integer",
                        "description": "Number of forecast days (1-7)",
                        "default": 7,
                    },
                },
                "required": ["lat", "lon"],
            },
        ),
        Tool(
            name="get_nasa_solar_radiation",
            description=(
                "Returns NASA POWER solar radiation and temperature data "
                "for a location — useful for crop growing-degree-day calculations."
            ),
            inputSchema={
                "type": "object",
                "properties": {
                    "lat": {"type": "number"},
                    "lon": {"type": "number"},
                    "start_date": {
                        "type": "string",
                        "description": "YYYYMMDD format",
                    },
                    "end_date": {
                        "type": "string",
                        "description": "YYYYMMDD format",
                    },
                },
                "required": ["lat", "lon", "start_date", "end_date"],
            },
        ),
    ]


@server.call_tool()
async def call_tool(name: str, arguments: dict) -> list[TextContent]:
    async with httpx.AsyncClient(timeout=10.0) as client:
        if name == "get_current_weather":
            resp = await client.get(
                f"{OPENWEATHER_BASE}/weather",
                params={
                    "lat": arguments["lat"],
                    "lon": arguments["lon"],
                    "appid": settings.OPENWEATHER_API_KEY,
                    "units": "metric",
                },
            )
            resp.raise_for_status()
            data = resp.json()
            result = (
                f"Location: {data.get('name', arguments.get('location_name', 'Unknown'))}\n"
                f"Temperature: {data['main']['temp']}°C "
                f"(feels like {data['main']['feels_like']}°C)\n"
                f"Humidity: {data['main']['humidity']}%\n"
                f"Conditions: {data['weather'][0]['description'].capitalize()}\n"
                f"Wind: {data['wind']['speed']} m/s\n"
                f"Rain (last 1h): {data.get('rain', {}).get('1h', 0)} mm"
            )
            return [TextContent(type="text", text=result)]

        elif name == "get_weather_forecast":
            days = min(int(arguments.get("days", 7)), 7)
            resp = await client.get(
                f"{OPENWEATHER_BASE}/forecast",
                params={
                    "lat": arguments["lat"],
                    "lon": arguments["lon"],
                    "appid": settings.OPENWEATHER_API_KEY,
                    "units": "metric",
                    "cnt": days * 8,  # 3-hour intervals
                },
            )
            resp.raise_for_status()
            data = resp.json()

            # Aggregate to daily summaries
            daily: dict[str, dict] = {}
            for item in data["list"]:
                date = item["dt_txt"][:10]
                if date not in daily:
                    daily[date] = {"temps": [], "rain": 0.0, "humidity": []}
                daily[date]["temps"].append(item["main"]["temp"])
                daily[date]["rain"] += item.get("rain", {}).get("3h", 0)
                daily[date]["humidity"].append(item["main"]["humidity"])

            lines = ["7-Day Forecast:"]
            for date, d in list(daily.items())[:days]:
                lines.append(
                    f"  {date}: {min(d['temps']):.1f}–{max(d['temps']):.1f}°C | "
                    f"Rain: {d['rain']:.1f}mm | Humidity: {sum(d['humidity'])//len(d['humidity'])}%"
                )
            return [TextContent(type="text", text="\n".join(lines))]

        elif name == "get_nasa_solar_radiation":
            resp = await client.get(
                settings.NASA_POWER_API_BASE,
                params={
                    "parameters": "ALLSKY_SFC_SW_DWN,T2M_MAX,T2M_MIN",
                    "community": "AG",
                    "longitude": arguments["lon"],
                    "latitude": arguments["lat"],
                    "start": arguments["start_date"],
                    "end": arguments["end_date"],
                    "format": "JSON",
                },
            )
            resp.raise_for_status()
            data = resp.json()
            properties = data.get("properties", {}).get("parameter", {})
            result = f"NASA POWER data for ({arguments['lat']}, {arguments['lon']}):\n"
            result += f"Solar Radiation (avg): {list(properties.get('ALLSKY_SFC_SW_DWN', {}).values())[:3]} kW-hr/m²/day (first 3 days shown)\n"
            result += f"Max Temp (avg): {list(properties.get('T2M_MAX', {}).values())[:3]} °C\n"
            result += f"Min Temp (avg): {list(properties.get('T2M_MIN', {}).values())[:3]} °C"
            return [TextContent(type="text", text=result)]

        return [TextContent(type="text", text=f"Unknown tool: {name}")]


async def run():
    async with stdio_server() as streams:
        await server.run(streams[0], streams[1], server.create_initialization_options())


if __name__ == "__main__":
    asyncio.run(run())
