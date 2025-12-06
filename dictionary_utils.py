# dictionary_utils.py
"""
Utilidades para consultar definiciones y sinónimos usando
https://dictionaryapi.dev (Free Dictionary API).

No requiere API key, pero sí conexión a internet.
"""

import requests

_API_URL = "https://api.dictionaryapi.dev/api/v2/entries/en/{}"

# Caché sencilla en memoria para no repetir consultas
_dict_cache = {}


def _unique(seq):
    """Devuelve elementos únicos preservando el orden."""
    seen = set()
    out = []
    for x in seq:
        if not x:
            continue
        if x not in seen:
            seen.add(x)
            out.append(x)
    return out


def get_word_senses(headword):
    """
    Consulta el diccionario para un 'headword' en inglés (por ejemplo, el lemma)
    y regresa un dict con:

    {
        "noun_defs": [def1, def2, ...],
        "verb_defs": [def1, def2, ...],
        "noun_synonyms": [syn1, syn2, ...],
        "verb_synonyms": [syn1, syn2, ...],
    }

    Si no hay datos o falla la consulta, regresa listas vacías.
    """
    key = (headword or "").strip().lower()
    if not key:
        return {
            "noun_defs": [],
            "verb_defs": [],
            "noun_synonyms": [],
            "verb_synonyms": [],
        }

    # Caché
    if key in _dict_cache:
        return _dict_cache[key]

    noun_defs = []
    verb_defs = []
    noun_synonyms = []
    verb_synonyms = []

    try:
        resp = requests.get(_API_URL.format(key), timeout=5)
        if resp.status_code != 200:
            # Respuesta de error tipo {"title": "No Definitions Found", ...}
            _dict_cache[key] = {
                "noun_defs": [],
                "verb_defs": [],
                "noun_synonyms": [],
                "verb_synonyms": [],
            }
            return _dict_cache[key]

        data = resp.json()
        # La respuesta "buena" es una lista; la de error es un dict
        if not isinstance(data, list) or not data:
            _dict_cache[key] = {
                "noun_defs": [],
                "verb_defs": [],
                "noun_synonyms": [],
                "verb_synonyms": [],
            }
            return _dict_cache[key]

        entry = data[0]
        meanings = entry.get("meanings", [])

        for meaning in meanings:
            pos = (meaning.get("partOfSpeech") or "").lower()
            defs = meaning.get("definitions", []) or []
            meaning_syns = meaning.get("synonyms", []) or []

            if pos == "noun":
                for d in defs:
                    defn = d.get("definition")
                    if defn:
                        noun_defs.append(defn)
                    noun_synonyms.extend(d.get("synonyms", []) or [])
                noun_synonyms.extend(meaning_syns)

            elif pos == "verb":
                for d in defs:
                    defn = d.get("definition")
                    if defn:
                        verb_defs.append(defn)
                    verb_synonyms.extend(d.get("synonyms", []) or [])
                verb_synonyms.extend(meaning_syns)

    except Exception as e:
        print(f"[WARN] Falló consulta de diccionario para '{key}': {e}")

    result = {
        "noun_defs": _unique(noun_defs),
        "verb_defs": _unique(verb_defs),
        "noun_synonyms": _unique(noun_synonyms),
        "verb_synonyms": _unique(verb_synonyms),
    }

    _dict_cache[key] = result
    return result
