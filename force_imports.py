# force_imports.py
# Archivo pequeño para forzar a PyInstaller a empaquetar módulos que
# detecta de forma dinámica (lemminflect, deep_translator, etc.)

# lemminflect
import lemminflect
from lemminflect import getLemma, getInflection

# deep-translator (si usas deep_translator)
import deep_translator
from deep_translator import GoogleTranslator

# langdetect (si lo necesitas por seguridad)
import langdetect

# requests (a veces necesario)
import requests
