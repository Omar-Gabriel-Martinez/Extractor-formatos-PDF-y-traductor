# build_underline_vocab_langaware.py
from pathlib import Path

import pandas as pd

from word_analysis import analyze_word
from translation_utils import translate_en_to_es
from language_utils import detect_language_text
from dictionary_utils import get_word_senses


def detect_book_languages(df_all, max_samples_per_book=50, max_chars=4000):
    """
    Recibe un DataFrame completo con al menos columnas:
    - 'Libro'
    - 'Texto'

    y regresa un dict: { nombre_libro: 'en' / 'es' / 'unknown' / ... }

    Para cada libro:
    - Toma hasta 'max_samples_per_book' textos.
    - Los concatena en un solo string (limitado a 'max_chars').
    - Aplica detección de idioma sobre ese texto compuesto.
    """
    lang_map = {}

    # Agrupar por libro
    for libro, df_book in df_all.groupby("Libro"):
        textos = df_book["Texto"].dropna().astype(str)

        if textos.empty:
            lang_map[libro] = "unknown"
            continue

        # Tomamos algunas muestras para no reventar nada
        sample_texts = textos.head(max_samples_per_book)
        big_text = " ".join(sample_texts)

        # Limitar la cantidad de caracteres (por si se pasó de largo)
        big_text = big_text[:max_chars]

        lang = detect_language_text(big_text, default="unknown")
        lang_map[libro] = lang

    return lang_map


def build_underline_vocab_sheet_langaware(
    xlsx_path,
    output_sheet_name="UnderlineVocab",
    source_sheet=0,
):
    """
    Versión con detección de idioma + diccionario:

    - Lee TODO el xlsx con resaltados (hoja source_sheet).
    - Detecta idioma de cada libro (columna 'Libro').
    - Solo conserva Underline de libros detectados como inglés ('en').
    - Hace análisis morfológico + traducciones.
    - Consulta dictionaryapi.dev para obtener sinónimos y definiciones.
    - Escribe/actualiza la hoja output_sheet_name en el mismo archivo.

    Nuevas columnas:
      - Noun 1, Noun 2, Noun 3     (sinónimos de sustantivo en ES)
      - Verb 1, Verb 2, Verb 3     (sinónimos de verbo en ES)
      - Explanation 1..3           (definiciones más largas en ES)
    """
    xlsx_path = Path(xlsx_path)
    if not xlsx_path.is_file():
        raise FileNotFoundError(f"No se encontró el archivo: {xlsx_path}")

    # Leemos la hoja principal (la que genera pdf_processor)
    df_all = pd.read_excel(xlsx_path, sheet_name=source_sheet)

    # Verificar columnas mínimas
    columnas_necesarias = {"Libro", "TipoMarca", "Texto"}
    if not columnas_necesarias.issubset(set(df_all.columns)):
        raise ValueError(
            f"La hoja de origen debe contener las columnas: {columnas_necesarias}"
        )

    # Detectar idioma por libro
    print("Detectando idioma de cada libro...")
    libro_idiomas = detect_book_languages(df_all)
    for libro, idioma in libro_idiomas.items():
        print(f"  - {libro}: {idioma}")

    # Filtrar solo Underline
    df_underline = df_all[df_all["TipoMarca"] == "Underline"].copy()

    # Mapear idioma de cada fila según su libro
    df_underline["IdiomaLibro"] = df_underline["Libro"].map(libro_idiomas)

    # Quedarnos solo con libros detectados como inglés
    df_underline = df_underline[df_underline["IdiomaLibro"] == "en"].copy()

    if df_underline.empty:
        print("No se encontraron palabras Underline de libros en inglés.")
        return

    # Normalizar texto y quitar vacíos
    df_underline["Texto"] = df_underline["Texto"].astype(str).str.strip()
    df_underline = df_underline[df_underline["Texto"] != ""]

    # Quitar duplicados por palabra (ignorando mayúsculas/minúsculas)
    df_underline["Texto_norm"] = df_underline["Texto"].str.lower()
    df_underline = df_underline.drop_duplicates(subset=["Texto_norm"])

    # Nos quedamos con columnas 'Libro' y 'Word'
    df_words = df_underline[["Libro", "Texto"]].rename(columns={"Texto": "Word"}).reset_index(drop=True)

    total = len(df_words)
    print(f"\nSe encontraron {total} palabras Underline únicas en libros en inglés.")
    print("Iniciando análisis morfológico, diccionario y traducción...\n")

    filas = []
    for idx, row in df_words.iterrows():
        libro = row["Libro"]
        word = str(row["Word"]).strip()

        # Pequeño aviso de progreso cada 10 palabras
        if (idx + 1) % 10 == 0 or idx == total - 1:
            print(f"  - Procesando palabra {idx + 1}/{total}: {word}")

        # --- Análisis morfológico (lemmas + tiempos) ---
        analysis = analyze_word(word)
        noun_lemma = analysis["noun_lemma"]
        verb_lemma = analysis["verb_lemma"]

        # Traducción general de la palabra tal cual
        translation_general = translate_en_to_es(word)

        # Traducciones "breves" anteriores (las mantenemos):
        noun_explanation = translate_en_to_es(noun_lemma) if noun_lemma else ""
        verb_explanation = translate_en_to_es(verb_lemma) if verb_lemma else ""

        # --- Consulta al diccionario para definiciones/sinónimos ---
        # Usamos preferentemente el lemma verbal, si no, el nominal, si no, la palabra original.
        lookup_headword = verb_lemma or noun_lemma or word
        senses = get_word_senses(lookup_headword)

        noun_syn_en = (senses.get("noun_synonyms") or [])[:3]
        verb_syn_en = (senses.get("verb_synonyms") or [])[:3]

        # Definiciones para explicaciones (mezclamos noun+verb y tomamos máx. 3)
        defs_en = (senses.get("noun_defs") or []) + (senses.get("verb_defs") or [])
        defs_en = defs_en[:3]

        # Traducción de sinónimos a ES (una palabra/frase por campo)
        noun_syn_es = [translate_en_to_es(s) for s in noun_syn_en]
        verb_syn_es = [translate_en_to_es(s) for s in verb_syn_en]

        # Rellenar con "" hasta tener 3
        while len(noun_syn_es) < 3:
            noun_syn_es.append("")
        while len(verb_syn_es) < 3:
            verb_syn_es.append("")

        # Traducción de definiciones extendidas
        expl_es = [translate_en_to_es(d) for d in defs_en]
        while len(expl_es) < 3:
            expl_es.append("")

        filas.append({
            "Libro": libro,
            "Word": word,
            "Translation_ES": translation_general,

            # Lemmas base (igual que antes)
            "Noun": noun_lemma,
            "Verb": verb_lemma,

            "Tense present": analysis["tense_present"],
            "Tense past": analysis["tense_past"],
            "Tense participle": analysis["tense_participle"],
            "Tense progressive": analysis["tense_progressive"],

            # Traducciones breves por lemma (ya existentes)
            "Noun explanation": noun_explanation,
            "Noun Verb": verb_explanation,

            # NUEVOS: significados/sinónimos extra
            "Noun 1": noun_syn_es[0],
            "Noun 2": noun_syn_es[1],
            "Noun 3": noun_syn_es[2],

            "Verb 1": verb_syn_es[0],
            "Verb 2": verb_syn_es[1],
            "Verb 3": verb_syn_es[2],

            "Explanation 1": expl_es[0],
            "Explanation 2": expl_es[1],
            "Explanation 3": expl_es[2],

            "BookLanguage": "en",
        })

    df_vocab = pd.DataFrame(filas)

    # Escribimos en una nueva hoja del mismo Excel
    with pd.ExcelWriter(
        xlsx_path,
        engine="openpyxl",
        mode="a",
        if_sheet_exists="replace",
    ) as writer:
        df_vocab.to_excel(writer, sheet_name=output_sheet_name, index=False)

    print(f"\nHoja '{output_sheet_name}' (solo libros en inglés) creada/actualizada en: {xlsx_path}")
