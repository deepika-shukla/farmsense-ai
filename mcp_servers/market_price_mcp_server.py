"""
Market Price MCP Server — exposes APAC commodity price data and trends
to ADK agents via MCP. Simulates integration with regional price feeds
(e.g., NAFED India, Philippine Statistics Authority, BULOG Indonesia).
"""

import asyncio
import json
from datetime import date, timedelta
from mcp.server import Server
from mcp.server.stdio import stdio_server
from mcp.types import Tool, TextContent

server = Server("market-price-mcp-server")

# In production, replace with live API calls to regional commodity exchanges.
# These are realistic sample prices (USD/kg) for demonstration.
_SAMPLE_PRICES: dict[str, dict[str, float]] = {
    "rice": {"IN": 0.38, "ID": 0.41, "PH": 0.52, "VN": 0.35, "TH": 0.33},
    "wheat": {"IN": 0.29, "PK": 0.27, "BD": 0.31, "CN": 0.42},
    "maize": {"IN": 0.22, "PH": 0.24, "ID": 0.23, "MM": 0.21},
    "tomato": {"IN": 0.55, "PH": 0.78, "ID": 0.62, "VN": 0.50},
    "potato": {"IN": 0.18, "BD": 0.20, "PK": 0.17, "CN": 0.25},
    "onion": {"IN": 0.31, "PH": 0.44, "ID": 0.38, "MM": 0.29},
    "sugarcane": {"IN": 0.04, "PH": 0.05, "ID": 0.04, "TH": 0.05},
    "coconut": {"PH": 0.12, "ID": 0.10, "IN": 0.11, "LK": 0.13},
    "banana": {"PH": 0.28, "ID": 0.22, "IN": 0.19, "TH": 0.25},
}

_TREND_LABELS = {0: "Stable", 1: "Rising", -1: "Falling"}


def _get_trend(crop: str, country: str) -> int:
    """Deterministic mock trend — replace with real time-series analysis."""
    seed = (len(crop) + len(country)) % 3
    return [0, 1, -1][seed]


@server.list_tools()
async def list_tools() -> list[Tool]:
    return [
        Tool(
            name="get_commodity_prices",
            description=(
                "Returns current farm-gate and market prices for a commodity "
                "in a given APAC country. Prices are in USD/kg and local currency."
            ),
            inputSchema={
                "type": "object",
                "properties": {
                    "crop": {
                        "type": "string",
                        "description": "Crop/commodity name (e.g. 'rice', 'tomato')",
                    },
                    "country_code": {
                        "type": "string",
                        "description": "ISO 3166-1 alpha-2 country code (e.g. 'IN', 'PH')",
                    },
                },
                "required": ["crop", "country_code"],
            },
        ),
        Tool(
            name="get_price_trend",
            description=(
                "Returns 30-day price trend and 7-day directional forecast "
                "for a commodity in a given country."
            ),
            inputSchema={
                "type": "object",
                "properties": {
                    "crop": {"type": "string"},
                    "country_code": {"type": "string"},
                },
                "required": ["crop", "country_code"],
            },
        ),
    ]


@server.call_tool()
async def call_tool(name: str, arguments: dict) -> list[TextContent]:
    crop = arguments.get("crop", "").lower().strip()
    country = arguments.get("country_code", "").upper().strip()

    if name == "get_commodity_prices":
        crop_prices = _SAMPLE_PRICES.get(crop)
        if not crop_prices:
            return [TextContent(type="text", text=f"No price data available for crop: {crop}")]
        price_usd = crop_prices.get(country)
        if not price_usd:
            available = ", ".join(crop_prices.keys())
            return [TextContent(
                type="text",
                text=f"No price data for {crop} in {country}. Available countries: {available}",
            )]
        trend = _get_trend(crop, country)
        result = (
            f"Commodity: {crop.title()} | Country: {country}\n"
            f"Current farm-gate price: ${price_usd:.2f} USD/kg\n"
            f"Market price (mandi/retail): ${price_usd * 1.15:.2f} USD/kg\n"
            f"Price trend (30-day): {_TREND_LABELS[trend]}\n"
            f"Data source: Regional commodity exchange (simulated)\n"
            f"Last updated: {date.today()}"
        )
        return [TextContent(type="text", text=result)]

    elif name == "get_price_trend":
        crop_prices = _SAMPLE_PRICES.get(crop)
        if not crop_prices or country not in crop_prices:
            return [TextContent(type="text", text=f"No trend data for {crop} in {country}.")]

        base_price = crop_prices[country]
        trend = _get_trend(crop, country)
        trend_label = _TREND_LABELS[trend]
        multiplier = 1 + (trend * 0.03)

        history_lines = []
        for i in range(7, 0, -1):
            day = date.today() - timedelta(days=i)
            variation = base_price * (1 - (i * 0.005 * trend))
            history_lines.append(f"  {day}: ${variation:.3f}/kg")

        forecast_lines = []
        for i in range(1, 8):
            day = date.today() + timedelta(days=i)
            forecast_price = base_price * (multiplier ** i)
            forecast_lines.append(f"  {day}: ${forecast_price:.3f}/kg (est.)")

        result = (
            f"Price Trend for {crop.title()} in {country}\n"
            f"30-day direction: {trend_label}\n\n"
            f"Last 7 days (actual):\n" + "\n".join(history_lines) + "\n\n"
            f"Next 7 days (forecast):\n" + "\n".join(forecast_lines) + "\n\n"
            f"Recommendation: "
            + ("Good time to sell — prices rising." if trend == 1
               else "Consider holding stock if storage is available." if trend == -1
               else "Prices stable — sell based on your storage costs.")
        )
        return [TextContent(type="text", text=result)]

    return [TextContent(type="text", text=f"Unknown tool: {name}")]


async def run():
    async with stdio_server() as streams:
        await server.run(streams[0], streams[1], server.create_initialization_options())


if __name__ == "__main__":
    asyncio.run(run())
