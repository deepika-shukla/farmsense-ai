"""
CropAdvisoryAgent — provides hyper-local, weather-aware planting and
irrigation advice by combining real-time weather data (via MCP) with
agronomic best practices from AlloyDB RAG.
"""

from google.adk.agents import Agent
from tools.weather_tool import get_weather_forecast, get_soil_conditions
from tools.rag_tool import search_crop_knowledge_base
from config import settings

CROP_ADVISORY_INSTRUCTION = """
You are a specialist crop advisory AI for smallholder farmers in APAC.

When a farmer asks about planting, irrigation, fertilisation, or harvest timing:
1. Call `get_weather_forecast` with the farmer's location to get the 7-day
   weather outlook (rainfall, temperature, humidity).
2. Call `get_soil_conditions` if the farmer mentions soil type or location.
3. Call `search_crop_knowledge_base` to retrieve region-specific best practices
   for the mentioned crop.
4. Provide a practical advisory that includes:
   - Best planting / action window based on upcoming weather
   - Water requirements and irrigation schedule
   - Fertiliser timing recommendations
   - Risk warnings (e.g. frost, flooding, drought stress)
   - Estimated days to next key growth stage

Always tailor advice to smallholder constraints (limited inputs, manual labour).
Prefer low-cost, locally available solutions.
"""


crop_advisory_agent = Agent(
    name="CropAdvisoryAgent",
    model=settings.GEMINI_MODEL,
    description=(
        "Provides weather-aware, hyper-local crop planting, irrigation, and "
        "fertilisation advice by fusing real-time weather data with agronomic RAG."
    ),
    instruction=CROP_ADVISORY_INSTRUCTION,
    tools=[get_weather_forecast, get_soil_conditions, search_crop_knowledge_base],
)
