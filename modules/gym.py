import streamlit as st
from datetime import date, timedelta
from database.supabase_client import safe_select, safe_insert, safe_delete


def render():
    st.markdown("#### 🏋️ Gym Tracker")
    with st.form("nueva_sesion_gym", clear_on_submit=True):
        c1, c2 = st.columns(2)
        with c1:
            fecha_s = st.date_input("Fecha", value=date.today())
            tipo = st.text_input("Tipo de entrenamiento (ej. Piernas, Cardio, Full body)")
        with c2:
            duracion = st.number_input("Duración (minutos)", min_value=0, step=5, value=60)
        ejercicios = st.text_area("Ejercicios realizados")
        notas = st.text_area("Notas")
        if st.form_submit_button("💾 Guardar sesión") and tipo:
            safe_insert("gym_sesiones", {
                "fecha": str(fecha_s), "tipo": tipo, "duracion_minutos": duracion,
                "ejercicios": ejercicios, "notas": notas,
            })
            st.rerun()

    sesiones = safe_select("gym_sesiones")
    sesiones.sort(key=lambda s: s.get("fecha", ""), reverse=True)

    # Estadísticas rápidas
    ultimos_30 = [s for s in sesiones if s.get("fecha", "") >= str(date.today() - timedelta(days=30))]
    c1, c2 = st.columns(2)
    with c1:
        st.metric("Sesiones últimos 30 días", len(ultimos_30))
    with c2:
        minutos_totales = sum(s.get("duracion_minutos", 0) for s in ultimos_30)
        st.metric("Minutos entrenados (30 días)", minutos_totales)

    st.markdown("#### 📅 Historial")
    for s in sesiones:
        with st.expander(f"{s.get('fecha')} — {s.get('tipo')} ({s.get('duracion_minutos')} min)"):
            st.markdown(f"**Ejercicios:** {s.get('ejercicios') or '—'}")
            st.markdown(f"**Notas:** {s.get('notas') or '—'}")
            if st.button("🗑️ Eliminar", key=f"del_gym_{s['id']}"):
                safe_delete("gym_sesiones", s["id"])
                st.rerun()
