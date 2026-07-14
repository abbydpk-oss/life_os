"""
Cliente para la API de Groq (GroqCloud — api.groq.com).

NOTA IMPORTANTE: "Groq" (esta empresa, inferencia ultra rápida de modelos
open-weight como Llama y GPT-OSS) es DISTINTO de "Grok" (el modelo de xAI/
Elon Musk). Este proyecto usa Groq, que es lo que confirmaste.

La API de Groq es compatible con el formato de OpenAI, así que se usa un
wrapper simple con `requests` sobre /openai/v1/chat/completions.

IMPORTANTE:
- La key se lee SIEMPRE desde la variable de entorno GROQ_API_KEY (.env).
- Nunca se imprime ni se hardcodea la key en el código.
- Modelo por defecto: "openai/gpt-oss-120b" (buena calidad, 131K contexto,
  soporta JSON mode). Si Groq retira este modelo en el futuro, revisa
  https://console.groq.com/docs/models y ajusta GROQ_MODEL en tu .env.
"""
import os
import json
import requests
import streamlit as st
from dotenv import load_dotenv

load_dotenv()

GROQ_API_KEY = os.getenv("GROQ_API_KEY")
GROQ_MODEL = os.getenv("GROQ_MODEL", "openai/gpt-oss-120b")
GROQ_BASE_URL = "https://api.groq.com/openai/v1/chat/completions"


def is_configured() -> bool:
    return bool(GROQ_API_KEY)


def _call_groq(messages, temperature=0.3, max_tokens=2000, json_mode=False):
    """Llamada base a la API de Groq. Lanza excepción si falla."""
    if not GROQ_API_KEY:
        raise RuntimeError(
            "Falta GROQ_API_KEY en tu archivo .env. Consigue tu key en "
            "https://console.groq.com/keys y agrégala a .env"
        )

    headers = {
        "Authorization": f"Bearer {GROQ_API_KEY}",
        "Content-Type": "application/json",
    }
    payload = {
        "model": GROQ_MODEL,
        "messages": messages,
        "temperature": temperature,
        "max_tokens": max_tokens,
    }
    if json_mode:
        payload["response_format"] = {"type": "json_object"}

    response = requests.post(GROQ_BASE_URL, headers=headers, json=payload, timeout=90)
    response.raise_for_status()
    data = response.json()
    return data["choices"][0]["message"]["content"]


def chat(user_message: str, system_prompt: str = None, history: list = None):
    """Conversación libre — usada por el Asistente Virtual."""
    messages = []
    if system_prompt:
        messages.append({"role": "system", "content": system_prompt})
    if history:
        messages.extend(history)
    messages.append({"role": "user", "content": user_message})
    return _call_groq(messages, temperature=0.5, max_tokens=1500)


def analizar_documento(texto: str, materia: str, tipo_documento: str, subtipo: str = None):
    """
    Analiza el contenido extraído de un documento académico (sílabo, material de
    clase, quiz, transcripción de grabación o autónomo) y devuelve un JSON
    estructurado listo para poblar la base de datos.

    NO inventa información: si el texto no alcanza para responder algo,
    debe indicarlo explícitamente en vez de fabricar contenido.
    """
    system_prompt = (
        "Eres un tutor universitario experto que analiza material académico real "
        "proporcionado por el estudiante. NUNCA inventes datos, fechas, fórmulas ni "
        "citas que no estén respaldadas por el texto entregado. Si algo no está claro "
        "en el texto, indícalo en vez de inventarlo. Responde ÚNICAMENTE con un JSON "
        "válido, sin texto adicional, sin markdown, sin backticks."
    )

    instrucciones_por_tipo = {
        "silabo": (
            "Extrae: unidades (lista), temas evaluables por unidad, y una lista de "
            "'contenidos_clave'. Formato JSON: "
            '{"unidades": [{"unidad": "", "temas": [""]}], "contenidos_clave": [""]}'
        ),
        "material_clase": (
            "Extrae conceptos clave, genera un resumen breve, y propone 5-10 flashcards "
            "basadas ÚNICAMENTE en este contenido. Formato JSON: "
            '{"conceptos": [""], "resumen": "", "flashcards": '
            '[{"pregunta": "", "respuesta": "", "tipo": "conceptual|comparativa|procedimiento"}]}'
        ),
        "quiz": (
            "Identifica preguntas, detecta temas frecuentes, y estima el nivel de "
            "profundidad requerido. Formato JSON: "
            '{"preguntas_detectadas": [{"pregunta": "", "respuesta_si_esta": ""}], '
            '"temas_frecuentes": [""], "nivel_profundidad": "basico|intermedio|avanzado"}'
        ),
        "grabacion": (
            "A partir de la transcripción, identifica qué ejercicios explicó el "
            "profesor y qué métodos/procedimientos usó. Formato JSON: "
            '{"ejercicios_explicados": [""], "metodos_usados": [""], "procedimientos_clave": [""]}'
        ),
        "autonomo": (
            "Analiza este autónomo y genera una guía de estudio completa SIN dar "
            "solo la respuesta final: tema evaluado, conocimientos previos necesarios, "
            "lógica del ejercicio, procedimiento paso a paso explicando el porqué de "
            "cada operación, errores comunes, y un ejercicio similar (nuevo, inventado "
            "por ti pero del mismo tipo) para practicar. Formato JSON: "
            '{"tema": "", "objetivo": "", "conceptos_necesarios": "", '
            '"explicacion_paso_a_paso": "", "error_frecuente": "", "ejercicio_similar": "", '
            '"nivel_dificultad": 1}'
        ),
    }

    instruccion = instrucciones_por_tipo.get(
        tipo_documento,
        'Resume el contenido y extrae los puntos clave. Formato JSON: {"resumen": "", "puntos_clave": [""]}',
    )

    user_prompt = (
        f"Materia: {materia}\n"
        f"Tipo de documento: {tipo_documento}"
        + (f" ({subtipo})" if subtipo else "")
        + f"\n\nInstrucción: {instruccion}\n\n"
        f"Contenido del documento (texto extraído):\n---\n{texto[:15000]}\n---"
    )

    raw = _call_groq(
        [
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": user_prompt},
        ],
        temperature=0.2,
        max_tokens=3000,
        json_mode=True,
    )

    try:
        return json.loads(raw)
    except json.JSONDecodeError:
        # Fallback por si el modelo agrega texto extra pese a la instrucción
        start = raw.find("{")
        end = raw.rfind("}")
        if start != -1 and end != -1:
            try:
                return json.loads(raw[start : end + 1])
            except json.JSONDecodeError:
                pass
        return {"error": "No se pudo parsear la respuesta de la IA", "raw": raw}


def generar_pregunta_active_recall(materia: str, tema: str, historial_errores: list = None):
    """Genera una pregunta de active recall basada en el material ya cargado."""
    contexto_errores = ""
    if historial_errores:
        contexto_errores = (
            "Prioriza temas donde el estudiante ha fallado antes: "
            + "; ".join(historial_errores[:10])
        )
    prompt = (
        f"Genera UNA pregunta de active recall (sin la respuesta) sobre '{tema}' "
        f"de la materia {materia}. {contexto_errores} "
        "Responde solo con la pregunta, sin numeración ni comillas."
    )
    return _call_groq(
        [{"role": "user", "content": prompt}], temperature=0.6, max_tokens=200
    )


def evaluar_respuesta(pregunta: str, respuesta_correcta_o_contexto: str, respuesta_usuario: str):
    """Corrige una respuesta de active recall y explica el error si lo hay."""
    prompt = (
        f"Pregunta: {pregunta}\n"
        f"Contexto/respuesta esperada: {respuesta_correcta_o_contexto}\n"
        f"Respuesta del estudiante: {respuesta_usuario}\n\n"
        "Evalúa si la respuesta del estudiante es correcta, parcialmente correcta o "
        "incorrecta. Explica claramente el porqué y qué le falta o qué error cometió. "
        "Sé directo pero constructivo. Responde en español, máximo 150 palabras."
    )
    return _call_groq([{"role": "user", "content": prompt}], temperature=0.3, max_tokens=400)
