# ExtractorPDF.spec
block_cipher = None

from PyInstaller.utils.hooks import collect_data_files, collect_submodules, collect_dynamic_libs

# Recolectar datos y librerías dinámicas para paquetes problemáticos
datas = collect_data_files('langdetect') + collect_data_files('lemminflect')
# incluir archivos/dlls de numpy (extensiones .pyd/.dll)
try:
    numpy_binaries = collect_dynamic_libs('numpy')
except Exception:
    numpy_binaries = []
# también añadir data de numpy por si acaso
try:
    numpy_data = collect_data_files('numpy')
except Exception:
    numpy_data = []

datas = datas + numpy_binaries + numpy_data

hiddenimports = [
    # NumPy core problems
    'numpy',
    'numpy.core._multiarray_umath',
    'numpy.core.multiarray',
    # lemminflect (por si PyInstaller no lo detecta)
    'lemminflect',
    'lemminflect.rules',
    'lemminflect.lookup',
    'lemminflect.resources',
    # otros
    'langdetect',
    'deep_translator',
    'requests',
    'pymupdf',
    'openpyxl',
]

a = Analysis(
    ['main.py', 'force_imports.py'],
    pathex=['.'],
    binaries=[],
    datas=datas,
    hiddenimports=hiddenimports,
    hookspath=[],
    hooksconfig={},
    runtime_hooks=[],
    excludes=[],
    win_no_prefer_redirects=False,
    win_private_assemblies=False,
    cipher=block_cipher,
    noarchive=False,
)

pyz = PYZ(a.pure, a.zipped_data, cipher=block_cipher)

exe = EXE(
    pyz,
    a.scripts,
    a.binaries,
    a.zipfiles,
    a.datas,
    [],
    name='ExtractorPDF',
    debug=False,
    bootloader_ignore_signals=False,
    strip=False,
    upx=True,
    console=True,
)
