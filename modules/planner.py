import streamlit as st
from datetime import date
from database.supabase_client import safe_select, safe_insert, safe_update, safe_delete
from utils.scheduling import (
    distribuir_prioridad, horas_estudio_disponibles_hoy, dias_restantes,
    modo_supervivencia_activo, MATERIAS, HORARIO_SEMANAL,
)

DIAS_SEMANA = ["Lunes", "Martes", "Miércoles", "Jueves", "Viernes", "Sábado", "Domingo"]


def _plan_del_dia():
    progreso_rows = safe_select("progreso_materia")
    progreso_dict = {r["materia"]: r.get("porcentaje_completado", 0) for r in progreso_rows}
    for m in MATERIAS:
        progreso_dict.setdefault(m, 0)

    plan = distribuir_prioridad(progreso_dict)
    st.markdown("#### 🎯 Qué estudiar hoy")
    for item in plan:
        color = {"alta": "pill-urgente", "media": "pill-atencion", "baja": "pill-ok"}[item["prioridad"]]
        st.markdown(
            f"""
            <div class="glass-card">
                <b>{item['materia']}</b>
                <span class="pill {color}">prioridad {item['prioridad']}</span><br/>
                Progreso actual: {item['progreso']}% ·
                Tiempo sugerido hoy: <b>{item['horas_sugeridas_hoy']} h</b>
            </div>
            """,
            unsafe_allow_html=True,
        )


def _horario_semanal():
    st.markdown("#### 🗓️ Tu horario semanal")
    hoy_idx = date.today().weekday()
    for idx, nombre in enumerate(DIAS_SEMANA):
        bloques = HORARIO_SEMANAL.get(idx, [])
        destacado = "border: 2px solid var(--lo-accent);" if idx == hoy_idx else ""
        filas = "".join(
            f"<div>🕐 {ini}–{fin} · {label}</div>" for ini, fin, label in bloques
        )
        st.markdown(
            f'<div class="glass-card" style="{destacado}"><b>{nombre}</b>{filas}</div>',
            unsafe_allow_html=True,
        )


def _modo_supervivencia():
    st.markdown("#### 🔥 Modo Supervivencia")
    dias = dias_restantes()
    if modo_supervivencia_activo():
        st.error(
            f"⏰ Quedan **{max(dias,0)} días**. Plan de supervivencia activado: "
            "elimina lo secundario, enfócate solo en lo de mayor probabilidad de examen.",
            icon="🔥",
        )
        progreso_rows = safe_select("progreso_materia")
        progreso_dict = {r["materia"]: r.get("porcentaje_completado", 0) for r in progreso_rows}
        materia_critica = min(MATERIAS, key=lambda m: progreso_dict.get(m, 0))
        st.markdown(
            f"""
            <div class="glass-card">
            <b>Si solo tienes {max(dias,0)} días, estudia esto primero:</b>
            <ol>
              <li>Repasa el <b>Banco de Errores</b> de <b>{materia_critica}</b> (la materia con menor progreso).</li>
              <li>Haz una sesión de <b>Active Recall</b> de 45–60 min por materia, empezando por {materia_critica}.</li>
              <li>Corre un <b>Examen Simulado</b> corto para medir qué tan lista estás.</li>
              <li>Evita leer teoría pasiva: prioriza preguntas y ejercicios.</li>
            </ol>
            </div>
            """,
            unsafe_allow_html=True,
        )
        if st.button("🚨 Ir a Modo Examen / Active Recall"):
            st.session_state["_ir_a_study_tab"] = "examen"
            st.info("Ve a la sección **📚 Estudio (Study Mode)** → pestaña Examen Simulado.")
    else:
        st.success(f"Vas a tiempo. Quedan {max(dias,0)} días para tu fecha límite de preparación.", icon="✅")


def _tareas():
    st.markdown("#### ✅ Tareas / Entregas de la universidad")
    with st.form("nueva_tarea", clear_on_submit=True):
        c1, c2, c3 = st.columns(3)
        with c1:
            materia = st.selectbox("Materia", MATERIAS + ["Otra"])
        with c2:
            nombre = st.text_input("Nombre de la tarea")
        with c3:
            fecha_entrega = st.date_input("Fecha de entrega")
        prioridad = st.select_slider("Prioridad", ["baja", "media", "alta"], value="media")
        if st.form_submit_button("➕ Agregar tarea") and nombre:
            safe_insert("tareas", {
                "materia": materia, "nombre": nombre,
                "fecha_entrega": str(fecha_entrega), "prioridad": prioridad,
                "estado": "pendiente",
            })
            st.rerun()

    tareas = safe_select("tareas")
    tareas = sorted(tareas, key=lambda t: t.get("fecha_entrega") or "9999-99-99")
    emoji_estado = {"pendiente": "🔴", "en_proceso": "🟡", "finalizado": "🟢"}
    for t in tareas:
        c1, c2, c3, c4 = st.columns([4, 2, 2, 1])
        with c1:
            st.markdown(f"{emoji_estado.get(t.get('estado'),'🔴')} **{t.get('nombre')}** · {t.get('materia')}")
        with c2:
            st.caption(f"Entrega: {t.get('fecha_entrega')}")
        with c3:
            nuevo_estado = st.selectbox(
                "Estado", ["pendiente", "en_proceso", "finalizado"],
                index=["pendiente", "en_proceso", "finalizado"].index(t.get("estado", "pendiente")),
                key=f"estado_{t['id']}", label_visibility="collapsed",
            )
            if nuevo_estado != t.get("estado"):
                safe_update("tareas", t["id"], {"estado": nuevo_estado})
                st.rerun()
        with c4:
            if st.button("🗑️", key=f"del_tarea_{t['id']}"):
                safe_delete("tareas", t["id"])
                st.rerun()


def render():
    st.markdown('<div class="glass-card">', unsafe_allow_html=True)
    st.markdown(f"⏱️ Hoy tienes **{horas_estudio_disponibles_hoy()} horas** de estudio disponibles según tu horario.")
    st.markdown("</div>", unsafe_allow_html=True)

    tab1, tab2, tab3, tab4 = st.tabs(["🎯 Plan de hoy", "🗓️ Horario semanal", "🔥 Supervivencia", "✅ Tareas"])
    with tab1:
        _plan_del_dia()
    with tab2:
        _horario_semanal()
    with tab3:
        _modo_supervivencia()
    with tab4:
        _tareas()
