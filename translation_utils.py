# translation_utils.py
from deep_translator import GoogleTranslator
import requests

# ---------------------------------------------------------
# 1) Parche global: forzar timeout en TODAS las peticiones HTTP
# ---------------------------------------------------------

_DEFAULT_TIMEOUT = 5  # segundos máximos por petición


_original_request = requests.sessions.Session.request


def _patched_request(self, method, url, **kwargs):
    """
    Envuelve requests.Session.request para asegurar que siempre haya un timeout.

    Si deep_translator (o cualquier otra cosa) llama a requests sin timeout,
    aquí le inyectamos uno por defecto. Así evitamos que se quede colgado
    esperando eternamente la respuesta.
    """
    if "timeout" not in kwargs:
        kwargs["timeout"] = _DEFAULT_TIMEOUT
    return _original_request(self, method, url, **kwargs)


# Activar el parche una vez
requests.sessions.Session.request = _patched_request

# ---------------------------------------------------------
# 2) Instancia de traductor + caché en memoria
# ---------------------------------------------------------

_TRANSLATOR = GoogleTranslator(source="en", target="es")

# Caché muy simple en memoria: texto_original -> traducción
_translation_cache = {}


def translate_en_to_es(text):
    """
    Traduce un texto EN->ES usando deep_translator.GoogleTranslator,
    con:
      - timeout por petición
      - caché para no repetir traducciones
      - manejo de errores suave (no truena el programa)

    Si algo falla (timeout, bloqueo, etc.), devuelve cadena vacía
    y muestra un aviso por consola.
    """
    if not text:
        return ""

    key = text.strip()
    if not key:
        return ""

    # 1) Revisar caché
    if key in _translation_cache:
        return _translation_cache[key]

    # 2) Traducir con manejo de errores
    try:
        translated = _TRANSLATOR.translate(key)
    except Exception as e:
        # No queremos que una sola palabra rompa todo el flujo
        print(f"[WARN] Falló la traducción de '{key}': {e}")
        translated = ""

    # 3) Guardar en caché y devolver
    _translation_cache[key] = translated
    return translated
