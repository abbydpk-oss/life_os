import streamlit as st
from database.supabase_client import safe_select
from utils.scheduling import MATERIAS


def render():
    st.markdown(
        '<div class="glass-card">🎓 Vista general de tus materias y entregas. '
        "Para crear o editar tareas, ve a 🗓️ Planificador → pestaña Tareas.</div>",
        unsafe_allow_html=True,
    )
    tareas = safe_select("tareas")
    cols = st.columns(3)
    for i, materia in enumerate(MATERIAS):
        with cols[i]:
            st.markdown(f'<div class="glass-card"><b>{materia}</b></div>', unsafe_allow_html=True)
            t_materia = sorted(
                [t for t in tareas if t.get("materia") == materia],
                key=lambda t: t.get("fecha_entrega") or "9999-99-99",
            )
            if not t_materia:
                st.caption("Sin tareas registradas.")
            for t in t_materia:
                emoji = {"pendiente": "🔴", "en_proceso": "🟡", "finalizado": "🟢"}.get(t.get("estado"), "🔴")
                st.markdown(f"{emoji} {t.get('nombre')} — *{t.get('fecha_entrega')}*")

    st.markdown("---")
    st.markdown("### 🗓️ Cronograma UNACH 2026-1S (referencia)")
    st.caption(
        "Evaluación Segundo Parcial: 27 de julio – 2 de agosto de 2026 · "
        "Evaluaciones de recuperación: 3–7 de agosto de 2026."
    )
