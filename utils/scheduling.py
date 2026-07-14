"""
Lógica del planificador inteligente: horario semanal fijo, cuenta regresiva
al examen y activación automática de Modo Supervivencia / Modo Urgente.

Los bloques de horario están basados en la rutina que compartiste. Puedes
editarlos aquí mismo si tu horario cambia de semestre.
"""
from datetime import date, datetime, timedelta

# Fecha límite de preparación y ventana del Segundo Parcial (editable)
FECHA_LIMITE_PREPARACION = date(2026, 7, 26)   # domingo
INICIO_PARCIAL = date(2026, 7, 27)
FIN_PARCIAL = date(2026, 8, 2)

# Horario semanal fijo (lunes=0 ... domingo=6)
HORARIO_SEMANAL = {
    0: [("09:00", "12:00", "IELTS"), ("13:00", "14:30", "Gym"),
        ("14:30", "18:00", "Estudio"), ("18:00", "22:00", "IELTS")],
    1: [("09:00", "12:00", "IELTS"), ("13:00", "18:00", "Estudio"),
        ("18:00", "22:00", "IELTS")],
    2: [("09:00", "12:00", "IELTS"), ("13:00", "14:30", "Gym"),
        ("14:30", "18:00", "Estudio"), ("18:00", "22:00", "IELTS")],
    3: [("09:00", "12:00", "IELTS"), ("13:00", "18:00", "Estudio"),
        ("18:00", "22:00", "IELTS")],
    4: [("09:00", "12:00", "IELTS"), ("13:00", "14:30", "Gym"),
        ("14:30", "18:00", "Estudio"), ("18:00", "22:00", "IELTS")],
    5: [("09:00", "18:00", "Estudio (fin de semana, más disponibilidad)")],
    6: [("09:00", "18:00", "Estudio (fin de semana, más disponibilidad)")],
}

MATERIAS = ["Cálculo", "Álgebra Lineal", "Programación 1"]


def dias_restantes(hoy: date = None) -> int:
    hoy = hoy or date.today()
    return (FECHA_LIMITE_PREPARACION - hoy).days


def horas_estudio_disponibles_hoy(hoy: date = None) -> float:
    hoy = hoy or date.today()
    bloques = HORARIO_SEMANAL.get(hoy.weekday(), [])
    total_minutos = 0
    for inicio, fin, etiqueta in bloques:
        if "Estudio" in etiqueta:
            h1 = datetime.strptime(inicio, "%H:%M")
            h2 = datetime.strptime(fin, "%H:%M")
            total_minutos += (h2 - h1).seconds / 60
    return round(total_minutos / 60, 1)


def horas_estudio_restantes_hasta_limite(hoy: date = None) -> float:
    hoy = hoy or date.today()
    total = 0.0
    dias = dias_restantes(hoy)
    for i in range(max(dias, 0) + 1):
        d = hoy + timedelta(days=i)
        total += horas_estudio_disponibles_hoy(d)
    return round(total, 1)


def nivel_urgencia(hoy: date = None) -> str:
    """Devuelve: normal | atencion | urgente | critico"""
    dias = dias_restantes(hoy)
    if dias <= 0:
        return "critico"
    elif dias <= 3:
        return "urgente"
    elif dias <= 7:
        return "atencion"
    return "normal"


def modo_supervivencia_activo(hoy: date = None) -> bool:
    return nivel_urgencia(hoy) in ("urgente", "critico")


def modo_examen_activo(hoy: date = None) -> bool:
    return nivel_urgencia(hoy) in ("critico",) or dias_restantes(hoy) <= 2


def distribuir_prioridad(progreso_por_materia: dict) -> list:
    """
    Recibe {"Cálculo": 60, "Álgebra Lineal": 80, "Programación 1": 50} (porcentaje)
    y devuelve una lista de materias ordenadas de mayor a menor prioridad
    (menor progreso = mayor prioridad), con horas sugeridas para HOY.
    """
    horas_hoy = horas_estudio_disponibles_hoy()
    materias_ordenadas = sorted(
        MATERIAS, key=lambda m: progreso_por_materia.get(m, 0)
    )
    # Pesos: la materia con menor progreso recibe más tiempo
    pesos = [3, 2, 1]  # primera materia recibe más peso relativo
    total_peso = sum(pesos[: len(materias_ordenadas)])
    resultado = []
    for materia, peso in zip(materias_ordenadas, pesos):
        horas_sugeridas = round(horas_hoy * (peso / total_peso), 1) if horas_hoy else 0
        resultado.append(
            {
                "materia": materia,
                "progreso": progreso_por_materia.get(materia, 0),
                "horas_sugeridas_hoy": horas_sugeridas,
                "prioridad": "alta" if progreso_por_materia.get(materia, 0) < 50 else
                             "media" if progreso_por_materia.get(materia, 0) < 80 else "baja",
            }
        )
    return resultado
