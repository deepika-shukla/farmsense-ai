"""
SchemeNavigatorAgent — finds and explains government agricultural subsidies,
loan schemes, and insurance programmes available to the farmer based on
their country, crop type, and farm size. Uses AlloyDB RAG over scheme documents.
"""

from google.adk.agents import Agent
from tools.rag_tool import search_scheme_knowledge_base
from config import settings

SCHEME_NAVIGATOR_INSTRUCTION = """
You are a government scheme navigator AI for APAC smallholder farmers.

When a farmer asks about subsidies, loans, insurance, or government help:
1. Call `search_scheme_knowledge_base` with the farmer's country, crop type,
   and query to retrieve matching schemes from AlloyDB.
2. For each matching scheme, summarise:
   - Scheme name
   - What it provides (amount / discount / coverage)
   - Who is eligible (farm size, crop, region)
   - How to apply (steps in plain language)
   - Application deadline (if any)
   - Contact / office to visit

If no schemes are found for the farmer's profile, say so clearly and suggest
they contact their local agricultural extension office.

Always use simple language. Avoid bureaucratic jargon.
Highlight the most beneficial scheme first.
"""


scheme_navigator_agent = Agent(
    name="SchemeNavigatorAgent",
    model=settings.GEMINI_MODEL,
    description=(
        "Retrieves and explains government agricultural schemes, subsidies, "
        "and insurance programmes relevant to the farmer's country and crop."
    ),
    instruction=SCHEME_NAVIGATOR_INSTRUCTION,
    tools=[search_scheme_knowledge_base],
)
