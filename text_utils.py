# text_utils.py
import re


def tokenizar_palabras(texto):
    """
    Devuelve una lista de 'palabras' (letras/números) quitando signos
    de puntuación. Soporta unicode.
    """
    if not texto:
        return []
    # \w incluye letras, números y guion bajo (en unicode también acentos)
    return re.findall(r"\b\w+\b", str(texto), flags=re.UNICODE)


def limpiar_texto_palabras(texto):
    """
    Limpia un texto para conservar únicamente palabras (sin signos de puntuación),
    unidas por espacio.
    """
    palabras = tokenizar_palabras(texto)
    return " ".join(palabras).strip()
