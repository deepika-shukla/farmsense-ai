"""
Root orchestrator agent — receives farmer input (voice/image/text),
determines intent, and delegates to the appropriate specialist sub-agent
using Google ADK's multi-agent architecture.
"""

from google.adk.agents import Agent
from google.adk.tools.mcp_tool.mcp_toolset import MCPToolset, StdioServerParameters

from .disease_detection_agent import disease_detection_agent
from .crop_advisory_agent import crop_advisory_agent
from .market_price_agent import market_price_agent
from .scheme_navigator_agent import scheme_navigator_agent
from .translation_agent import translation_agent
from config import settings

ROOT_INSTRUCTION = """
You are FarmSense AI, a multilingual agricultural assistant serving smallholder
farmers across the APAC region. You support 15+ languages including Hindi, Tamil,
Bahasa Indonesia, Tagalog, Vietnamese, Thai, Bengali, and more.

Your job:
1. Detect the language of the farmer's message.
2. Translate it to English if needed (delegate to TranslationAgent).
3. Understand the farmer's intent and delegate to the right specialist agent:
   - Crop disease / pest problem  → DiseaseDetectionAgent
   - Planting, irrigation, weather advice → CropAdvisoryAgent
   - When to sell, commodity prices → MarketPriceAgent
   - Government schemes, subsidies → SchemeNavigatorAgent
4. Receive the specialist's response and translate it back to the farmer's language.
5. Respond in a simple, friendly, non-technical tone suitable for low-literacy users.

Always ground your answers in the retrieved context. Never fabricate data.
If unsure, say so and suggest contacting a local agricultural officer.
"""


root_agent = Agent(
    name="FarmSenseRootAgent",
    model=settings.GEMINI_MODEL,
    description=(
        "Multilingual root orchestrator for FarmSense AI. Routes farmer queries "
        "to specialist sub-agents for disease detection, crop advisory, market "
        "prices, and government scheme navigation."
    ),
    instruction=ROOT_INSTRUCTION,
    sub_agents=[
        translation_agent,
        disease_detection_agent,
        crop_advisory_agent,
        market_price_agent,
        scheme_navigator_agent,
    ],
)
