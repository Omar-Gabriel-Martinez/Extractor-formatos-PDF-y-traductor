<<<<<<< HEAD
# PDF Vocabulary Extractor

Proyecto en Python para extraer anotaciones de libros en PDF (highlights, subrayados, etc.) y construir de forma semi-automática un vocabulario bilingüe (inglés–español) con información gramatical y definiciones.

## 🧩 Funcionalidades principales

### 1. Extracción de anotaciones desde PDFs

- Recorre todos los PDFs en una carpeta (y opcionalmente sus subcarpetas).
- Soporta los tipos de anotación:
  - `Highlight`
  - `Underline`
  - `Squiggly`
  - `StrikeOut`
- Para cada anotación obtiene:
  - **Libro** (nombre del archivo PDF)
  - **Página**
  - **Tipo de marca** (`Highlight`, `Underline`, etc.)
  - **Texto** asociado a la anotación  
    - `Highlight` y `Squiggly`: se extrae por palabras usando los *quadpoints* para capturar bien la frase y se conserva la puntuación.
    - `Underline` / `StrikeOut`: se limpian signos de puntuación según la configuración y, si hay más de 2 palabras, se separan en registros individuales (una palabra por fila).
  - **Color**:
    - Clasificación aproximada a: `Amarillo`, `Azul`, `Rosa/Rojo` u `Otro color` usando el valor RGB/HSV de la anotación.
    - Color RGB original y opacidad.
- Realiza una limpieza básica:
  - Normaliza espacios.
  - Elimina registros con texto vacío.
  - Elimina duplicados por texto “normalizado” (minúsculas + sin espacios extra).
- Exporta los resultados a:
  - `NOMBRE_BASE.xlsx`
  - `NOMBRE_BASE.json`  

Estos archivos se crean en la misma carpeta donde están los PDFs.

### 2. Detección de idioma por libro

- A partir del archivo `NOMBRE_BASE.xlsx`, el proyecto detecta el idioma principal de cada libro usando los textos extraídos.
- Usa `langdetect` para clasificar cada libro con códigos como:
  - `en` (inglés)
  - `es` (español)
  - u otros (`fr`, `de`, etc.),
- Solo los libros detectados como **inglés** se usan para la fase de vocabulario.

### 3. Vocabulario para palabras tipo *Underline* (solo libros en inglés)

Opcionalmente, después de la extracción:

- El script pregunta si se desea generar la hoja de vocabulario.
- Si la respuesta es afirmativa:
  - Lee el `NOMBRE_BASE.xlsx`.
  - Filtra solo las filas:
    - `TipoMarca == "Underline"`
    - Libros con idioma detectado `en`.
  - Elimina duplicados de palabras (ignorando mayúsculas/minúsculas).

Para cada palabra Underline:

#### a) Análisis gramatical (inglés)

Usando `lemminflect`:

- Obtiene **lemma** como:
  - `Noun` (sustantivo)
  - `Verb` (verbo)
- Genera tiempos verbales (a partir del lemma verbal):
  - `Tense present` (forma base / simple present, etiqueta `VB`)
  - `Tense past` (pasado simple, `VBD`)
  - `Tense participle` (participio pasado, `VBN`)
  - `Tense progressive` (participio presente / forma progresiva, `VBG`)

#### b) Definiciones y sinónimos (inglés)

Usando [`dictionaryapi.dev`](https://dictionaryapi.dev/):

- Para el headword (verb lemma > noun lemma > palabra original) obtiene:
  - Definiciones para `noun` y `verb`.
  - Sinónimos para `noun` y `verb`.
- Se quedan como máximo:
  - **3 sinónimos de noun**
  - **3 sinónimos de verb**
  - **3 definiciones totales** (mezcla de noun/verb)

#### c) Traducción al español

Usando `deep-translator` (`GoogleTranslator` EN→ES) con timeout y caché:

- Traduce:
  - La palabra original (`Translation_ES`).
  - El lemma de noun (`Noun explanation`, traducción corta).
  - El lemma de verb (`Noun Verb`, traducción corta).
  - Los sinónimos seleccionados.
  - Las definiciones (para generar explicaciones más largas).

#### d) Hoja `UnderlineVocab` en el Excel

Se crea (o sustituye) una hoja nueva en `NOMBRE_BASE.xlsx` con columnas como:

- Identificación:
  - `Libro`
  - `BookLanguage` (por ahora `en` en esta hoja)
  - `Word` (palabra subrayada)
  - `Translation_ES` (traducción general al español)

- Información gramatical:
  - `Noun` (lemma sustantivo)
  - `Verb` (lemma verbal)
  - `Tense present`
  - `Tense past`
  - `Tense participle`
  - `Tense progressive`

- Traducciones breves por lemma:
  - `Noun explanation` (traducción breve del lemma de noun)
  - `Noun Verb` (traducción breve del lemma de verb)

- **Nuevos campos de significados / sinónimos (en español):**
  - `Noun 1`, `Noun 2`, `Noun 3`  
    → sinónimos/traducciones alternativas para el sustantivo.
  - `Verb 1`, `Verb 2`, `Verb 3`  
    → sinónimos/traducciones alternativas para el verbo.

- **Explicaciones extendidas (en español):**
  - `Explanation 1`, `Explanation 2`, `Explanation 3`  
    → traducción de definiciones más largas (tipo “English explanations” de un diccionario), hasta 3 entradas.

Si para alguna palabra no se encuentran suficientes sinónimos/definiciones, los campos sobrantes se dejan vacíos.

---

## 🏗 Estructura del proyecto

Ejemplo de estructura de archivos:

```text
.
├── main.py                             # Punto de entrada: extracción + vocabulario (opcional)
├── pdf_processor.py                    # Lógica para recorrer PDFs y exportar anotaciones
├── annotations_processor.py            # Extracción detallada de cada anotación
├── color_utils.py                      # Clasificación de colores (Amarillo/Azul/Rosa-Rojo/Otro)
├── text_utils.py                       # Limpieza y tokenización de texto
├── word_analysis.py                    # Lemmas y tiempos verbales (lemminflect)
├── translation_utils.py                # Traducciones EN→ES con caché y timeout
├── language_utils.py                   # Detección de idioma por libro (langdetect)
├── dictionary_utils.py                 # Definiciones y sinónimos desde dictionaryapi.dev
├── build_underline_vocab_langaware.py  # Construcción de la hoja UnderlineVocab
└── README.md
=======
# PDF Vocabulary Extractor

Proyecto en Python para extraer anotaciones de libros en PDF (highlights, subrayados, etc.) y construir de forma semi-automática un vocabulario bilingüe (inglés–español) con información gramatical y definiciones.

## 🧩 Funcionalidades principales

### 1. Extracción de anotaciones desde PDFs

- Recorre todos los PDFs en una carpeta (y opcionalmente sus subcarpetas).
- Soporta los tipos de anotación:
  - `Highlight`
  - `Underline`
  - `Squiggly`
  - `StrikeOut`
- Para cada anotación obtiene:
  - **Libro** (nombre del archivo PDF)
  - **Página**
  - **Tipo de marca** (`Highlight`, `Underline`, etc.)
  - **Texto** asociado a la anotación  
    - `Highlight` y `Squiggly`: se extrae por palabras usando los *quadpoints* para capturar bien la frase y se conserva la puntuación.
    - `Underline` / `StrikeOut`: se limpian signos de puntuación según la configuración y, si hay más de 2 palabras, se separan en registros individuales (una palabra por fila).
  - **Color**:
    - Clasificación aproximada a: `Amarillo`, `Azul`, `Rosa/Rojo` u `Otro color` usando el valor RGB/HSV de la anotación.
    - Color RGB original y opacidad.
- Realiza una limpieza básica:
  - Normaliza espacios.
  - Elimina registros con texto vacío.
  - Elimina duplicados por texto “normalizado” (minúsculas + sin espacios extra).
- Exporta los resultados a:
  - `NOMBRE_BASE.xlsx`
  - `NOMBRE_BASE.json`  

Estos archivos se crean en la misma carpeta donde están los PDFs.

### 2. Detección de idioma por libro

- A partir del archivo `NOMBRE_BASE.xlsx`, el proyecto detecta el idioma principal de cada libro usando los textos extraídos.
- Usa `langdetect` para clasificar cada libro con códigos como:
  - `en` (inglés)
  - `es` (español)
  - u otros (`fr`, `de`, etc.),
- Solo los libros detectados como **inglés** se usan para la fase de vocabulario.

### 3. Vocabulario para palabras tipo *Underline* (solo libros en inglés)

Opcionalmente, después de la extracción:

- El script pregunta si se desea generar la hoja de vocabulario.
- Si la respuesta es afirmativa:
  - Lee el `NOMBRE_BASE.xlsx`.
  - Filtra solo las filas:
    - `TipoMarca == "Underline"`
    - Libros con idioma detectado `en`.
  - Elimina duplicados de palabras (ignorando mayúsculas/minúsculas).

Para cada palabra Underline:

#### a) Análisis gramatical (inglés)

Usando `lemminflect`:

- Obtiene **lemma** como:
  - `Noun` (sustantivo)
  - `Verb` (verbo)
- Genera tiempos verbales (a partir del lemma verbal):
  - `Tense present` (forma base / simple present, etiqueta `VB`)
  - `Tense past` (pasado simple, `VBD`)
  - `Tense participle` (participio pasado, `VBN`)
  - `Tense progressive` (participio presente / forma progresiva, `VBG`)

#### b) Definiciones y sinónimos (inglés)

Usando [`dictionaryapi.dev`](https://dictionaryapi.dev/):

- Para el headword (verb lemma > noun lemma > palabra original) obtiene:
  - Definiciones para `noun` y `verb`.
  - Sinónimos para `noun` y `verb`.
- Se quedan como máximo:
  - **3 sinónimos de noun**
  - **3 sinónimos de verb**
  - **3 definiciones totales** (mezcla de noun/verb)

#### c) Traducción al español

Usando `deep-translator` (`GoogleTranslator` EN→ES) con timeout y caché:

- Traduce:
  - La palabra original (`Translation_ES`).
  - El lemma de noun (`Noun explanation`, traducción corta).
  - El lemma de verb (`Noun Verb`, traducción corta).
  - Los sinónimos seleccionados.
  - Las definiciones (para generar explicaciones más largas).

#### d) Hoja `UnderlineVocab` en el Excel

Se crea (o sustituye) una hoja nueva en `NOMBRE_BASE.xlsx` con columnas como:

- Identificación:
  - `Libro`
  - `BookLanguage` (por ahora `en` en esta hoja)
  - `Word` (palabra subrayada)
  - `Translation_ES` (traducción general al español)

- Información gramatical:
  - `Noun` (lemma sustantivo)
  - `Verb` (lemma verbal)
  - `Tense present`
  - `Tense past`
  - `Tense participle`
  - `Tense progressive`

- Traducciones breves por lemma:
  - `Noun explanation` (traducción breve del lemma de noun)
  - `Noun Verb` (traducción breve del lemma de verb)

- **Nuevos campos de significados / sinónimos (en español):**
  - `Noun 1`, `Noun 2`, `Noun 3`  
    → sinónimos/traducciones alternativas para el sustantivo.
  - `Verb 1`, `Verb 2`, `Verb 3`  
    → sinónimos/traducciones alternativas para el verbo.

- **Explicaciones extendidas (en español):**
  - `Explanation 1`, `Explanation 2`, `Explanation 3`  
    → traducción de definiciones más largas (tipo “English explanations” de un diccionario), hasta 3 entradas.

Si para alguna palabra no se encuentran suficientes sinónimos/definiciones, los campos sobrantes se dejan vacíos.

---

## 🏗 Estructura del proyecto

Ejemplo de estructura de archivos:

```text
.
├── main.py                             # Punto de entrada: extracción + vocabulario (opcional)
├── pdf_processor.py                    # Lógica para recorrer PDFs y exportar anotaciones
├── annotations_processor.py            # Extracción detallada de cada anotación
├── color_utils.py                      # Clasificación de colores (Amarillo/Azul/Rosa-Rojo/Otro)
├── text_utils.py                       # Limpieza y tokenización de texto
├── word_analysis.py                    # Lemmas y tiempos verbales (lemminflect)
├── translation_utils.py                # Traducciones EN→ES con caché y timeout
├── language_utils.py                   # Detección de idioma por libro (langdetect)
├── dictionary_utils.py                 # Definiciones y sinónimos desde dictionaryapi.dev
├── build_underline_vocab_langaware.py  # Construcción de la hoja UnderlineVocab
└── README.md
>>>>>>> 0ed8e3596510cd35ea6c7ce4e7df26804311bc73
