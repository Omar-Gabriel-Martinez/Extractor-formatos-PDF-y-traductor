# annotations_processor.py
import fitz  # PyMuPDF

from color_utils import clasificar_color
from text_utils import limpiar_texto_palabras, tokenizar_palabras


TIPOS_INTERES = {"Highlight", "Underline", "Squiggly", "StrikeOut"}


def extraer_texto_anotacion(pagina, anotacion, subtipo):
    """
    Extrae el texto asociado a una anotación.

    - Para Highlight y Squiggly: usa las palabras de la página e intersección
      con los rectángulos de los quadpoints (método más robusto que el clip directo).
    - Para otros tipos: usa el método clásico de recorte por quadpoints / rect.
    """
    texto = ""

    # Primero intentamos con los vértices (quadpoints)
    quad_points = getattr(anotacion, "vertices", None)

    # Caso especial: Highlight y Squiggly -> usar palabras + bbox
    if quad_points and subtipo in {"Highlight", "Squiggly"}:
        words = pagina.get_text("words") or []
        if not words:
            # fallback
            texto = pagina.get_text("text", clip=anotacion.rect)
        else:
            # Construir rectángulos de la anotación
            rects = []
            for i in range(0, len(quad_points), 4):
                quad = fitz.Quad(quad_points[i:i + 4])
                rects.append(quad.rect)

            seleccion = []
            usados = set()

            for idx, w in enumerate(words):
                # words típicamente: (x0, y0, x1, y1, "texto", ...)
                try:
                    x0, y0, x1, y1, wtext = w[:5]
                except ValueError:
                    x0, y0, x1, y1, wtext = w[0], w[1], w[2], w[3], w[4]

                wrect = fitz.Rect(x0, y0, x1, y1)

                # Si el rectángulo de la palabra intersecta cualquiera de los rects
                if any(wrect.intersects(r) for r in rects):
                    if idx not in usados:
                        usados.add(idx)
                        seleccion.append((y0, x0, wtext))

            if seleccion:
                # Ordenar por posición en la página: primero por Y, luego por X
                seleccion.sort(key=lambda t: (t[0], t[1]))
                texto = " ".join(t[2] for t in seleccion)
            else:
                # Si no encontramos nada por palabras, intentar el método clásico
                texto = pagina.get_text("text", clip=anotacion.rect)

    else:
        # Método anterior: recortar por quads / rect en general
        if quad_points:
            out = ""
            for i in range(0, len(quad_points), 4):
                quad = fitz.Quad(quad_points[i:i + 4])
                rect = quad.rect
                fragmento = pagina.get_text("text", clip=rect)
                if fragmento:
                    out += " " + fragmento
            texto = out
        else:
            texto = pagina.get_text("text", clip=anotacion.rect)

    if not texto:
        return ""

    # Normalizar espacios (pero NO quitar puntuación aquí)
    texto = " ".join(texto.split())
    return texto.strip()


def obtener_tipo_anotacion(anotacion):
    """
    Devuelve el subtipo de la anotación como string: 'Highlight', 'Underline', etc.
    """
    tipo_tuple = getattr(anotacion, "type", None)
    if tipo_tuple is None:
        subtipo = anotacion.info.get("type", "")
    else:
        # tipo_tuple: (num, 'Highlight') por ejemplo
        subtipo = tipo_tuple[1]
    return str(subtipo)


def corregir_prefijo_letra_suelta(texto):
    """
    Si el texto empieza con una letra suelta basura (p.ej. 'l labyrinth'),
    la elimina. No toca casos como 'a lot' o 'I think'.

    - Obtiene las 'palabras' mediante tokenizar_palabras (sin puntuación).
    - Si hay al menos 2, y la primera es de longitud 1 y NO es 'a' ni 'i',
      se considera ruido y recorta el texto desde la segunda palabra.
    """
    if not texto:
        return texto

    palabras = tokenizar_palabras(texto)
    if len(palabras) < 2:
        return texto

    primera = palabras[0]
    segunda = palabras[1]

    # Solo actuamos si la primera es una sola letra y no es 'a' ni 'i'
    if len(primera) == 1 and primera.lower() not in {"a", "i"}:
        # Buscamos la posición de la segunda palabra en el texto original
        idx = texto.lower().find(segunda.lower())
        if idx > 0:
            return texto[idx:].lstrip()

    return texto


def procesar_anotacion(libro, num_pagina, anotacion):
    """
    Recibe una anotación de PyMuPDF y regresa una lista de registros (dicts)
    ya aplicando:
    - extracción de texto (mejorada para Highlight y Squiggly)
    - para Highlight y Squiggly: se respeta la puntuación tal cual
    - para Underline/StrikeOut: se limpian signos de puntuación
      y se separan palabras si hay > 2
    - para Underline/Squiggly/StrikeOut: se corrige prefijo de letra suelta
      tipo 'l labyrinth' -> 'labyrinth'
    """
    registros = []

    subtipo = obtener_tipo_anotacion(anotacion)
    if subtipo not in TIPOS_INTERES:
        return registros  # lista vacía

    pagina = anotacion.parent
    texto_original = extraer_texto_anotacion(pagina, anotacion, subtipo)
    if not texto_original:
        return registros

    # Corregir basura tipo 'l labyrinth' SOLO en Underline, Squiggly y StrikeOut
    if subtipo in {"Underline", "Squiggly", "StrikeOut"}:
        texto_original = corregir_prefijo_letra_suelta(texto_original)

    # Extraer color y opacidad
    colors = getattr(anotacion, "colors", None) or {}
    # Muchos lectores usan 'stroke' o 'fill' para el color
    rgb = colors.get("fill") or colors.get("stroke")

    opacidad = getattr(anotacion, "opacity", None)
    color_categoria = clasificar_color(rgb)

    # Para Underline y StrikeOut con más de 2 palabras: separar en registros
    if subtipo in {"Underline", "StrikeOut"}:
        palabras = tokenizar_palabras(texto_original)
        if len(palabras) > 2:
            for palabra in palabras:
                palabra_limpia = limpiar_texto_palabras(palabra)
                if not palabra_limpia:
                    continue
                registros.append({
                    "Libro": libro,
                    "Pagina": num_pagina,
                    "TipoMarca": subtipo,
                    "Texto": palabra_limpia,
                    "ColorCategoria": color_categoria,
                    "ColorRGB": rgb,
                    "Opacidad": opacidad,
                })
            return registros

    # Si llegamos aquí:
    # - Highlight
    # - Squiggly
    # - o Underline/StrikeOut con <= 2 palabras

    if subtipo in {"Highlight", "Squiggly"}:
        # Para highlights y squiggly: NO limpiamos puntuación
        texto_final = texto_original
    else:
        # Para Underline/StrikeOut cortos: sí limpiamos puntuación
        texto_final = limpiar_texto_palabras(texto_original)

    if not texto_final:
        return registros

    registros.append({
        "Libro": libro,
        "Pagina": num_pagina,
        "TipoMarca": subtipo,
        "Texto": texto_final,
        "ColorCategoria": color_categoria,
        "ColorRGB": rgb,
        "Opacidad": opacidad,
    })

    return registros
