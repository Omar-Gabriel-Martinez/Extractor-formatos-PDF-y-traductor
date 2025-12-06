# color_utils.py
import colorsys


def clasificar_color(rgb):
    """
    Clasifica un color RGB (0-1) en: Amarillo, Azul, Rosa/Rojo u Otro color.

    rgb: tupla (r, g, b) con valores entre 0 y 1, o None.
    """
    if not rgb:
        return "Otro color"

    r, g, b = rgb

    # Asegurarnos de que estén entre 0 y 1
    r = min(max(float(r), 0.0), 1.0)
    g = min(max(float(g), 0.0), 1.0)
    b = min(max(float(b), 0.0), 1.0)

    # Convertir a HSV para usar el tono (hue)
    h, s, v = colorsys.rgb_to_hsv(r, g, b)
    # h, s, v en [0, 1]

    # Si la saturación o valor son muy bajos, probablemente es gris/negro
    if s < 0.2 or v < 0.2:
        return "Otro color"

    # Amarillo ~ 50-70 grados -> h aprox 0.14 - 0.20
    if 0.12 <= h <= 0.20:
        return "Amarillo"

    # Azul ~ 200-270 grados -> h aprox 0.55 - 0.75
    if 0.55 <= h <= 0.75:
        return "Azul"

    # Rojo / rosa (cerca de 0° o 360°, y magenta ~300°):
    # Tomamos rangos en los extremos del círculo de color.
    if h <= 0.05 or h >= 0.83:
        return "Rosa/Rojo"

    return "Otro color"
