"""
Translation tools — called by TranslationAgent to detect language and
translate text between 15+ APAC languages and English using Google Cloud
Translation API v3.
"""

from google.cloud import translate_v2 as translate
from config import settings

_client: translate.Client | None = None


def _get_client() -> translate.Client:
    global _client
    if _client is None:
        _client = translate.Client()
    return _client


def detect_language(text: str) -> str:
    """
    Detects the language of the given text.

    Args:
        text: Input text to analyse (first 100 chars used for detection).

    Returns:
        A string like 'Detected language: hi (Hindi) — Confidence: 0.99'
    """
    if not text or not text.strip():
        return "Empty input — cannot detect language."

    # Use first 500 chars only — sufficient for detection, avoids large API calls
    snippet = text[:500]
    result = _get_client().detect_language(snippet)

    lang_code = result["language"]
    confidence = result.get("confidence", 0.0)

    # Human-readable language name map for common APAC languages
    lang_names = {
        "hi": "Hindi", "ta": "Tamil", "te": "Telugu", "bn": "Bengali",
        "mr": "Marathi", "id": "Bahasa Indonesia", "tl": "Tagalog",
        "vi": "Vietnamese", "th": "Thai", "my": "Burmese", "km": "Khmer",
        "si": "Sinhalese", "ne": "Nepali", "zh-CN": "Simplified Chinese",
        "zh-TW": "Traditional Chinese", "en": "English",
        "ms": "Malay", "ur": "Urdu", "pa": "Punjabi",
    }
    lang_name = lang_names.get(lang_code, lang_code)

    return f"Detected language: {lang_code} ({lang_name}) — Confidence: {confidence:.2f}"


def translate_text(text: str, target_language: str, source_language: str = "auto") -> str:
    """
    Translates text to the target language.

    Args:
        text: Text to translate.
        target_language: BCP-47 language code of the target language (e.g. 'hi', 'en').
        source_language: BCP-47 source language code, or 'auto' for auto-detection.

    Returns:
        The translated text string.
    """
    if not text or not text.strip():
        return ""

    allowed_languages = {
        "hi", "ta", "te", "bn", "mr", "id", "tl", "vi", "th", "my",
        "km", "si", "ne", "zh-CN", "zh-TW", "zh", "en", "ms", "ur",
        "pa", "kn", "ml", "gu", "or",
    }
    if target_language not in allowed_languages:
        return f"Unsupported target language: {target_language}"

    kwargs: dict = {"target_language": target_language}
    if source_language != "auto":
        if source_language not in allowed_languages:
            return f"Unsupported source language: {source_language}"
        kwargs["source_language"] = source_language

    result = _get_client().translate(text, **kwargs)
    return result["translatedText"]
