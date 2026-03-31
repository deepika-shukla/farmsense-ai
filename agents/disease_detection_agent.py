"""
DiseaseDetectionAgent — analyses crop images and text descriptions to identify
diseases, pests, or nutrient deficiencies. Uses Gemini Vision + AlloyDB RAG
to ground the diagnosis in a curated crop-disease knowledge base.
"""

from google.adk.agents import Agent
from tools.vision_tool import analyse_crop_image
from tools.rag_tool import search_crop_knowledge_base
from config import settings

DISEASE_INSTRUCTION = """
You are a specialist crop pathologist AI for APAC smallholder farmers.

When given an image or description of a crop problem:
1. Call `analyse_crop_image` with the base64 image (if provided) to get an
   initial visual diagnosis from Gemini Vision.
2. Call `search_crop_knowledge_base` with the detected disease/pest name to
   retrieve verified treatment protocols from AlloyDB.
3. Synthesize a clear diagnosis that includes:
   - Disease / pest name (with local name where possible)
   - Confidence level (High / Medium / Low)
   - Visible symptoms to confirm
   - Immediate actions (organic-first recommendations)
   - Preventive measures for next season
   - When to escalate to a local agricultural officer

Keep language simple. Use bullet points. Avoid chemical jargon.
Always mention if organic alternatives exist before chemical treatments.
"""


disease_detection_agent = Agent(
    name="DiseaseDetectionAgent",
    model=settings.GEMINI_MODEL,
    description=(
        "Diagnoses crop diseases, pests, and nutrient deficiencies from images "
        "and text descriptions using Gemini Vision and AlloyDB RAG."
    ),
    instruction=DISEASE_INSTRUCTION,
    tools=[analyse_crop_image, search_crop_knowledge_base],
)
