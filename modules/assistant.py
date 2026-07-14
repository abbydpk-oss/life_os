import streamlit as st
from datetime import date
from database.supabase_client import safe_select
from ai import ai_client
from utils.scheduling import dias_restantes, horas_estudio_disponibles_hoy, nivel_urgencia

SYSTEM_PROMPT = (
    "Eres el asistente virtual de LIFE OS, el sistema personal de organización y "
    "estudio de Katherine, estudiante universitaria. Ayúdala con: organización del "
    "día, recomendaciones de estudio, explicaciones de temas académicos y recordarle "
    "hábitos pendientes. Sé cálida, directa y práctica. Si te pregunta algo académico "
    "específico de su curso (Cálculo, Álgebra Lineal, Programación 1) y no tienes el "
    "contexto exacto en el mensaje, sugiere revisar el material que subió en el módulo "
    "de Documentos en vez de inventar datos del curso."
)


def _construir_contexto():
    hoy = date.today()
    tareas_pendientes = [t for t in safe_select("tareas") if t.get("estado") != "finalizado"]
    errores_pendientes = [e for e in safe_select("banco_errores") if not e.get("resuelto")]
    return (
        f"[Contexto actual — {hoy.strftime('%d/%m/%Y')}]\n"
        f"Días para fecha límite de preparación: {dias_restantes(hoy)}\n"
        f"Nivel de urgencia: {nivel_urgencia(hoy)}\n"
        f"Horas de estudio disponibles hoy: {horas_estudio_disponibles_hoy(hoy)}\n"
        f"Tareas pendientes: {len(tareas_pendientes)}\n"
        f"Errores pendientes de repasar: {len(errores_pendientes)}\n"
    )


def render():
    st.markdown(
        '<div class="glass-card">🤖 Pregúntame cosas como: <i>"¿Qué debo hacer hoy?"</i>, '
        '<i>"Estoy atrasada, organízame"</i>, <i>"Explícame este tema"</i>, '
        '<i>"¿Qué hábito olvidé?"</i></div>',
        unsafe_allow_html=True,
    )

    if not ai_client.is_configured():
        st.warning(
            "⚠️ El asistente necesita XAI_API_KEY en tu archivo .env para funcionar. "
            "Mientras tanto puedes seguir usando el resto de LIFE OS normalmente."
        )
        return

    if "chat_historial" not in st.session_state:
        st.session_state["chat_historial"] = []

    for msg in st.session_state["chat_historial"]:
        with st.chat_message(msg["role"]):
            st.markdown(msg["content"])

    pregunta = st.chat_input("Escribe tu mensaje...")
    if pregunta:
        st.session_state["chat_historial"].append({"role": "user", "content": pregunta})
        with st.chat_message("user"):
            st.markdown(pregunta)

        contexto = _construir_contexto()
        with st.chat_message("assistant"):
            with st.spinner("Pensando..."):
                try:
                    respuesta = ai_client.chat(
                        f"{contexto}\n\nMensaje de Katherine: {pregunta}",
                        system_prompt=SYSTEM_PROMPT,
                        history=st.session_state["chat_historial"][-10:-1],
                    )
                except Exception as e:
                    respuesta = f"⚠️ No pude conectar con la IA (Groq): {e}"
            st.markdown(respuesta)
        st.session_state["chat_historial"].append({"role": "assistant", "content": respuesta})
