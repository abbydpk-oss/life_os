"""
Módulo: Mis Documentos (IA)

Aquí es donde subes TODO tu material real: sílabo, material de clase,
quizzes, transcripciones de grabaciones y autónomos — en PDF, imagen o texto.
El sistema extrae el texto y lo envía a la IA (Groq) para generar automáticamente:
flashcards, resúmenes, análisis de autónomos, temas frecuentes, etc.

Nada se inventa: si el documento no trae cierta información, la IA debe
decirlo en vez de fabricarla (así está instruido el prompt del sistema).
"""
import streamlit as st
import json
from database.supabase_client import safe_select, safe_insert, safe_update, safe_delete
from utils.file_extraction import extraer_texto
from ai import ai_client
from utils.scheduling import MATERIAS

TIPOS_DOCUMENTO = {
    "silabo": "📘 Sílabo oficial",
    "material_clase": "📖 Material de clase / plataforma",
    "quiz": "📝 Quiz realizado",
    "grabacion": "🎥 Transcripción de grabación",
    "autonomo": "🧩 Actividad autónoma",
    "otro": "📄 Otro",
}


def _guardar_flashcards_generadas(materia, analisis, documento_id):
    flashcards = analisis.get("flashcards", [])
    creadas = 0
    for fc in flashcards:
        if fc.get("pregunta") and fc.get("respuesta"):
            safe_insert("flashcards", {
                "materia": materia,
                "tema": analisis.get("resumen", "")[:100] if isinstance(analisis.get("resumen"), str) else None,
                "tipo": fc.get("tipo", "conceptual"),
                "pregunta": fc["pregunta"],
                "respuesta": fc["respuesta"],
                "origen_documento_id": documento_id,
            })
            creadas += 1
    return creadas


def _procesar_documento(materia, tipo, subtipo, nombre_archivo, texto_extraido):
    with st.spinner("🤖 Analizando el documento con IA... esto puede tardar unos segundos"):
        doc = safe_insert("documents", {
            "materia": materia, "tipo": tipo, "subtipo": subtipo,
            "nombre_archivo": nombre_archivo, "contenido_extraido": texto_extraido,
            "estado": "pendiente",
        })
        documento_id = doc[0]["id"] if doc else None

        if not texto_extraido or texto_extraido.startswith("["):
            st.warning(
                "No se pudo extraer texto útil de este archivo (puede ser una imagen "
                "de baja calidad o un formato no soportado). El documento se guardó, "
                "pero no se generó análisis automático."
            )
            if documento_id:
                safe_update("documents", documento_id, {"estado": "error"})
            return

        try:
            analisis = ai_client.analizar_documento(texto_extraido, materia, tipo, subtipo)
        except Exception as e:
            st.error(f"❌ Error al conectar con la IA (Groq): {e}")
            st.caption(
                "Revisa que GROQ_API_KEY esté configurada en tu .env y que tengas "
                "conexión a internet."
            )
            if documento_id:
                safe_update("documents", documento_id, {"estado": "error"})
            return

        if documento_id:
            safe_update("documents", documento_id, {
                "analisis_ia": analisis, "estado": "analizado",
            })

        st.success("✅ Documento analizado.")
        st.json(analisis, expanded=False)

        # Auto-poblar según tipo de documento
        if tipo == "material_clase" and "flashcards" in analisis:
            n = _guardar_flashcards_generadas(materia, analisis, documento_id)
            st.info(f"🃏 Se crearon {n} flashcards automáticamente en Study Mode.")

        if tipo == "autonomo":
            safe_insert("autonomos", {
                "materia": materia,
                "nombre": nombre_archivo,
                "tema": analisis.get("tema"),
                "objetivo": analisis.get("objetivo"),
                "conceptos_necesarios": analisis.get("conceptos_necesarios"),
                "explicacion_paso_a_paso": analisis.get("explicacion_paso_a_paso"),
                "error_frecuente": analisis.get("error_frecuente"),
                "ejercicio_similar": analisis.get("ejercicio_similar"),
                "nivel_dificultad": analisis.get("nivel_dificultad", 3),
                "documento_id": documento_id,
            })
            st.info("🧩 Se creó una ficha completa en el módulo Autónomos.")

        if tipo == "quiz" and "preguntas_detectadas" in analisis:
            for p in analisis["preguntas_detectadas"]:
                if p.get("pregunta") and p.get("respuesta_si_esta"):
                    safe_insert("flashcards", {
                        "materia": materia, "tipo": "examen",
                        "pregunta": p["pregunta"], "respuesta": p["respuesta_si_esta"],
                        "origen_documento_id": documento_id,
                    })
            st.info("🃏 Preguntas del quiz agregadas al banco de flashcards tipo 'examen'.")


def render():
    st.markdown(
        '<div class="glass-card">📂 Sube aquí <b>todo</b> tu material real: sílabo, '
        "material de clase, quizzes, transcripciones de grabaciones y autónomos. "
        "Acepta <b>PDF, imágenes (JPG/PNG) y texto (TXT/MD)</b>. La IA analiza el "
        "contenido y alimenta automáticamente flashcards, active recall y el módulo "
        "de autónomos.</div>",
        unsafe_allow_html=True,
    )

    with st.form("subir_documento"):
        c1, c2, c3 = st.columns(3)
        with c1:
            materia = st.selectbox("Materia", MATERIAS)
        with c2:
            tipo = st.selectbox(
                "Tipo de documento", list(TIPOS_DOCUMENTO.keys()),
                format_func=lambda k: TIPOS_DOCUMENTO[k],
            )
        with c3:
            subtipo = None
            if materia == "Programación 1":
                subtipo = st.selectbox("Subtipo", ["", "teoria_cpp", "practica_python"])

        archivo = st.file_uploader(
            "Selecciona el archivo (PDF, imagen o texto)",
            type=["pdf", "png", "jpg", "jpeg", "webp", "txt", "md"],
        )
        texto_pegado = st.text_area(
            "…o pega el texto directamente aquí (opcional, en vez de subir archivo)",
            height=120,
        )
        enviar = st.form_submit_button("🤖 Subir y analizar con IA")

    if enviar:
        if archivo is not None:
            try:
                with st.spinner("📄 Extrayendo texto del archivo..."):
                    texto = extraer_texto(archivo.name, archivo.read())
                nombre = archivo.name
            except Exception as e:
                st.error(f"❌ No se pudo leer el archivo '{archivo.name}': {e}")
                st.caption(
                    "Si es un PDF escaneado o una imagen, revisa que Tesseract OCR "
                    "esté instalado (ver README). Si el problema persiste, prueba "
                    "con otro archivo o pega el texto directamente."
                )
                texto = None
                nombre = None
        elif texto_pegado.strip():
            texto = texto_pegado.strip()
            nombre = f"texto_pegado_{materia}.txt"
        else:
            st.warning("Sube un archivo o pega texto antes de continuar.")
            texto = None
            nombre = None

        if texto:
            _procesar_documento(materia, tipo, subtipo or None, nombre, texto)

    st.markdown("---")
    st.markdown("### 📚 Documentos ya subidos")

    filtro_materia = st.selectbox("Filtrar por materia", ["Todas"] + MATERIAS, key="filtro_docs")
    documentos = safe_select("documents")
    if filtro_materia != "Todas":
        documentos = [d for d in documentos if d.get("materia") == filtro_materia]

    if not documentos:
        st.caption("Aún no has subido documentos.")
        return

    for d in sorted(documentos, key=lambda x: x.get("creado_en", ""), reverse=True):
        estado_emoji = {"analizado": "✅", "pendiente": "⏳", "error": "⚠️"}.get(d.get("estado"), "⏳")
        with st.expander(f"{estado_emoji} {TIPOS_DOCUMENTO.get(d.get('tipo'), d.get('tipo'))} — {d.get('nombre_archivo')} ({d.get('materia')})"):
            st.caption(f"Subido: {d.get('creado_en')}")
            if d.get("analisis_ia"):
                st.json(d["analisis_ia"], expanded=False)
            else:
                st.caption("Sin análisis todavía.")
            colA, colB = st.columns(2)
            with colA:
                if st.button("🔁 Reintentar análisis", key=f"retry_{d['id']}"):
                    _procesar_documento(
                        d["materia"], d["tipo"], d.get("subtipo"),
                        d["nombre_archivo"], d.get("contenido_extraido") or "",
                    )
            with colB:
                if st.button("🗑️ Eliminar documento", key=f"del_doc_{d['id']}"):
                    safe_delete("documents", d["id"])
                    st.rerun()
