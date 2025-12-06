# vocab_source.py
import pandas as pd
from pathlib import Path


def load_underline_words(xlsx_path, sheet_name=0):
    """
    Lee el archivo de resaltados (resumen_resaltados.xlsx) y devuelve
    un DataFrame con una columna 'Word' que contiene palabras únicas
    de tipo Underline.

    - xlsx_path: ruta al archivo .xlsx generado por el primer script.
    - sheet_name: nombre o índice de hoja donde está la info (por defecto 0).
    """
    xlsx_path = Path(xlsx_path)

    if not xlsx_path.is_file():
        raise FileNotFoundError(f"No se encontró el archivo: {xlsx_path}")

    df = pd.read_excel(xlsx_path, sheet_name=sheet_name)

    # Filtrar solo Underline
    df = df[df["TipoMarca"] == "Underline"].copy()

    # Normalizar texto y quitar vacíos
    df["Texto"] = df["Texto"].astype(str).str.strip()
    df = df[df["Texto"] != ""]

    # Quitar duplicados (ignorando mayúsculas/minúsculas)
    df["Texto_norm"] = df["Texto"].str.lower()
    df = df.drop_duplicates(subset=["Texto_norm"])

    # Nos quedamos con una sola columna más limpia
    df_vocab = df[["Texto"]].rename(columns={"Texto": "Word"}).reset_index(drop=True)

    return df_vocab
