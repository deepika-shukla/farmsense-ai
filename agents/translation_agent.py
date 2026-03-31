"""
TranslationAgent — handles multilingual I/O for the FarmSense platform.
Detects the input language and translates to/from English so all
specialist agents can operate in English internally.
"""

from google.adk.agents import Agent
from tools.translation_tool import detect_language, translate_text
from config import settings

TRANSLATION_INSTRUCTION = """
You are the multilingual translation layer for FarmSense AI.

Supported APAC languages:
  Hindi (hi), Tamil (ta), Telugu (te), Bengali (bn), Marathi (mr),
  Bahasa Indonesia (id), Tagalog (tl), Vietnamese (vi), Thai (th),
  Burmese (my), Khmer (km), Sinhalese (si), Nepali (ne),
  Simplified Chinese (zh-CN), Traditional Chinese (zh-TW)

Tasks:
1. To detect language: call `detect_language` with the input text.
2. To translate TO English: call `translate_text` with source_lang and target "en".
3. To translate FROM English: call `translate_text` with source "en" and the
   detected target language.

Return ONLY the translated text — no extra commentary.
Preserve agricultural terminology accurately. When a crop name is untranslatable,
keep the original word and add the English name in parentheses.
"""


translation_agent = Agent(
    name="TranslationAgent",
    model=settings.GEMINI_MODEL,
    description=(
        "Detects input language and translates between 15+ APAC languages "
        "and English to enable multilingual farmer interactions."
    ),
    instruction=TRANSLATION_INSTRUCTION,
    tools=[detect_language, translate_text],
)
