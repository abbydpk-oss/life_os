import streamlit as st
from datetime import date
from database.supabase_client import safe_select
from utils.scheduling import (
    dias_restantes, nivel_urgencia, MATERIAS,
    INICIO_PARCIAL, FIN_PARCIAL, FECHA_LIMITE_PREPARACION,
)


def _barra_progreso(materia, porcentaje):
    st.markdown(f"**{materia}**")
    st.markdown(
        f"""
        <div class="progress-track">
            <div class="progress-fill" style="width:{porcentaje}%;"></div>
        </div>
        <div style="text-align:right; font-size:0.85rem; color:var(--text-faint);">{porcentaje}%</div>
        """,
        unsafe_allow_html=True,
    )


def _stat_card(icono, etiqueta, valor, variante):
    st.markdown(
        f"""
        <div class="stat-card stat-card--{variante}">
            <div class="stat-icon">{icono}</div>
            <div class="stat-label">{etiqueta}</div>
            <div class="stat-value">{valor}</div>
        </div>
        """,
        unsafe_allow_html=True,
    )


def render():
    hoy = date.today()
    dias = dias_restantes(hoy)
    urgencia = nivel_urgencia(hoy)

    # ---- Cuenta regresiva y estado general ----
    col1, col2 = st.columns([2, 1])
    with col1:
        st.markdown('<div class="glass-card">', unsafe_allow_html=True)
        st.markdown(f"### 👋 Buenos días, Katherine")
        st.markdown(
            f"Segundo Parcial: **{INICIO_PARCIAL.strftime('%d %b')} – "
            f"{FIN_PARCIAL.strftime('%d %b, %Y')}** · "
            f"Fecha límite de preparación: **{FECHA_LIMITE_PREPARACION.strftime('%d de %B, %Y')}**"
        )
        pill_class = {
            "critico": "pill-urgente", "urgente": "pill-urgente",
            "atencion": "pill-atencion", "normal": "pill-ok",
        }[urgencia]
        etiqueta = {
            "critico": "🔴 MODO CRÍTICO", "urgente": "🟠 MODO URGENTE",
            "atencion": "🟡 ATENCIÓN", "normal": "🟢 EN CONTROL",
        }[urgencia]
        st.markdown(f'<span class="pill {pill_class}">{etiqueta}</span>', unsafe_allow_html=True)
        st.markdown("</div>", unsafe_allow_html=True)

    with col2:
        st.markdown('<div class="glass-card" style="text-align:center;">', unsafe_allow_html=True)
        st.markdown(
            f'<div style="font-size:2.6rem; font-weight:800; color:var(--lo-accent); font-family:\'DM Mono\',monospace;">{max(dias,0)}</div>'
            f'<div style="color:var(--text-soft);">días para preparar</div>',
            unsafe_allow_html=True,
        )
        st.markdown("</div>", unsafe_allow_html=True)

    if urgencia in ("urgente", "critico"):
        st.warning(
            "🔥 Quedan pocos días. Considera activar el **Modo Supervivencia** "
            "en la sección de Estudio.",
            icon="🔥",
        )

    st.markdown("### 📊 Progreso por materia")
    progreso_rows = safe_select("progreso_materia")
    progreso_dict = {row["materia"]: row.get("porcentaje_completado", 0) for row in progreso_rows}

    cols = st.columns(3)
    for i, materia in enumerate(MATERIAS):
        with cols[i]:
            st.markdown('<div class="glass-card">', unsafe_allow_html=True)
            _barra_progreso(materia, progreso_dict.get(materia, 0))
            st.markdown("</div>", unsafe_allow_html=True)

    if not progreso_rows:
        st.caption(
            "ℹ️ Aún no hay datos de progreso. Se calcularán automáticamente a medida "
            "que subas documentos y completes sesiones de estudio, o puedes definirlos "
            "manualmente en la sección Estudio."
        )

    # ---- Estado del día (hábitos rápidos) ----
    st.markdown("### 🌤️ Estado de hoy")
    hidratacion = safe_select("hidratacion_logs", fecha=str(hoy))
    litros_hoy = sum(r.get("litros", 0) for r in hidratacion)
    tareas = safe_select("tareas")
    pendientes_hoy = [t for t in tareas if t.get("estado") != "finalizado"]
    sesiones = safe_select("sesiones_estudio")
    minutos_estudio_hoy = sum(
        s.get("duracion_minutos", 0) for s in sesiones
        if str(s.get("creado_en", "")).startswith(str(hoy))
    )
    errores = safe_select("banco_errores")
    pendientes_repaso = [e for e in errores if not e.get("resuelto")]

    c1, c2, c3, c4 = st.columns(4)
    with c1:
        _stat_card("💧", "Agua", f"{litros_hoy:.1f} L / 2 L", "blue")
    with c2:
        _stat_card("📚", "Estudio hoy", f"{minutos_estudio_hoy // 60}h {minutos_estudio_hoy % 60}m", "violet")
    with c3:
        _stat_card("📝", "Tareas pendientes", len(pendientes_hoy), "amber")
    with c4:
        _stat_card("🧠", "Errores por repasar", len(pendientes_repaso), "pink")

    st.info(
        "💡 Ve a **📂 Mis Documentos (IA)** para subir tu sílabo, quizzes, material de "
        "clase y autónomos — ahí es donde LIFE OS aprende de tu curso real.",
        icon="💡",
    )
