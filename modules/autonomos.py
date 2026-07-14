import streamlit as st
from database.supabase_client import safe_select, safe_insert, safe_update, safe_delete
from utils.scheduling import MATERIAS

ESTADOS = {"pendiente": "🔴", "en_proceso": "🟡", "dominado": "🟢"}


def render():
    st.markdown(
        '<div class="glass-card">🧩 Cada autónomo se convierte en una ficha completa: '
        "tema, conocimientos previos, lógica del ejercicio, procedimiento paso a paso "
        "y un ejercicio similar para practicar. Sube el PDF/imagen del autónomo en "
        "📂 Mis Documentos y aquí se generará automáticamente.</div>",
        unsafe_allow_html=True,
    )

    with st.expander("➕ Agregar autónomo manualmente (sin IA)"):
        with st.form("nuevo_autonomo", clear_on_submit=True):
            c1, c2 = st.columns(2)
            with c1:
                materia = st.selectbox("Materia", MATERIAS)
                nombre = st.text_input("Nombre del autónomo")
            with c2:
                nivel = st.slider("Nivel de dificultad", 1, 5, 3)
            tema = st.text_input("Tema")
            objetivo = st.text_area("Objetivo")
            conceptos = st.text_area("Conceptos necesarios")
            explicacion = st.text_area("Explicación paso a paso")
            error_frecuente = st.text_area("Error frecuente")
            ejercicio_similar = st.text_area("Ejercicio similar para practicar")
            if st.form_submit_button("Guardar") and nombre:
                safe_insert("autonomos", {
                    "materia": materia, "nombre": nombre, "tema": tema,
                    "objetivo": objetivo, "conceptos_necesarios": conceptos,
                    "explicacion_paso_a_paso": explicacion,
                    "error_frecuente": error_frecuente,
                    "ejercicio_similar": ejercicio_similar,
                    "nivel_dificultad": nivel,
                })
                st.rerun()

    materia_filtro = st.selectbox("Filtrar por materia", ["Todas"] + MATERIAS)
    autonomos = safe_select("autonomos")
    if materia_filtro != "Todas":
        autonomos = [a for a in autonomos if a.get("materia") == materia_filtro]

    if not autonomos:
        st.caption("No hay autónomos registrados todavía.")
        return

    for a in autonomos:
        estrellas = "⭐" * int(a.get("nivel_dificultad") or 3)
        with st.expander(f"{ESTADOS.get(a.get('estado'),'🔴')} {a.get('nombre')} — {a.get('materia')} {estrellas}"):
            st.markdown(f"**Tema:** {a.get('tema') or '—'}")
            st.markdown(f"**Objetivo:** {a.get('objetivo') or '—'}")
            st.markdown(f"**Conceptos necesarios:** {a.get('conceptos_necesarios') or '—'}")
            st.markdown(f"**Explicación paso a paso:**\n\n{a.get('explicacion_paso_a_paso') or '—'}")
            st.markdown(f"**Error frecuente a evitar:** {a.get('error_frecuente') or '—'}")
            st.markdown(f"**Ejercicio similar para practicar:**\n\n{a.get('ejercicio_similar') or '—'}")

            c1, c2 = st.columns(2)
            with c1:
                nuevo_estado = st.selectbox(
                    "Estado", list(ESTADOS.keys()),
                    index=list(ESTADOS.keys()).index(a.get("estado", "pendiente")),
                    key=f"est_auto_{a['id']}",
                )
                if nuevo_estado != a.get("estado"):
                    safe_update("autonomos", a["id"], {"estado": nuevo_estado})
                    st.rerun()
            with c2:
                if st.button("🗑️ Eliminar", key=f"del_auto_{a['id']}"):
                    safe_delete("autonomos", a["id"])
                    st.rerun()
