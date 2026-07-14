import streamlit as st
from datetime import date
from database.supabase_client import safe_select, safe_insert, safe_delete

CATEGORIAS_GASTO = ["Comida", "Transporte", "Universidad", "Salud", "Ocio", "Suscripciones", "Otro"]
CATEGORIAS_INGRESO = ["Mensualidad familiar", "Trabajo", "Beca", "Otro"]


def render():
    st.markdown("#### 💰 Finanzas personales")

    with st.form("nuevo_movimiento", clear_on_submit=True):
        c1, c2, c3 = st.columns(3)
        with c1:
            tipo = st.selectbox("Tipo", ["gasto", "ingreso"])
        with c2:
            categoria = st.selectbox(
                "Categoría", CATEGORIAS_GASTO if tipo == "gasto" else CATEGORIAS_INGRESO
            )
        with c3:
            monto = st.number_input("Monto ($)", min_value=0.0, step=0.5)
        descripcion = st.text_input("Descripción (opcional)")
        fecha_m = st.date_input("Fecha", value=date.today())
        if st.form_submit_button("💾 Registrar") and monto > 0:
            safe_insert("finanzas", {
                "fecha": str(fecha_m), "tipo": tipo, "categoria": categoria,
                "monto": monto, "descripcion": descripcion,
            })
            st.rerun()

    movimientos = safe_select("finanzas")
    ingresos = sum(m["monto"] for m in movimientos if m.get("tipo") == "ingreso")
    gastos = sum(m["monto"] for m in movimientos if m.get("tipo") == "gasto")
    balance = ingresos - gastos

    c1, c2, c3 = st.columns(3)
    c1.metric("Ingresos totales", f"${ingresos:,.2f}")
    c2.metric("Gastos totales", f"${gastos:,.2f}")
    c3.metric("Balance", f"${balance:,.2f}")

    if movimientos:
        st.markdown("#### 📊 Gastos por categoría")
        por_categoria = {}
        for m in movimientos:
            if m.get("tipo") == "gasto":
                por_categoria[m["categoria"]] = por_categoria.get(m["categoria"], 0) + m["monto"]
        if por_categoria:
            st.bar_chart(por_categoria)

    st.markdown("#### 🧾 Movimientos recientes")
    for m in sorted(movimientos, key=lambda x: x.get("fecha", ""), reverse=True)[:30]:
        signo = "+" if m.get("tipo") == "ingreso" else "-"
        color = "green" if m.get("tipo") == "ingreso" else "red"
        c1, c2 = st.columns([5, 1])
        with c1:
            st.markdown(
                f":{color}[{signo}${m['monto']:,.2f}] · {m.get('categoria')} · {m.get('fecha')} "
                f"— {m.get('descripcion') or ''}"
            )
        with c2:
            if st.button("🗑️", key=f"del_fin_{m['id']}"):
                safe_delete("finanzas", m["id"])
                st.rerun()
