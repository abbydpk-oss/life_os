import streamlit as st
from datetime import date
from database.supabase_client import safe_select, safe_insert, safe_update, safe_delete

RUTINAS_DEFAULT = {
    "manana": [
        "Despertar", "Tender cama", "Lavar cara", "Bañarme", "Higiene dental",
        "Skincare mañana", "Vestirme", "Preparar mochila", "Preparar comida/lunch",
        "Desayunar", "Revisar objetivos del día",
    ],
    "noche": [
        "Cena", "Skincare noche", "Preparar ropa del día siguiente", "Preparar mochila",
        "Revisar pendientes", "Lectura", "Diario personal", "Dormir a la hora establecida",
    ],
    "hair_care": ["Lavado cabello", "Mascarilla capilar", "Aceite/tratamiento"],
    "skincare": ["Limpieza", "Hidratación", "Protector solar", "Mascarilla facial", "Exfoliación"],
    "personal_care": ["Uñas", "Ducha", "Hidratación corporal"],
}

TITULOS = {
    "manana": "🌅 Rutina Mañana", "noche": "🌙 Rutina Noche",
    "hair_care": "💆 Hair Care", "skincare": "✨ Skincare", "personal_care": "🧴 Personal Care",
}


def _asegurar_habitos_creados():
    """Crea en la BD los hábitos default si todavía no existen (solo la primera vez)."""
    existentes = safe_select("habitos")
    if existentes:
        return
    for categoria, nombres in RUTINAS_DEFAULT.items():
        for nombre in nombres:
            safe_insert("habitos", {"nombre": nombre, "categoria": categoria})


def _checklist(categoria):
    hoy = str(date.today())
    habitos = [h for h in safe_select("habitos") if h.get("categoria") == categoria and h.get("activo", True)]
    logs = {l["habito_id"]: l for l in safe_select("habito_logs", fecha=hoy)}

    st.markdown(f"#### {TITULOS[categoria]}")
    completados = 0
    for h in habitos:
        log = logs.get(h["id"])
        marcado = log.get("completado", False) if log else False
        nuevo_valor = st.checkbox(h["nombre"], value=marcado, key=f"chk_{categoria}_{h['id']}")
        if nuevo_valor != marcado:
            if log:
                safe_update("habito_logs", log["id"], {"completado": nuevo_valor})
            else:
                safe_insert("habito_logs", {"habito_id": h["id"], "fecha": hoy, "completado": nuevo_valor})
            st.rerun()
        if nuevo_valor:
            completados += 1

    if habitos:
        pct = round(100 * completados / len(habitos))
        st.markdown(
            f'<div class="progress-track"><div class="progress-fill" style="width:{pct}%;"></div></div>',
            unsafe_allow_html=True,
        )
        st.caption(f"{completados}/{len(habitos)} completados hoy ({pct}%)")


def render():
    _asegurar_habitos_creados()

    with st.expander("➕ Agregar hábito personalizado"):
        with st.form("nuevo_habito", clear_on_submit=True):
            nombre = st.text_input("Nombre del hábito")
            categoria = st.selectbox("Categoría", list(TITULOS.keys()), format_func=lambda k: TITULOS[k])
            if st.form_submit_button("Agregar") and nombre:
                safe_insert("habitos", {"nombre": nombre, "categoria": categoria})
                st.rerun()

    tabs = st.tabs([TITULOS[c] for c in TITULOS])
    for tab, categoria in zip(tabs, TITULOS.keys()):
        with tab:
            _checklist(categoria)

    st.markdown("---")
    st.markdown("### ⏰ Recordatorios")
    with st.form("nuevo_recordatorio", clear_on_submit=True):
        c1, c2, c3 = st.columns(3)
        with c1:
            titulo = st.text_input("Recordatorio (ej. Aplicar mascarilla cabello)")
        with c2:
            fecha_r = st.date_input("Fecha")
        with c3:
            hora_r = st.time_input("Hora")
        repeticion = st.selectbox("Repetición", ["ninguna", "diario", "semanal", "mensual"])
        if st.form_submit_button("➕ Crear recordatorio") and titulo:
            safe_insert("recordatorios", {
                "titulo": titulo, "fecha": str(fecha_r), "hora": str(hora_r), "repeticion": repeticion,
            })
            st.rerun()

    recordatorios = [r for r in safe_select("recordatorios") if r.get("activo", True)]
    for r in recordatorios:
        c1, c2 = st.columns([5, 1])
        with c1:
            st.markdown(f"🔔 **{r.get('titulo')}** — {r.get('fecha')} {r.get('hora') or ''} ({r.get('repeticion')})")
        with c2:
            if st.button("✖️", key=f"del_rec_{r['id']}"):
                safe_delete("recordatorios", r["id"])
                st.rerun()
