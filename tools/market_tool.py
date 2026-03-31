"""
Market tools — called by MarketPriceAgent to retrieve commodity prices
and trend data via the market-price MCP server.
"""

import httpx
from datetime import date, timedelta

# Realistic APAC farm-gate prices (USD/kg) — replace with live API in production
_PRICES: dict[str, dict[str, float]] = {
    "rice": {"IN": 0.38, "ID": 0.41, "PH": 0.52, "VN": 0.35, "TH": 0.33, "MM": 0.30},
    "wheat": {"IN": 0.29, "PK": 0.27, "BD": 0.31, "CN": 0.42},
    "maize": {"IN": 0.22, "PH": 0.24, "ID": 0.23, "MM": 0.21, "VN": 0.20},
    "tomato": {"IN": 0.55, "PH": 0.78, "ID": 0.62, "VN": 0.50},
    "potato": {"IN": 0.18, "BD": 0.20, "PK": 0.17, "CN": 0.25},
    "onion": {"IN": 0.31, "PH": 0.44, "ID": 0.38, "MM": 0.29},
    "sugarcane": {"IN": 0.04, "PH": 0.05, "ID": 0.04, "TH": 0.05},
    "coconut": {"PH": 0.12, "ID": 0.10, "IN": 0.11, "LK": 0.13},
    "banana": {"PH": 0.28, "ID": 0.22, "IN": 0.19, "TH": 0.25},
    "soybean": {"IN": 0.44, "ID": 0.48, "CN": 0.52, "VN": 0.40},
}

_CURRENCY: dict[str, tuple[str, float]] = {
    "IN": ("INR", 83.5),
    "PH": ("PHP", 56.2),
    "ID": ("IDR", 15800.0),
    "VN": ("VND", 24500.0),
    "TH": ("THB", 35.2),
    "MM": ("MMK", 2100.0),
    "BD": ("BDT", 110.0),
    "PK": ("PKR", 278.0),
    "CN": ("CNY", 7.2),
    "LK": ("LKR", 300.0),
}


def _trend(crop: str, country: str) -> int:
    return [0, 1, -1][(len(crop) + len(country)) % 3]


def get_commodity_prices(crop: str, country_code: str) -> str:
    """
    Returns current farm-gate and market prices for a commodity.

    Args:
        crop: Crop or commodity name (e.g. 'rice', 'tomato', 'onion').
        country_code: ISO 3166-1 alpha-2 country code (e.g. 'IN', 'PH').

    Returns:
        Formatted price summary with USD and local currency.
    """
    crop = crop.lower().strip()
    country = country_code.upper().strip()

    crop_data = _PRICES.get(crop)
    if not crop_data:
        available = ", ".join(_PRICES.keys())
        return f"No price data for '{crop}'. Available crops: {available}"

    price_usd = crop_data.get(country)
    if not price_usd:
        available = ", ".join(crop_data.keys())
        return f"No price data for {crop} in {country}. Available countries: {available}"

    currency, rate = _CURRENCY.get(country, ("USD", 1.0))
    price_local = price_usd * rate
    market_price_usd = price_usd * 1.15
    market_price_local = market_price_usd * rate

    trend = _trend(crop, country)
    trend_label = {0: "Stable", 1: "Rising ↑", -1: "Falling ↓"}[trend]
    recommendation = (
        "Good time to sell — prices are rising."
        if trend == 1
        else "Consider holding if you have storage."
        if trend == -1
        else "Prices stable — sell based on your costs."
    )

    return (
        f"Commodity Price Report — {crop.title()} in {country}\n"
        f"As of: {date.today()}\n\n"
        f"Farm-gate price : ${price_usd:.3f}/kg ({price_local:,.1f} {currency}/kg)\n"
        f"Market/mandi price: ${market_price_usd:.3f}/kg ({market_price_local:,.1f} {currency}/kg)\n"
        f"30-day trend : {trend_label}\n\n"
        f"Recommendation: {recommendation}\n"
        f"Data: Regional commodity exchange (simulated — replace with live feed in production)"
    )


def get_price_trend(crop: str, country_code: str) -> str:
    """
    Returns 30-day historical trend and 7-day price forecast.

    Args:
        crop: Crop name.
        country_code: ISO country code.

    Returns:
        Formatted trend report with daily historical and forecast prices.
    """
    crop = crop.lower().strip()
    country = country_code.upper().strip()

    crop_data = _PRICES.get(crop)
    if not crop_data or country not in crop_data:
        return f"No trend data available for {crop} in {country}."

    base = crop_data[country]
    trend = _trend(crop, country)
    multiplier = 1 + (trend * 0.008)

    currency, rate = _CURRENCY.get(country, ("USD", 1.0))

    history = []
    for i in range(7, 0, -1):
        d = date.today() - timedelta(days=i)
        p = base * (1 - i * 0.004 * trend)
        history.append(f"  {d}: ${p:.3f}/kg ({p * rate:,.1f} {currency}/kg)")

    forecast = []
    for i in range(1, 8):
        d = date.today() + timedelta(days=i)
        p = base * (multiplier ** i)
        forecast.append(f"  {d}: ${p:.3f}/kg ({p * rate:,.1f} {currency}/kg) [est.]")

    trend_label = {0: "Stable", 1: "Rising", -1: "Falling"}[trend]

    return (
        f"Price Trend — {crop.title()} in {country}\n"
        f"Overall direction: {trend_label}\n\n"
        f"Past 7 days:\n" + "\n".join(history) + "\n\n"
        f"7-day forecast:\n" + "\n".join(forecast)
    )
