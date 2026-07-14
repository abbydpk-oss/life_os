import streamlit as st
from datetime import date, timedelta
from database.supabase_client import safe_select, safe_insert
from ai import ai_client

META_LITROS = 2.0
COMIDAS = {"desayuno": "🍳 Desayuno", "almuerzo": "🍲 Almuerzo", "snack": "🍎 Snack", "cena": "🌙 Cena"}


def _hidratacion():
    st.markdown("#### 💧 Hidratación")
    hoy = str(date.today())
    logs_hoy = safe_select("hidratacion_logs", fecha=hoy)
    total_hoy = sum(l.get("litros", 0) for l in logs_hoy)

    pct = min(100, round(100 * total_hoy / META_LITROS))
    st.markdown(
        f'<div class="glass-card">Meta: {META_LITROS} L diarios<br/>'
        f'<div class="progress-track"><div class="progress-fill" style="width:{pct}%;"></div></div>'
        f'{total_hoy:.2f} L / {META_LITROS} L ({pct}%)</div>',
        unsafe_allow_html=True,
    )

    c1, c2, c3 = st.columns(3)
    with c1:
        if st.button("➕ Agregar vaso (250 ml)"):
            safe_insert("hidratacion_logs", {"fecha": hoy, "litros": 0.25})
            st.rerun()
    with c2:
        if st.button("➕ Agregar botella (500 ml)"):
            safe_insert("hidratacion_logs", {"fecha": hoy, "litros": 0.5})
            st.rerun()
    with c3:
        cantidad = st.number_input("Cantidad manual (L)", min_value=0.0, step=0.1, value=0.0)
        if st.button("➕ Agregar") and cantidad > 0:
            safe_insert("hidratacion_logs", {"fecha": hoy, "litros": cantidad})
            st.rerun()

    # Historial semanal
    st.markdown("**Historial de los últimos 7 días**")
    todos = safe_select("hidratacion_logs")
    for i in range(6, -1, -1):
        d = date.today() - timedelta(days=i)
        total_d = sum(l.get("litros", 0) for l in todos if l.get("fecha") == str(d))
        pct_d = min(100, round(100 * total_d / META_LITROS))
        st.markdown(f"{d.strftime('%a %d')}: ", unsafe_allow_html=False)
        st.progress(pct_d / 100)


def _alimentacion():
    st.markdown("#### 🍽️ Alimentación")
    hoy = str(date.today())
    with st.form("nueva_comida", clear_on_submit=True):
        c1, c2 = st.columns(2)
        with c1:
            tipo = st.selectbox("Tiempo de comida", list(COMIDAS.keys()), format_func=lambda k: COMIDAS[k])
        with c2:
            hora = st.time_input("Hora")
        descripcion = st.text_area("¿Qué comiste?")
        pedir_feedback = st.checkbox("Pedir retroalimentación con IA", value=True)
        if st.form_submit_button("Registrar comida") and descripcion:
            evaluacion = None
            if pedir_feedback and ai_client.is_configured():
                try:
                    prompt = (
                        f"Como nutricionista breve y objetivo, da retroalimentación de 1-2 "
                        f"frases sobre esta comida ({COMIDAS[tipo]}): '{descripcion}'. "
                        "No des consejos médicos ni cifras de calorías, solo una observación "
                        "general y constructiva."
                    )
                    evaluacion = ai_client.chat(prompt)
                except Exception as e:
                    evaluacion = f"(No se pudo generar feedback: {e})"
            safe_insert("comidas", {
                "fecha": hoy, "tipo": tipo, "descripcion": descripcion,
                "hora": str(hora), "evaluacion_ia": evaluacion,
            })
            st.rerun()

    comidas_hoy = [c for c in safe_select("comidas") if c.get("fecha") == hoy]
    for c in sorted(comidas_hoy, key=lambda x: x.get("hora") or ""):
        st.markdown(
            f'<div class="glass-card">{COMIDAS.get(c.get("tipo"), c.get("tipo"))} · {c.get("hora")}<br/>'
            f'{c.get("descripcion")}'
            + (f'<br/><i>💬 {c.get("evaluacion_ia")}</i>' if c.get("evaluacion_ia") else "")
            + "</div>",
            unsafe_allow_html=True,
        )


def render():
    tab1, tab2 = st.tabs(["💧 Hidratación", "🍽️ Alimentación"])
    with tab1:
        _hidratacion()
    with tab2:
        _alimentacion()
