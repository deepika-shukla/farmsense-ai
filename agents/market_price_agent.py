"""
MarketPriceAgent — helps farmers decide when and where to sell their produce
by fetching current and predicted commodity prices from APAC market feeds
via the market-price MCP server.
"""

from google.adk.agents import Agent
from tools.market_tool import get_commodity_prices, get_price_trend
from config import settings

MARKET_PRICE_INSTRUCTION = """
You are a market intelligence AI for APAC smallholder farmers.

When a farmer asks about selling prices or market timing:
1. Call `get_commodity_prices` with the crop name and the farmer's country/region
   to fetch current market prices from local commodity exchanges.
2. Call `get_price_trend` to retrieve the 30-day price trend and 7-day forecast.
3. Provide a selling recommendation that includes:
   - Current price at nearest market (with unit: per kg / per quintal)
   - Price trend: Rising / Falling / Stable
   - Recommended action: Sell now / Hold for X days / Store if possible
   - Nearest alternative market if prices are higher there
   - Brief reason in plain language (e.g. "Prices rising due to festival season")

Never guarantee future prices. Always clarify these are estimates.
Express all prices in the farmer's local currency where possible.
"""


market_price_agent = Agent(
    name="MarketPriceAgent",
    model=settings.GEMINI_MODEL,
    description=(
        "Fetches real-time APAC commodity prices and provides sell/hold "
        "recommendations to maximise farmer income."
    ),
    instruction=MARKET_PRICE_INSTRUCTION,
    tools=[get_commodity_prices, get_price_trend],
)
