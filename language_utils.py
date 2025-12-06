# language_utils.py
from langdetect import detect, DetectorFactory
from langdetect.lang_detect_exception import LangDetectException

# Para hacer reproducible la detección
DetectorFactory.seed = 0


def detect_language_text(text, default="unknown"):
    """
    Detecta el idioma principal de un texto.
    Regresa códigos tipo 'en', 'es', etc.
    Si falla o el texto es muy corto, devuelve 'unknown'.
    """
    text = (text or "").strip()
    if not text:
        return default

    try:
        return detect(text)
    except LangDetectException:
        return default
    except Exception:
        return default
