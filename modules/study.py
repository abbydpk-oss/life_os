import random
import streamlit as st
from datetime import date, timedelta
from database.supabase_client import safe_select, safe_insert, safe_update, safe_delete
from ai import ai_client
from utils.scheduling import MATERIAS, modo_examen_activo

DIFICULTAD_EMOJI = {"facil": "🟢", "medio": "🟡", "dificil": "🔴"}


# ---------------------------------------------------------------- Flashcards

_FLIP_CARD_CSS = """
<style>
.flip-card-wrap {
    perspective: 1500px;
    width: 100%;
    margin: 0.5rem 0 1rem 0;
}
.flip-toggle-input { display: none; }
.flip-card-inner {
    position: relative;
    display: block;
    width: 100%;
    height: 300px;
    cursor: pointer;
    transform-style: preserve-3d;
    transition: transform 0.6s cubic-bezier(.4,.2,.2,1);
}
.fc-fullscreen .flip-card-inner { height: 60vh; }
.flip-toggle-input:checked ~ .flip-card-inner { transform: rotateY(180deg); }
.flip-card-front, .flip-card-back {
    position: absolute;
    inset: 0;
    backface-visibility: hidden;
    -webkit-backface-visibility: hidden;
    border-radius: 24px;
    display: flex;
    align-items: center;
    justify-content: center;
    text-align: center;
    padding: 2rem;
    font-size: 1.35rem;
    font-weight: 600;
    line-height: 1.5;
    background: rgba(255,255,255,0.08);
    border: 1px solid rgba(255,255,255,0.18);
    box-shadow: 0 8px 32px rgba(0,0,0,0.18);
    backdrop-filter: blur(14px);
    overflow-y: auto;
}
.fc-fullscreen .flip-card-front, .fc-fullscreen .flip-card-back { font-size: 2rem; }
.flip-card-back {
    transform: rotateY(180deg);
    background: linear-gradient(145deg, rgba(124,108,246,0.25), rgba(236,72,153,0.18));
}
.flip-card-hint {
    text-align: center;
    font-size: 0.8rem;
    opacity: 0.6;
    margin-top: -0.5rem;
}
</style>
"""


def _tab_flashcards():
    fullscreen = st.session_state.get("fc_fullscreen", False)

    if fullscreen:
        # Oculta sidebar, header y las pestañas para dejar solo la flashcard
        st.markdown(
            """<style>
            section[data-testid="stSidebar"] { display: none !important; }
            header[data-testid="stHeader"] { display: none !important; }
            div[data-baseweb="tab-list"] { display: none !important; }
            .glass-header { display: none !important; }
            .block-container { padding: 1.5rem 2rem !important; max-width: 900px !important; }
            </style>""",
            unsafe_allow_html=True,
        )

    st.markdown(_FLIP_CARD_CSS, unsafe_allow_html=True)

    header_c1, header_c2 = st.columns([4, 1])
    with header_c1:
        st.markdown("#### 🃏 Flashcards inteligentes")
    with header_c2:
        if st.button("🗗 Salir" if fullscreen else "⛶ Pantalla completa", key="fc_toggle_fullscreen", use_container_width=True):
            st.session_state["fc_fullscreen"] = not fullscreen
            st.rerun()

    if not fullscreen:
        with st.expander("➕ Crear flashcard manual"):
            with st.form("nueva_flashcard", clear_on_submit=True):
                c1, c2 = st.columns(2)
                with c1:
                    materia = st.selectbox("Materia", MATERIAS, key="fc_materia")
                    tipo = st.selectbox(
                        "Tipo", ["conceptual", "comparativa", "procedimiento", "error", "examen"],
                        key="fc_tipo",
                    )
                with c2:
                    tema = st.text_input("Tema (opcional)", key="fc_tema")
                    dificultad = st.select_slider("Dificultad inicial", ["facil", "medio", "dificil"], value="medio")
                pregunta = st.text_area("Pregunta (frente)")
                respuesta = st.text_area("Respuesta (atrás)")
                if st.form_submit_button("Guardar flashcard") and pregunta and respuesta:
                    safe_insert("flashcards", {
                        "materia": materia, "tema": tema or None, "tipo": tipo,
                        "pregunta": pregunta, "respuesta": respuesta, "dificultad": dificultad,
                    })
                    st.rerun()

        materia_filtro = st.selectbox("Filtrar por materia", ["Todas"] + MATERIAS, key="fc_filtro")
    else:
        materia_filtro = st.session_state.get("fc_filtro", "Todas")

    flashcards = safe_select("flashcards")
    if materia_filtro != "Todas":
        flashcards = [f for f in flashcards if f.get("materia") == materia_filtro]

    if not flashcards:
        st.caption("No hay flashcards todavía. Créalas manualmente o sube material en 📂 Mis Documentos.")
        return

    # Priorizar difíciles automáticamente
    orden_dificultad = {"dificil": 0, "medio": 1, "facil": 2}
    flashcards.sort(key=lambda f: orden_dificultad.get(f.get("dificultad", "medio"), 1))

    if not fullscreen:
        st.caption(f"{len(flashcards)} flashcards · priorizando las difíciles 🔴 primero")

    idx_key = f"fc_idx_{materia_filtro}"
    if idx_key not in st.session_state:
        st.session_state[idx_key] = 0
    idx = st.session_state[idx_key] % len(flashcards)
    card = flashcards[idx]

    # ---- Tarjeta con flip 3D (solo CSS, se voltea al aplastarla, sin recargar) ----
    flip_input_id = f"flip-toggle-{card['id']}"
    st.markdown(
        f"""
        <div class="flip-card-wrap {'fc-fullscreen' if fullscreen else ''}">
          <input type="checkbox" id="{flip_input_id}" class="flip-toggle-input" />
          <label for="{flip_input_id}" class="flip-card-inner">
            <div class="flip-card-front">{card["pregunta"]}</div>
            <div class="flip-card-back">{card["respuesta"]}</div>
          </label>
        </div>
        <div class="flip-card-hint">👆 Toca la tarjeta para voltearla</div>
        """,
        unsafe_allow_html=True,
    )
    st.caption(
        f"{DIFICULTAD_EMOJI.get(card.get('dificultad','medio'))} {card.get('materia')} · "
        f"{card.get('tipo','conceptual')} · {idx + 1}/{len(flashcards)}"
    )

    nav_c1, nav_c2, nav_c3, nav_c4 = st.columns(4)
    with nav_c1:
        if st.button("⬅️ Anterior", use_container_width=True, key=f"fc_prev_{card['id']}"):
            st.session_state[idx_key] -= 1
            st.rerun()
    with nav_c2:
        if st.button("➡️ Siguiente", use_container_width=True, key=f"fc_next_{card['id']}"):
            st.session_state[idx_key] += 1
            st.rerun()
    with nav_c3:
        with st.popover("✏️ Calificar", use_container_width=True):
            for nivel in ["facil", "medio", "dificil"]:
                if st.button(f"{DIFICULTAD_EMOJI[nivel]} {nivel}", key=f"cal_{card['id']}_{nivel}"):
                    safe_update("flashcards", card["id"], {
                        "dificultad": nivel,
                        "veces_revisada": card.get("veces_revisada", 0) + 1,
                        "proxima_revision": str(date.today() + timedelta(days={"facil": 7, "medio": 3, "dificil": 1}[nivel])),
                    })
                    st.session_state[idx_key] += 1
                    st.rerun()
    with nav_c4:
        with st.popover("🛠️ Editar / borrar", use_container_width=True):
            with st.form(f"editar_fc_{card['id']}"):
                e_materia = st.selectbox(
                    "Materia", MATERIAS,
                    index=MATERIAS.index(card["materia"]) if card.get("materia") in MATERIAS else 0,
                    key=f"edit_materia_{card['id']}",
                )
                e_tipo = st.selectbox(
                    "Tipo", ["conceptual", "comparativa", "procedimiento", "error", "examen"],
                    index=["conceptual", "comparativa", "procedimiento", "error", "examen"].index(card.get("tipo", "conceptual"))
                    if card.get("tipo") in ["conceptual", "comparativa", "procedimiento", "error", "examen"] else 0,
                    key=f"edit_tipo_{card['id']}",
                )
                e_tema = st.text_input("Tema", value=card.get("tema") or "", key=f"edit_tema_{card['id']}")
                e_dificultad = st.select_slider(
                    "Dificultad", ["facil", "medio", "dificil"],
                    value=card.get("dificultad", "medio"), key=f"edit_dif_{card['id']}",
                )
                e_pregunta = st.text_area("Pregunta (frente)", value=card["pregunta"], key=f"edit_preg_{card['id']}")
                e_respuesta = st.text_area("Respuesta (atrás)", value=card["respuesta"], key=f"edit_resp_{card['id']}")

                bc1, bc2 = st.columns(2)
                with bc1:
                    guardar = st.form_submit_button("💾 Guardar cambios", use_container_width=True)
                with bc2:
                    borrar = st.form_submit_button("🗑️ Eliminar", use_container_width=True)

                if guardar and e_pregunta and e_respuesta:
                    safe_update("flashcards", card["id"], {
                        "materia": e_materia, "tipo": e_tipo, "tema": e_tema or None,
                        "dificultad": e_dificultad, "pregunta": e_pregunta, "respuesta": e_respuesta,
                    })
                    st.rerun()
                if borrar:
                    safe_delete("flashcards", card["id"])
                    st.rerun()


# ------------------------------------------------------------- Active Recall
def _tab_active_recall():
    st.markdown("#### 🧠 Active Recall Intensivo")
    st.caption("La plataforma pregunta, tú respondes, luego corrige y explica. Nunca verás la respuesta antes de intentar.")

    materia = st.selectbox("Materia", MATERIAS, key="ar_materia")
    tema = st.text_input("Tema específico (opcional, deja vacío para variado)", key="ar_tema")

    if "ar_pregunta" not in st.session_state:
        st.session_state["ar_pregunta"] = None

    if st.button("🎲 Generar nueva pregunta"):
        errores_previos = [
            e["tema"] for e in safe_select("banco_errores", materia=materia) if e.get("tema")
        ]
        try:
            with st.spinner("Generando pregunta..."):
                pregunta = ai_client.generar_pregunta_active_recall(
                    materia, tema or "temas generales del curso", errores_previos
                )
            st.session_state["ar_pregunta"] = pregunta
            st.session_state["ar_respuesta_mostrada"] = False
        except Exception as e:
            st.error(f"No se pudo generar la pregunta: {e}")

    if st.session_state.get("ar_pregunta"):
        st.markdown(f'<div class="flashcard">{st.session_state["ar_pregunta"]}</div>', unsafe_allow_html=True)
        respuesta_usuario = st.text_area("Tu respuesta:", key="ar_respuesta_input")
        if st.button("✅ Corregir mi respuesta"):
            try:
                with st.spinner("Corrigiendo..."):
                    correccion = ai_client.evaluar_respuesta(
                        st.session_state["ar_pregunta"], tema or materia, respuesta_usuario
                    )
                st.markdown(f'<div class="glass-card">{correccion}</div>', unsafe_allow_html=True)
                safe_insert("banco_errores", {
                    "materia": materia, "tema": tema or None,
                    "pregunta": st.session_state["ar_pregunta"],
                    "respuesta_correcta": correccion,
                    "respuesta_usuario": respuesta_usuario,
                    "origen": "active_recall",
                    "resuelto": False,
                })
            except Exception as e:
                st.error(f"No se pudo corregir la respuesta: {e}")


# ----------------------------------------------------------- Examen simulado
def _tab_examen():
    st.markdown("#### 🚨 Modo Examen Simulado")
    if modo_examen_activo():
        st.error("🔴 Estás muy cerca del examen — se recomienda hacer simulacros diarios.", icon="🚨")

    materia = st.selectbox("Materia", MATERIAS, key="ex_materia")
    n_preguntas = st.slider("Número de preguntas del simulacro", 3, 15, 5)

    if st.button("▶️ Iniciar examen simulado"):
        banco = [f for f in safe_select("flashcards", materia=materia)]
        if len(banco) < 1:
            st.warning("No hay suficientes flashcards para esta materia todavía. Sube material o crea flashcards primero.")
        else:
            seleccion = random.sample(banco, min(n_preguntas, len(banco)))
            st.session_state["examen_preguntas"] = seleccion
            st.session_state["examen_respuestas"] = {}
            st.session_state["examen_activo"] = True
            st.session_state["examen_materia"] = materia

    if st.session_state.get("examen_activo"):
        preguntas = st.session_state["examen_preguntas"]
        with st.form("form_examen"):
            for i, p in enumerate(preguntas):
                st.markdown(f"**{i+1}. {p['pregunta']}**")
                st.session_state["examen_respuestas"][p["id"]] = st.text_area(
                    "Tu respuesta", key=f"ex_resp_{p['id']}"
                )
            enviado = st.form_submit_button("📤 Entregar examen")

        if enviado:
            correctas = 0
            st.markdown("### 📊 Resultados")
            for p in preguntas:
                resp_usuario = st.session_state["examen_respuestas"].get(p["id"], "")
                es_similar = resp_usuario.strip().lower() in p["respuesta"].strip().lower() or \
                             p["respuesta"].strip().lower() in resp_usuario.strip().lower()
                if es_similar and resp_usuario.strip():
                    correctas += 1
                    st.success(f"✅ {p['pregunta']}")
                else:
                    st.error(f"❌ {p['pregunta']}\n\n**Respuesta correcta:** {p['respuesta']}")
                    safe_insert("banco_errores", {
                        "materia": st.session_state["examen_materia"],
                        "pregunta": p["pregunta"], "respuesta_correcta": p["respuesta"],
                        "respuesta_usuario": resp_usuario, "origen": "quiz_simulado",
                        "resuelto": False,
                    })
            puntaje = round(100 * correctas / len(preguntas), 1)
            st.metric("Puntaje final", f"{puntaje}%")
            safe_insert("sesiones_estudio", {
                "materia": st.session_state["examen_materia"], "tipo": "examen_simulado",
                "puntaje": puntaje,
            })
            st.session_state["examen_activo"] = False


# ---------------------------------------------------------------- Banco errores
def _tab_banco_errores():
    st.markdown("#### 📕 Banco de Errores")
    errores = safe_select("banco_errores")
    pendientes = [e for e in errores if not e.get("resuelto")]
    if not pendientes:
        st.success("🎉 No tienes errores pendientes por repasar.")
        return
    for e in pendientes:
        with st.container():
            st.markdown(
                f'<div class="glass-card"><b>{e.get("materia")}</b> · {e.get("origen")}<br/>'
                f'<b>Pregunta:</b> {e.get("pregunta")}<br/>'
                f'<b>Respuesta correcta:</b> {e.get("respuesta_correcta")}</div>',
                unsafe_allow_html=True,
            )
            if st.button("✅ Ya lo domino", key=f"resuelto_{e['id']}"):
                safe_update("banco_errores", e["id"], {"resuelto": True})
                st.rerun()


# ---------------------------------------------------------------- Pomodoro
def _tab_pomodoro():
    st.markdown("#### ⏳ Pomodoro")
    c1, c2, c3 = st.columns(3)
    with c1:
        duracion = st.radio("Duración", [25, 50, 0], format_func=lambda d: f"{d} min" if d else "Personalizado", horizontal=True)
    with c2:
        if duracion == 0:
            duracion = st.number_input("Minutos personalizados", min_value=5, max_value=180, value=45)
    with c3:
        materia = st.selectbox("Materia (opcional)", ["", "Cálculo", "Álgebra Lineal", "Programación 1"])

    st.components.v1.html(
        f"""
        <div style="font-family: sans-serif; text-align:center;">
          <div id="timer" style="font-size:3rem; font-weight:800; color:#7c6cf6;">{duracion:02d}:00</div>
          <button id="start" style="padding:8px 20px; border-radius:12px; border:none; background:#7c6cf6; color:white; font-weight:600; cursor:pointer;">▶️ Iniciar</button>
          <button id="reset" style="padding:8px 20px; border-radius:12px; border:none; background:#ec4899; color:white; font-weight:600; cursor:pointer; margin-left:8px;">🔄 Reiniciar</button>
        </div>
        <script>
        let total = {duracion} * 60;
        let remaining = total;
        let interval = null;
        const timerEl = document.getElementById('timer');
        function render() {{
            const m = Math.floor(remaining/60).toString().padStart(2,'0');
            const s = (remaining%60).toString().padStart(2,'0');
            timerEl.textContent = m + ':' + s;
        }}
        document.getElementById('start').onclick = function() {{
            if (interval) return;
            interval = setInterval(function() {{
                if (remaining > 0) {{ remaining--; render(); }}
                else {{ clearInterval(interval); interval=null; timerEl.textContent='✅ ¡Listo!'; }}
            }}, 1000);
        }};
        document.getElementById('reset').onclick = function() {{
            clearInterval(interval); interval=null; remaining = total; render();
        }};
        </script>
        """,
        height=160,
    )
    if st.button("💾 Registrar sesión Pomodoro completada"):
        safe_insert("pomodoro_sesiones", {"duracion_minutos": duracion, "materia": materia or None})
        st.success("Sesión registrada.")


def render():
    tab1, tab2, tab3, tab4, tab5 = st.tabs(
        ["🃏 Flashcards", "🧠 Active Recall", "🚨 Examen Simulado", "📕 Banco de Errores", "⏳ Pomodoro"]
    )
    with tab1:
        _tab_flashcards()
    with tab2:
        _tab_active_recall()
    with tab3:
        _tab_examen()
    with tab4:
        _tab_banco_errores()
    with tab5:
        _tab_pomodoro()
