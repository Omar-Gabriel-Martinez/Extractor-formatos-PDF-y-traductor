# main_vocab.py
import argparse

from build_underline_vocab import build_underline_vocab_sheet


def main():
    parser = argparse.ArgumentParser(
        description=(
            "Genera una hoja de vocabulario para palabras tipo Underline "
            "a partir del resumen_resaltados.xlsx."
        )
    )
    parser.add_argument(
        "xlsx_path",
        help="Ruta al archivo .xlsx con los resaltados (ej. resumen_resaltados.xlsx).",
    )
    parser.add_argument(
        "--sheet-name",
        default="UnderlineVocab",
        help="Nombre de la hoja de salida (por defecto: UnderlineVocab).",
    )
    parser.add_argument(
        "--source-sheet",
        default=0,
        help="Hoja de origen con los datos de resaltados (por defecto índice 0).",
    )

    args = parser.parse_args()

    build_underline_vocab_sheet(
        xlsx_path=args.xlsx_path,
        output_sheet_name=args.sheet_name,
        source_sheet=args.source_sheet,
    )


if __name__ == "__main__":
    main()
