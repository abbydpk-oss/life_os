import streamlit as st
from database.supabase_client import safe_select, safe_insert, safe_update, safe_delete

CATEGORIAS = {
    "anual": "🎯 Meta anual", "vision_board": "🖼️ Vision Board", "libros": "📚 Libro",
    "ielts": "🗣️ IELTS", "idiomas": "🌍 Idioma", "tesis": "🎓 Tesis",
}


def render():
    st.markdown("#### 🎯 Metas y desarrollo personal")

    with st.form("nueva_meta", clear_on_submit=True):
        c1, c2 = st.columns(2)
        with c1:
            categoria = st.selectbox("Categoría", list(CATEGORIAS.keys()), format_func=lambda k: CATEGORIAS[k])
            titulo = st.text_input("Título de la meta")
        with c2:
            fecha_objetivo = st.date_input("Fecha objetivo (opcional)", value=None)
        notas = st.text_area("Notas")
        if st.form_submit_button("➕ Agregar meta") and titulo:
            safe_insert("metas", {
                "titulo": titulo, "categoria": categoria,
                "fecha_objetivo": str(fecha_objetivo) if fecha_objetivo else None,
                "notas": notas,
            })
            st.rerun()

    metas = safe_select("metas")
    for categoria in CATEGORIAS:
        items = [m for m in metas if m.get("categoria") == categoria]
        if not items:
            continue
        st.markdown(f"##### {CATEGORIAS[categoria]}")
        for m in items:
            c1, c2, c3 = st.columns([4, 2, 1])
            with c1:
                st.markdown(f"**{m.get('titulo')}**" + (f" — {m.get('notas')}" if m.get("notas") else ""))
            with c2:
                nuevo_estado = st.selectbox(
                    "Estado", ["pendiente", "en_proceso", "cumplida"],
                    index=["pendiente", "en_proceso", "cumplida"].index(m.get("estado", "pendiente")),
                    key=f"meta_estado_{m['id']}", label_visibility="collapsed",
                )
                if nuevo_estado != m.get("estado"):
                    safe_update("metas", m["id"], {"estado": nuevo_estado})
                    st.rerun()
            with c3:
                if st.button("🗑️", key=f"del_meta_{m['id']}"):
                    safe_delete("metas", m["id"])
                    st.rerun()
