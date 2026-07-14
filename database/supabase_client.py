"""
Cliente de conexión a Supabase.
Lee las credenciales SOLO desde variables de entorno (.env).
Nunca escribas la URL o la key directamente en el código.
"""
import os
import streamlit as st
from supabase import create_client, Client
from dotenv import load_dotenv

load_dotenv()

SUPABASE_URL = os.getenv("SUPABASE_URL")
SUPABASE_KEY = os.getenv("SUPABASE_KEY")


@st.cache_resource(show_spinner=False)
def get_client() -> Client:
    """Devuelve un cliente de Supabase cacheado para toda la sesión de la app."""
    if not SUPABASE_URL or not SUPABASE_KEY:
        raise RuntimeError(
            "Faltan SUPABASE_URL y/o SUPABASE_KEY en tu archivo .env. "
            "Copia .env.example a .env y completa tus credenciales."
        )
    return create_client(SUPABASE_URL, SUPABASE_KEY)


def is_configured() -> bool:
    """True si hay credenciales de Supabase presentes (no valida que sean correctas)."""
    return bool(SUPABASE_URL) and bool(SUPABASE_KEY)


def safe_select(table: str, **filters):
    """Select genérico con manejo de errores; devuelve lista vacía si algo falla."""
    try:
        client = get_client()
        query = client.table(table).select("*")
        for key, value in filters.items():
            query = query.eq(key, value)
        response = query.execute()
        return response.data or []
    except Exception as e:
        st.session_state.setdefault("_db_errors", []).append(f"{table}: {e}")
        return []


def safe_insert(table: str, data: dict):
    try:
        client = get_client()
        response = client.table(table).insert(data).execute()
        return response.data
    except Exception as e:
        st.session_state.setdefault("_db_errors", []).append(f"{table} insert: {e}")
        return None


def safe_update(table: str, row_id: str, data: dict, id_column: str = "id"):
    try:
        client = get_client()
        response = client.table(table).update(data).eq(id_column, row_id).execute()
        return response.data
    except Exception as e:
        st.session_state.setdefault("_db_errors", []).append(f"{table} update: {e}")
        return None


def safe_delete(table: str, row_id: str, id_column: str = "id"):
    try:
        client = get_client()
        response = client.table(table).delete().eq(id_column, row_id).execute()
        return response.data
    except Exception as e:
        st.session_state.setdefault("_db_errors", []).append(f"{table} delete: {e}")
        return None
