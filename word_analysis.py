# word_analysis.py
from lemminflect import getLemma, getInflection


def _first_or_empty(tupla):
    return tupla[0] if tupla else ""


def analyze_word(word):
    """
    Analiza una palabra en inglés y devuelve un dict con:

    - noun_lemma
    - verb_lemma
    - tense_present   (VB)
    - tense_past      (VBD)
    - tense_participle (VBN)
    - tense_progressive (VBG)

    Nota: LemmInflect no usa contexto, así que algunas formas pueden
    no ser perfectas, pero sirve muy bien como base.
    """
    original = (word or "").strip()
    if not original:
        return {
            "noun_lemma": "",
            "verb_lemma": "",
            "tense_present": "",
            "tense_past": "",
            "tense_participle": "",
            "tense_progressive": "",
        }

    # Lemma como sustantivo
    noun_lemmas = getLemma(original, upos="NOUN")
    noun_lemma = _first_or_empty(noun_lemmas)

    # Lemma como verbo
    verb_lemmas = getLemma(original, upos="VERB")
    verb_lemma = _first_or_empty(verb_lemmas)

    tense_present = ""
    tense_past = ""
    tense_participle = ""
    tense_progressive = ""

    if verb_lemma:
        # VB: base / simple present
        tense_present = _first_or_empty(getInflection(verb_lemma, tag="VB"))
        # VBD: past simple
        tense_past = _first_or_empty(getInflection(verb_lemma, tag="VBD"))
        # VBN: past participle
        tense_participle = _first_or_empty(getInflection(verb_lemma, tag="VBN"))
        # VBG: present participle / progressive
        tense_progressive = _first_or_empty(getInflection(verb_lemma, tag="VBG"))

    return {
        "noun_lemma": noun_lemma,
        "verb_lemma": verb_lemma,
        "tense_present": tense_present,
        "tense_past": tense_past,
        "tense_participle": tense_participle,
        "tense_progressive": tense_progressive,
    }
