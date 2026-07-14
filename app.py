"""
LIFE OS — Punto de entrada principal.
Ejecutar con: streamlit run app.py
"""
import streamlit as st
from pathlib import Path

st.set_page_config(
    page_title="LIFE OS",
    page_icon="✨",
    layout="wide",
    initial_sidebar_state="expanded",
)


def cargar_css():
    css_path = Path(__file__).parent / "assets" / "style.css"
    if css_path.exists():
        st.markdown(f"<style>{css_path.read_text(encoding='utf-8')}</style>", unsafe_allow_html=True)


cargar_css()

from database import supabase_client
from ai import ai_client

# ---------------- Definición de secciones ----------------
# key -> (icono, etiqueta corta para el sidebar, subtítulo para la tarjeta
# del hub, colores del degradado de la insignia de la tarjeta)
SECCIONES = {
    "dashboard":  ("🏠", "Dashboard",              "Resumen general de tu semana",              "#a78bfa", "#7c6cf6"),
    "planner":    ("🗓️", "Planificador",           "Organiza tu horario y tus tareas",          "#60a5fa", "#3b82f6"),
    "study":      ("📚", "Estudio (Study Mode)",   "Flashcards, active recall y pomodoro",      "#f472b6", "#ec4899"),
    "documents":  ("📂", "Mis Documentos (IA)",    "Sube documentos y deja que la IA los lea",  "#fbbf24", "#f59e0b"),
    "autonomos":  ("🧩", "Autónomos",               "Fichas y guías de tus autónomos",           "#34d399", "#10b981"),
    "university": ("🎓", "Universidad",             "Seguimiento académico general",             "#60a5fa", "#2563eb"),
    "habits":     ("✅", "Hábitos y Rutinas",       "Rutinas de mañana, noche y skincare",       "#34d399", "#059669"),
    "health":     ("💧", "Salud y Bienestar",       "Hidratación y bienestar diario",            "#60a5fa", "#0ea5e9"),
    "gym":        ("🏋️", "Gym",                     "Tus rutinas de entrenamiento",              "#fb923c", "#f97316"),
    "diary":      ("📓", "Diario",                  "Tu espacio personal para escribir",         "#f472b6", "#db2777"),
    "finance":    ("💰", "Finanzas",                "Control de ingresos y gastos",              "#fbbf24", "#d97706"),
    "goals":      ("🎯", "Metas",                   "Tus objetivos y su progreso",               "#a78bfa", "#8b5cf6"),
    "assistant":  ("🤖", "Asistente Virtual",       "Chatea con tu asistente personal",          "#a78bfa", "#6d28d9"),
}
ORDEN_SECCIONES = list(SECCIONES.keys())

if "view" not in st.session_state:
    st.session_state.view = "hub"
if "page" not in st.session_state:
    st.session_state.page = "dashboard"


def mostrar_avisos_configuracion():
    if not supabase_client.is_configured():
        st.sidebar.warning("⚠️ Supabase no configurado (.env)", icon="⚠️")
    if not ai_client.is_configured():
        st.sidebar.warning("⚠️ Groq no configurado (.env)", icon="⚠️")


def mostrar_hub():
    st.markdown(
        """<style>
        .block-container { padding: 3rem 2rem 4rem !important; max-width: 1180px !important; }
        section[data-testid="stSidebar"] { display: none !important; }
        </style>""",
        unsafe_allow_html=True,
    )

    orb_colors = [meta[3] for meta in SECCIONES.values()]
    orbs_html = "".join(
        f'<div class="hub-orb" style="background:{c};width:{280+40*(i%3)}px;height:{280+40*(i%3)}px;'
        f'top:{(-8+i*11)%100}%;left:{(i*23+5)%100}%"></div>'
        for i, c in enumerate(orb_colors)
    )
    st.markdown(f'<div class="hub-orbs">{orbs_html}</div>', unsafe_allow_html=True)

    st.markdown(
        """<div class="hub-header">
          <div class="hub-eyebrow">✨ LIFE OS</div>
          <div class="hub-title">¿Qué quieres hacer hoy?</div>
          <div class="hub-subtitle">Elige una sección para continuar</div>
        </div>""",
        unsafe_allow_html=True,
    )

    cols = st.columns(4)
    for i, key in enumerate(ORDEN_SECCIONES):
        icon, label, sub, c1, c2 = SECCIONES[key]
        with cols[i % 4]:
            st.markdown(
                f'<div class="hub-card-wrap"><div class="hub-card">'
                f'<div class="hub-card-badge" style="background:linear-gradient(145deg,{c1},{c2})">'
                f'<span class="hub-card-badge-icon">{icon}</span></div>'
                f'<div class="hub-card-label">{label}</div>'
                f'<div class="hub-card-sub">{sub}</div></div></div>',
                unsafe_allow_html=True,
            )
            if st.button("Abrir →", key=f"hubcard_{key}", use_container_width=True):
                st.session_state.page = key
                st.session_state.view = "app"
                st.rerun()

    mostrar_avisos_configuracion()


def mostrar_barra_lateral():
    with st.sidebar:
        st.markdown("## ✨ LIFE OS")
        if st.button("🏠  Menú principal", key="nav_hub", use_container_width=True):
            st.session_state.view = "hub"
            st.rerun()
        st.markdown("---")
        for key in ORDEN_SECCIONES:
            icon, label, *_ = SECCIONES[key]
            activo = st.session_state.page == key
            if st.button(
                f"{icon}  {label}", key=f"nav_{key}",
                type="primary" if activo else "secondary",
                use_container_width=True,
            ):
                st.session_state.page = key
                st.rerun()
        st.markdown("---")
        st.caption("LIFE OS · hecho para Katherine 💜")

    mostrar_avisos_configuracion()


def mostrar_pagina_actual():
    modulo = st.session_state.page

    st.markdown(
        f"""
        <div class="glass-header">
            <h1>{SECCIONES[modulo][0]} {SECCIONES[modulo][1]}</h1>
        </div>
        """,
        unsafe_allow_html=True,
    )

    if modulo == "dashboard":
        from modules import dashboard
        dashboard.render()
    elif modulo == "planner":
        from modules import planner
        planner.render()
    elif modulo == "study":
        from modules import study
        study.render()
    elif modulo == "documents":
        from modules import documents
        documents.render()
    elif modulo == "autonomos":
        from modules import autonomos
        autonomos.render()
    elif modulo == "university":
        from modules import university
        university.render()
    elif modulo == "habits":
        from modules import habits
        habits.render()
    elif modulo == "health":
        from modules import health
        health.render()
    elif modulo == "gym":
        from modules import gym
        gym.render()
    elif modulo == "diary":
        from modules import diary
        diary.render()
    elif modulo == "finance":
        from modules import finance
        finance.render()
    elif modulo == "goals":
        from modules import goals
        goals.render()
    elif modulo == "assistant":
        from modules import assistant
        assistant.render()

    if st.session_state.get("_db_errors"):
        with st.sidebar.expander("🛠️ Detalles técnicos (errores de conexión)"):
            for err in st.session_state["_db_errors"][-5:]:
                st.caption(err)


# ---------------- Enrutamiento principal ----------------
if st.session_state.view == "hub":
    mostrar_hub()
else:
    mostrar_barra_lateral()
    mostrar_pagina_actual()
