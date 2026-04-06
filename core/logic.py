"""
core/logic.py
Capa de lógica de negocio.
Aquí viven todos los cálculos: GPH, beneficio neto, tendencias, etc.
La interfaz gráfica NO hace cálculos directamente; siempre llama a este módulo.
"""

from core import database as db
from datetime import datetime


# ---------------------------------------------------------------------------
# CÁLCULOS DE RENTABILIDAD
# ---------------------------------------------------------------------------

def calculate_session_gross(session_id: int) -> float:
    """
    Calcula el oro bruto total obtenido en una sesión sumando
    (precio_unitario × cantidad) de todos los items vendidos.
    """
    items = db.get_session_items(session_id)
    total = 0.0
    for item in items:
        last_price = db.get_last_price(item["id"] if "id" in item else 0)
        # Buscamos el precio por nombre si el item no tiene price_history directo
        price = last_price or 0.0
        total += price * item["quantity"]
    return round(total, 2)


def calculate_session_gold_per_hour(session_id: int) -> float:
    """
    Calcula el Oro por Hora (GPH) de una sesión:
    GPH = (oro_neto - gastos) / (duración_en_minutos / 60)
    """
    sessions = db.get_all_sessions()
    session = next((s for s in sessions if s["id"] == session_id), None)
    if not session or session["duration_min"] == 0:
        return 0.0

    gross = calculate_session_gross(session_id)
    expenses = sum(e["amount"] for e in db.get_session_expenses(session_id))
    net = gross - expenses
    hours = session["duration_min"] / 60.0
    return round(net / hours, 2) if hours > 0 else 0.0


def get_session_summary(session_id: int) -> dict:
    """
    Devuelve un diccionario con el resumen completo de una sesión:
    zona, expansión, duración, oro bruto, gastos, oro neto y GPH.
    """
    sessions = db.get_all_sessions()
    session = next((s for s in sessions if s["id"] == session_id), None)
    if not session:
        return {}

    gross = calculate_session_gross(session_id)
    expenses_list = db.get_session_expenses(session_id)
    total_expenses = sum(e["amount"] for e in expenses_list)
    net = round(gross - total_expenses, 2)
    gph = calculate_session_gold_per_hour(session_id)

    return {
        "session_id": session_id,
        "zone": session["zone"],
        "expansion": session["expansion"],
        "duration_min": session["duration_min"],
        "gross_gold": gross,
        "expenses": total_expenses,
        "net_gold": net,
        "gph": gph,
        "created_at": session["created_at"],
    }


# ---------------------------------------------------------------------------
# DASHBOARD
# ---------------------------------------------------------------------------

def get_dashboard_stats() -> dict:
    """
    Agrega estadísticas globales para el dashboard:
    - beneficio_neto_total
    - mejor_sesion (zona + GPH)
    - mejor_item (nombre + oro total generado)
    - total_sesiones
    - total_horas_farmeadas
    """
    all_sessions = db.get_all_sessions()
    total_net = 0.0
    total_minutes = 0
    best_gph = 0.0
    best_session_zone = "—"

    for s in all_sessions:
        summary = get_session_summary(s["id"])
        total_net += summary.get("net_gold", 0)
        total_minutes += s["duration_min"]
        if summary.get("gph", 0) > best_gph:
            best_gph = summary["gph"]
            best_session_zone = s["zone"]

    # El item que más oro ha generado (suma de precio × cantidad vendida)
    price_records = db.get_all_price_history()
    item_totals: dict[str, float] = {}
    for rec in price_records:
        name = rec["item_name"]
        item_totals[name] = item_totals.get(name, 0) + (rec["unit_price"] * rec["quantity_sold"])

    best_item = max(item_totals, key=item_totals.get) if item_totals else "—"
    best_item_gold = round(item_totals.get(best_item, 0), 2)

    return {
        "total_net_gold": round(total_net, 2),
        "total_sessions": len(all_sessions),
        "total_hours": round(total_minutes / 60, 1),
        "best_gph": best_gph,
        "best_zone": best_session_zone,
        "best_item": best_item,
        "best_item_gold": best_item_gold,
    }


# ---------------------------------------------------------------------------
# TENDENCIAS DE PRECIOS
# ---------------------------------------------------------------------------

def get_price_trend(item_id: int) -> str:
    """
    Analiza los últimos 5 registros de precio de un item y devuelve
    '↑ Subiendo', '↓ Bajando' o '→ Estable'.
    """
    history = db.get_price_history(item_id)
    if len(history) < 2:
        return "→ Sin datos"

    last_5 = [h["unit_price"] for h in history[-5:]]
    diffs = [last_5[i + 1] - last_5[i] for i in range(len(last_5) - 1)]
    avg_diff = sum(diffs) / len(diffs)

    if avg_diff > 0.5:
        return "↑ Subiendo"
    elif avg_diff < -0.5:
        return "↓ Bajando"
    else:
        return "→ Estable"


def get_items_with_stats() -> list:
    """
    Devuelve todos los items enriquecidos con:
    - último precio
    - tendencia
    - total de registros de precio
    """
    items = db.get_all_items()
    result = []
    for item in items:
        last_price = db.get_last_price(item["id"])
        trend = get_price_trend(item["id"])
        history = db.get_price_history(item["id"])
        result.append({
            **item,
            "last_price": last_price or 0.0,
            "trend": trend,
            "price_records": len(history),
        })
    return result


# ---------------------------------------------------------------------------
# EXPORTACIÓN CSV
# ---------------------------------------------------------------------------

def export_to_csv(filepath: str) -> int:
    """
    Exporta sesiones, items farmeados, historial de precios y gastos
    a un único archivo CSV con secciones separadas.
    Devuelve el número total de filas escritas.
    """
    import csv

    rows_written = 0

    with open(filepath, "w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)

        # --- SECCIÓN: SESIONES ---
        writer.writerow(["=== SESIONES ==="])
        writer.writerow(["ID", "Zona", "Expansión", "Duración (min)", "Notas", "Fecha"])
        for s in db.get_all_sessions():
            writer.writerow([s["id"], s["zone"], s["expansion"],
                             s["duration_min"], s["notes"], s["created_at"]])
            rows_written += 1

        writer.writerow([])

        # --- SECCIÓN: HISTORIAL DE PRECIOS ---
        writer.writerow(["=== HISTORIAL DE PRECIOS ==="])
        writer.writerow(["ID", "Item", "Expansión", "Precio Neto/Unidad",
                          "Cantidad Vendida", "AH Cut Aplicado", "Fecha"])
        for ph in db.get_all_price_history():
            writer.writerow([ph["id"], ph["item_name"], ph["expansion"],
                             ph["unit_price"], ph["quantity_sold"],
                             "Sí" if ph["ah_cut_applied"] else "No",
                             ph["recorded_at"]])
            rows_written += 1

        writer.writerow([])

        # --- SECCIÓN: GASTOS ---
        writer.writerow(["=== GASTOS ==="])
        writer.writerow(["ID", "Sesión ID", "Descripción", "Cantidad (oro)", "Fecha"])
        for e in db.get_all_expenses():
            writer.writerow([e["id"], e["session_id"], e["description"],
                             e["amount"], e["created_at"]])
            rows_written += 1

    return rows_written
