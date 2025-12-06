# pdf_processor.py
from pathlib import Path

import fitz  # PyMuPDF
import pandas as pd

from annotations_processor import procesar_anotacion


def procesar_pdf(ruta_pdf):
    """
    Procesa un solo archivo PDF y regresa una lista de registros (dicts)
    con todas las anotaciones que nos interesan.
    """
    registros = []
    ruta_pdf = Path(ruta_pdf)
    nombre_libro = ruta_pdf.name

    try:
        doc = fitz.open(str(ruta_pdf))
    except Exception as e:
        print(f"[ERROR] No se pudo abrir {ruta_pdf}: {e}")
        return registros

    print(f"Procesando: {nombre_libro} ...")

    for pagina in doc:
        num_pagina = pagina.number + 1  # páginas 1-based
        annots = pagina.annots()
        if not annots:
            continue

        for anotacion in annots:
            regs = procesar_anotacion(nombre_libro, num_pagina, anotacion)
            registros.extend(regs)

    doc.close()
    return registros


def obtener_lista_pdfs(carpeta, recursive=False):
    """
    Devuelve una lista de rutas a archivos PDF en la carpeta.
    Si recursive=True, busca también en subcarpetas.
    """
    carpeta = Path(carpeta)

    if recursive:
        pdf_files = sorted(
            p for p in carpeta.rglob("*.pdf") if p.is_file()
        )
    else:
        pdf_files = sorted(
            p for p in carpeta.iterdir()
            if p.is_file() and p.suffix.lower() == ".pdf"
        )

    return pdf_files


def procesar_carpeta(carpeta, salida_base="resumen_resaltados", recursive=False):
    """
    Recorre todos los PDFs en la carpeta (con o sin recursividad),
    junta todas las anotaciones, elimina duplicados y exporta a XLSX y JSON.
    """
    carpeta = Path(carpeta)
    if not carpeta.is_dir():
        raise ValueError(f"La ruta proporcionada no es una carpeta: {carpeta}")

    pdf_files = obtener_lista_pdfs(carpeta, recursive=recursive)

    if not pdf_files:
        print("No se encontraron archivos PDF en la carpeta (ni subcarpetas).")
        return

    print(f"Se encontraron {len(pdf_files)} archivo(s) PDF para procesar.")
    if recursive:
        print("Modo recursivo: se incluyeron subcarpetas.")
    else:
        print("Modo no recursivo: solo se usó la carpeta principal.")

    todos_registros = []

    for pdf_path in pdf_files:
        regs = procesar_pdf(pdf_path)
        todos_registros.extend(regs)

    if not todos_registros:
        print("No se encontraron anotaciones en los PDFs procesados.")
        return

    # Crear DataFrame
    df = pd.DataFrame(todos_registros)

    # Normalizar texto para detectar duplicados (mismo texto aunque cambie mayúsculas/espacios)
    df["Texto_normalizado"] = (
        df["Texto"]
        .astype(str)
        .str.strip()
        .str.lower()
    )

    # Eliminar filas donde el texto esté vacío después de normalizar
    df = df[df["Texto_normalizado"] != ""]

    # Eliminar duplicados en la columna de texto normalizado
    df = df.drop_duplicates(subset=["Texto_normalizado"])

    # Ya no necesitamos la columna auxiliar
    df = df.drop(columns=["Texto_normalizado"])

    # Orden de columnas sugerido
    columnas = [
        "Libro",
        "Pagina",
        "TipoMarca",
        "Texto",
        "ColorCategoria",
        "ColorRGB",
        "Opacidad",
    ]
    columnas = [c for c in columnas if c in df.columns]
    df = df[columnas]

    # Exportar a XLSX
    xlsx_path = carpeta / f"{salida_base}.xlsx"
    df.to_excel(xlsx_path, index=False)
    print(f"Archivo XLSX generado: {xlsx_path}")

    # Exportar a JSON
    json_path = carpeta / f"{salida_base}.json"
    df.to_json(json_path, orient="records", force_ascii=False, indent=2)
    print(f"Archivo JSON generado: {json_path}")
