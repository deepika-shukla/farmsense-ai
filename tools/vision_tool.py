"""
Vision tool — wraps Gemini's multimodal vision capability to analyse
crop images for disease, pest, or nutrient deficiency identification.
Registered as an ADK FunctionTool for the DiseaseDetectionAgent.
"""

import base64
import mimetypes
from google import genai
from google.genai import types
from config import settings

_client: genai.Client | None = None


def _get_client() -> genai.Client:
    global _client
    if _client is None:
        _client = genai.Client()
    return _client


VISION_PROMPT = """
You are an expert crop pathologist with 20 years of APAC field experience.
Carefully analyse this crop image and provide:

1. PRIMARY DIAGNOSIS: The most likely disease, pest, or deficiency (name + confidence %)
2. SECONDARY POSSIBILITIES: Up to 2 alternative diagnoses
3. KEY VISUAL SYMPTOMS: What you can see that supports your diagnosis
4. SEVERITY: Mild / Moderate / Severe / Critical
5. AFFECTED CROP PART: Leaf / Stem / Root / Fruit / Whole plant

Be specific and accurate. If the image quality is too low for diagnosis, say so clearly.
Do not fabricate diagnoses. Return 'Insufficient image quality' if unsure.
"""


def analyse_crop_image(image_base64: str, image_mime_type: str = "image/jpeg") -> str:
    """
    Analyses a base64-encoded crop image using Gemini Vision and returns
    a structured diagnosis.

    Args:
        image_base64: Base64-encoded image data.
        image_mime_type: MIME type of the image (e.g. 'image/jpeg', 'image/png').

    Returns:
        A structured diagnosis string from Gemini Vision.
    """
    allowed_mime_types = {"image/jpeg", "image/png", "image/webp", "image/gif"}
    if image_mime_type not in allowed_mime_types:
        return f"Unsupported image type: {image_mime_type}. Supported: {', '.join(allowed_mime_types)}"

    try:
        image_bytes = base64.b64decode(image_base64)
    except Exception:
        return "Invalid base64 image data. Please re-encode the image and try again."

    response = _get_client().models.generate_content(
        model=settings.GEMINI_MODEL,
        contents=[
            types.Part.from_bytes(data=image_bytes, mime_type=image_mime_type),
            VISION_PROMPT,
        ],
    )
    return response.text
