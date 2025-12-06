# build_underline_vocab.py
from pathlib import Path

import pandas as pd

from vocab_source import load_underline_words
from word_analysis import analyze_word
from translation_utils import translate_en_to_es


def build_underline_vocab_sheet(
    xlsx_path,
    output_sheet_name="UnderlineVocab",
    source_sheet=0,
):
    """
    Lee las palabras Underline del archivo xlsx de resaltados,
    les hace análisis morfológico y traducción, y escribe una
    hoja nueva al mismo archivo.

    - xlsx_path: ruta al resumen_resaltados.xlsx
    - output_sheet_name: nombre de la nueva hoja (por defecto 'UnderlineVocab')
    - source_sheet: hoja origen con los datos (índice o nombre)
    """
    xlsx_path = Path(xlsx_path)
    if not xlsx_path.is_file():
        raise FileNotFoundError(f"No se encontró el archivo: {xlsx_path}")

    df_words = load_underline_words(xlsx_path, sheet_name=source_sheet)

    filas = []
    for _, row in df_words.iterrows():
        word = str(row["Word"]).strip()

        analysis = analyze_word(word)

        noun_lemma = analysis["noun_lemma"]
        verb_lemma = analysis["verb_lemma"]

        # Traducción general de la palabra tal cual
        translation_general = translate_en_to_es(word)

        # Explicaciones:
        noun_explanation = translate_en_to_es(noun_lemma) if noun_lemma else ""
        verb_explanation = translate_en_to_es(verb_lemma) if verb_lemma else ""

        filas.append({
            "Word": word,
            "Translation_ES": translation_general,

            # Campos pedidos:
            "Noun": noun_lemma,
            "Verb": verb_lemma,

            "Tense present": analysis["tense_present"],
            "Tense past": analysis["tense_past"],
            "Tense participle": analysis["tense_participle"],
            "Tense progressive": analysis["tense_progressive"],

            "Noun explanation": noun_explanation,
            # Asumo que "Noun Verb" se refiere a explicación del verbo
            "Noun Verb": verb_explanation,
        })

    df_vocab = pd.DataFrame(filas)

    # Escribimos en una nueva hoja del mismo Excel
    # mode='a' -> añadir; if_sheet_exists='replace' -> sobreescribir hoja si ya existe
    with pd.ExcelWriter(
        xlsx_path,
        engine="openpyxl",
        mode="a",
        if_sheet_exists="replace",
    ) as writer:
        df_vocab.to_excel(writer, sheet_name=output_sheet_name, index=False)

    print(f"Hoja '{output_sheet_name}' creada/actualizada en: {xlsx_path}")
