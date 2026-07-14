import streamlit as st
from datetime import date
from database.supabase_client import safe_select, safe_insert

ESTADOS_ANIMO = {"bien": "😊 Bien", "normal": "😐 Normal", "cansada": "😞 Cansada"}


def render():
    st.markdown("#### 📓 Diario personal")
    hoy = str(date.today())
    ya_registrado_hoy = [d for d in safe_select("diario") if d.get("fecha") == hoy]

    with st.form("nueva_entrada_diario", clear_on_submit=True):
        estado = st.select_slider("¿Cómo te sientes hoy?", list(ESTADOS_ANIMO.keys()),
                                   format_func=lambda k: ESTADOS_ANIMO[k], value="normal")
        c1, c2 = st.columns(2)
        with c1:
            energia = st.slider("Energía", 1, 10, 5)
        with c2:
            estres = st.slider("Estrés", 1, 10, 5)
        contenido = st.text_area("Pensamientos, reflexiones, objetivos del día...", height=150)
        comentario = st.text_input("Comentario corto (opcional)")
        if st.form_submit_button("Guardar entrada") and contenido:
            safe_insert("diario", {
                "fecha": hoy, "contenido": contenido, "estado_animo": estado,
                "energia": energia, "estres": estres, "comentario": comentario,
            })
            st.rerun()

    entradas = safe_select("diario")
    entradas.sort(key=lambda e: e.get("fecha", ""), reverse=True)

    if entradas:
        st.markdown("#### 📈 Evolución reciente")
        recientes = entradas[:14][::-1]
        st.line_chart(
            {
                "Energía": [e.get("energia", 0) for e in recientes],
                "Estrés": [e.get("estres", 0) for e in recientes],
            }
        )

    st.markdown("#### 🗂️ Entradas anteriores")
    for e in entradas:
        with st.expander(f"{ESTADOS_ANIMO.get(e.get('estado_animo'), e.get('estado_animo'))} — {e.get('fecha')}"):
            st.write(e.get("contenido"))
            st.caption(f"Energía: {e.get('energia')}/10 · Estrés: {e.get('estres')}/10")
            if e.get("comentario"):
                st.caption(f"💬 {e.get('comentario')}")
