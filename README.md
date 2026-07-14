# ✨ LIFE OS

Tu sistema operativo personal: universidad, estudio intensivo (Cálculo, Álgebra
Lineal, Programación 1), salud, hábitos, finanzas y desarrollo personal — todo
en una sola app con diseño Glass Morphism.

Incluye análisis automático con IA (Groq — GroqCloud): sube tus documentos reales
(sílabo, material de clase, quizzes, grabaciones, autónomos) en PDF, imagen o
texto, y LIFE OS genera flashcards, resúmenes y guías de autónomos por ti.

---

## 1. Requisitos previos

- **Python 3.10 o superior** → https://www.python.org/downloads/ (marca "Add to PATH" al instalar en Windows)
- Una cuenta gratuita en **Supabase** → https://supabase.com
- Una API key de **Groq** → https://console.groq.com/keys
- (Opcional, para leer imágenes/PDFs escaneados) **Tesseract OCR**:
  - Windows: descarga el instalador desde https://github.com/UB-Mannheim/tesseract/wiki
  - Durante la instalación, anota la ruta (ej. `C:\Program Files\Tesseract-OCR\tesseract.exe`)
  - Si lo instalas, agrega esa carpeta a tu variable de entorno PATH de Windows.
  - Si no lo instalas, la app funciona igual, pero no podrá leer texto de imágenes
    ni de PDFs escaneados (solo PDFs con texto real).

---

## 2. Instalación local (Windows)

```bash
# 1. Descomprime LIFE_OS.zip donde quieras, y abre una terminal ahí dentro

# 2. Crea un entorno virtual (recomendado)
python -m venv venv
venv\Scripts\activate

# 3. Instala las dependencias
pip install -r requirements.txt

# 4. Configura tus credenciales
copy .env.example .env
```

Abre el archivo `.env` con el Bloc de notas y completa:

```
SUPABASE_URL=https://tu-proyecto.supabase.co
SUPABASE_KEY=tu-anon-key
GROQ_API_KEY=tu-key-de-groq
```

---

## 3. Crear las tablas en Supabase

1. Entra a tu proyecto en https://app.supabase.com
2. Ve a **SQL Editor** → **New query**
3. Copia y pega TODO el contenido de `sql/schema.sql`
4. Dale a **Run**

Esto crea todas las tablas necesarias (documentos, flashcards, autónomos,
tareas, hábitos, salud, finanzas, metas, etc). Es seguro volver a ejecutarlo.

---

## 4. Ejecutar la app localmente

```bash
streamlit run app.py
```

Se abrirá automáticamente en tu navegador en `http://localhost:8501`.

Para verla desde tu celular (misma red WiFi): Streamlit mostrará una URL tipo
`http://192.168.x.x:8501` en la terminal — ábrela desde el navegador del celular.

---

## 5. Subir a GitHub

```bash
git init
git add .
git commit -m "LIFE OS inicial"
git branch -M main
git remote add origin https://github.com/TU_USUARIO/life-os.git
git push -u origin main
```

⚠️ Tu archivo `.env` NUNCA se sube (está en `.gitignore`). Solo se sube
`.env.example` como plantilla.

---

## 6. Desplegar en Streamlit Cloud

1. Ve a https://share.streamlit.io y conecta tu cuenta de GitHub
2. Selecciona el repositorio `life-os` y el archivo principal `app.py`
3. En **Advanced settings → Secrets**, pega tus variables así:

```toml
SUPABASE_URL = "https://tu-proyecto.supabase.co"
SUPABASE_KEY = "tu-anon-key"
GROQ_API_KEY = "tu-key-de-groq"
GROQ_MODEL = "openai/gpt-oss-120b"
```

4. Dale a **Deploy**

Nota: Streamlit Cloud no tiene Tesseract instalado por defecto, así que el OCR
de imágenes/PDFs escaneados solo funcionará en tu computadora local, a menos
que agregues un `packages.txt` con `tesseract-ocr` (Streamlit Cloud corre en
Linux y sí soporta instalar paquetes del sistema con ese archivo).

---

## 7. Cómo usar el módulo de Documentos (IA)

Ve a **📂 Mis Documentos (IA)** en el menú lateral:

1. Elige la materia y el tipo de documento (sílabo, material de clase, quiz,
   grabación transcrita, autónomo).
2. Sube el archivo (PDF, imagen o TXT) o pega el texto directamente.
3. Dale a **Subir y analizar con IA**.
4. Según el tipo de documento, LIFE OS creará automáticamente:
   - **Material de clase** → flashcards
   - **Quiz** → preguntas tipo examen en el banco de flashcards
   - **Autónomo** → una ficha completa en el módulo Autónomos
   - **Sílabo / Grabación** → resumen estructurado (visible en el detalle del documento)

La IA está instruida para **no inventar información** que no esté en tu
documento — si algo no está claro, lo indicará en vez de inventarlo.

---

## 8. Personalización

| Qué quieres cambiar | Dónde |
|---|---|
| Colores / tema visual | `assets/style.css` (variables `--lo-accent`, `--lo-bg-1`, etc.) |
| Nombre de la app | Buscar "LIFE OS" en `app.py` |
| Rutinas de hábitos (mañana/noche/skincare) | `modules/habits.py` → diccionario `RUTINAS_DEFAULT` |
| Horario semanal (IELTS/gym/estudio) | `utils/scheduling.py` → diccionario `HORARIO_SEMANAL` |
| Fecha límite de preparación / fechas del parcial | `utils/scheduling.py` → `FECHA_LIMITE_PREPARACION`, `INICIO_PARCIAL`, `FIN_PARCIAL` |
| Agregar/quitar módulos del menú | `app.py` → diccionario `SECCIONES` |
| Modelo de Groq usado | variable `GROQ_MODEL` en `.env` |

---

## 9. Estructura del proyecto

```
LIFE_OS/
├── app.py                    # Punto de entrada, navegación
├── requirements.txt
├── README.md
├── .env.example
├── database/
│   └── supabase_client.py    # Conexión y helpers CRUD
├── ai/
│   └── ai_client.py          # Integración con la API de Groq
├── utils/
│   ├── file_extraction.py    # Extracción de texto: PDF / imagen (OCR) / texto
│   └── scheduling.py         # Horario, cuenta regresiva, modo supervivencia
├── modules/
│   ├── dashboard.py
│   ├── planner.py
│   ├── study.py               # Flashcards, active recall, examen simulado, pomodoro
│   ├── documents.py            # Subida y análisis IA de documentos ⭐ NUEVO
│   ├── autonomos.py
│   ├── university.py
│   ├── habits.py
│   ├── health.py
│   ├── gym.py
│   ├── diary.py
│   ├── finance.py
│   ├── goals.py
│   └── assistant.py            # Chat con Groq
├── assets/
│   └── style.css               # Tema Glass Morphism
└── sql/
    └── schema.sql               # Ejecutar en Supabase antes de usar la app
```

---

## 10. Notas importantes

- **Nunca** se guardan tus API keys en el código; siempre se leen desde `.env`.
- Todas las operaciones a la base de datos tienen manejo de errores: si
  Supabase no está bien configurado, la app sigue mostrando la interfaz en
  vez de romperse por completo (verás una advertencia en la barra lateral).
- El nombre exacto del modelo de Groq puede cambiar con el tiempo — revisa
  https://console.groq.com/docs/models si `GROQ_MODEL` deja de funcionar.
- Esta es una app de un solo usuario (no tiene login). Si en el futuro quieres
  compartirla con más personas, habría que agregar autenticación (Supabase Auth
  lo soporta de forma nativa y sería el siguiente paso natural).
