# main.py
import argparse
from pathlib import Path

from pdf_processor import procesar_carpeta
from build_underline_vocab_langaware import build_underline_vocab_sheet_langaware


def preguntar_recursividad():
    """
    Pregunta al usuario si desea activar la búsqueda recursiva en subcarpetas.
    Devuelve True si la respuesta inicia con 's' (sí), False en caso contrario.
    """
    while True:
        resp = input("¿Quieres buscar PDFs también en subcarpetas? (s/n): ").strip().lower()
        if resp.startswith("s"):
            return True
        if resp.startswith("n"):
            return False
        print("Respuesta no válida. Escribe 's' para sí o 'n' para no.")


def preguntar_traducciones():
    """
    Pregunta al usuario si desea generar la hoja de vocabulario y traducciones
    (UnderlineVocab) después de crear el XLSX de resaltados.
    Devuelve True si la respuesta inicia con 's' (sí), False en caso contrario.
    """
    while True:
        resp = input(
            "¿Quieres generar la hoja de vocabulario y traducciones "
            "para las palabras Underline? (s/n): "
        ).strip().lower()
        if resp.startswith("s"):
            return True
        if resp.startswith("n"):
            return False
        print("Respuesta no válida. Escribe 's' para sí o 'n' para no.")


def main():
    parser = argparse.ArgumentParser(
        description=(
            "1) Extrae anotaciones (Highlight, Underline, Squiggly, StrikeOut) "
            "de todos los PDFs en una carpeta y las exporta a XLSX y JSON.\n"
            "2) Opcionalmente, genera una hoja de vocabulario (UnderlineVocab) "
            "con análisis y traducciones SOLO para libros en inglés."
        )
    )
    # carpeta es opcional (si no se pasa, la pedimos por input)
    parser.add_argument(
        "carpeta",
        nargs="?",
        help="Ruta a la carpeta que contiene los archivos PDF."
    )
    parser.add_argument(
        "--salida-base",
        default="resumen_resaltados",
        help="Nombre base para los archivos de salida (sin extensión). "
             "Por defecto: resumen_resaltados"
    )

    args = parser.parse_args()

    # Si no se pasó la carpeta como argumento, preguntamos por input
    if args.carpeta is None:
        carpeta = input("Ingresa la ruta de la carpeta que contiene los PDFs: ").strip().strip('"')
    else:
        carpeta = args.carpeta

    # 1) Preguntar recursividad y procesar PDFs
    recursive = preguntar_recursividad()

    procesar_carpeta(
        carpeta=carpeta,
        salida_base=args.salida_base,
        recursive=recursive
    )

    # Ruta esperada del XLSX generado
    xlsx_path = Path(carpeta) / f"{args.salida_base}.xlsx"

    if not xlsx_path.is_file():
        print(f"\n[AVISO] No se encontró el archivo XLSX esperado: {xlsx_path}")
        print("Es posible que no se hayan generado anotaciones o que haya ocurrido un error previo.")
        print("Se omite la fase de vocabulario.\n")
        return

    # 2) Preguntar si queremos generar la hoja de vocabulario/traducciones
    if not preguntar_traducciones():
        print("\nSe omitió la generación de la hoja de vocabulario (UnderlineVocab).")
        print("Proceso completado.\n")
        return

    # 3) Fase de vocabulario (solo si el usuario dijo que sí)
    print("\n--- Fase de vocabulario Underline (solo libros en inglés) ---")
    try:
        build_underline_vocab_sheet_langaware(
            xlsx_path=str(xlsx_path),
            output_sheet_name="UnderlineVocab",
            source_sheet=0,  # asumimos que la info original está en la primera hoja
        )
    except FileNotFoundError:
        print(f"[AVISO] No se encontró el archivo XLSX esperado: {xlsx_path}")
        print("Es posible que no se hayan generado anotaciones o que haya ocurrido un error previo.")
    except Exception as e:
        print(f"[AVISO] Ocurrió un problema al generar la hoja de vocabulario: {e}")

    print("\nProceso completado.")


if __name__ == "__main__":
    main()
