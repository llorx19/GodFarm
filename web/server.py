"""
web/server.py
Servidor Flask para la versión web de GodFarm.
Expone la misma lógica de core/ como una API REST JSON.
"""

import sys
import os
import io
import csv

# Asegurar que el directorio raíz del proyecto esté en el path
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from flask import Flask, jsonify, request, send_from_directory, Response
from core import database as db
from core import logic

app = Flask(__name__, static_folder="static", static_url_path="")

# ---------------------------------------------------------------------------
# FRONTEND
# ---------------------------------------------------------------------------

@app.route("/")
def index():
    return send_from_directory(app.static_folder, "index.html")


# ---------------------------------------------------------------------------
# DASHBOARD
# ---------------------------------------------------------------------------

@app.route("/api/dashboard")
def api_dashboard():
    return jsonify(logic.get_dashboard_stats())


# ---------------------------------------------------------------------------
# ITEMS
# ---------------------------------------------------------------------------

@app.route("/api/items", methods=["GET"])
def api_get_items():
    return jsonify(logic.get_items_with_stats())


@app.route("/api/items", methods=["POST"])
def api_add_item():
    data = request.json or {}
    name     = (data.get("name") or "").strip()
    expansion = data.get("expansion", "Unknown")
    category  = data.get("category", "Other")

    if not name:
        return jsonify({"error": "El nombre es obligatorio."}), 400

    try:
        item_id = db.add_item(name, expansion, category)
        return jsonify({"id": item_id, "name": name.title()}), 201
    except Exception as ex:
        return jsonify({"error": f"Ya existe un item con ese nombre. {ex}"}), 409


@app.route("/api/items/<int:item_id>", methods=["DELETE"])
def api_delete_item(item_id: int):
    db.delete_item(item_id)
    return jsonify({"ok": True})


# ---------------------------------------------------------------------------
# PRICE HISTORY
# ---------------------------------------------------------------------------

@app.route("/api/prices/<int:item_id>", methods=["GET"])
def api_get_prices(item_id: int):
    return jsonify(db.get_price_history(item_id))


@app.route("/api/prices", methods=["POST"])
def api_record_price():
    data = request.json or {}
    item_id    = data.get("item_id")
    unit_price = data.get("unit_price")
    quantity   = int(data.get("quantity", 1))
    ah_cut     = bool(data.get("ah_cut", True))

    if item_id is None or unit_price is None:
        return jsonify({"error": "item_id y unit_price son obligatorios."}), 400

    try:
        unit_price = float(unit_price)
        if unit_price < 0 or quantity < 1:
            raise ValueError
    except (ValueError, TypeError):
        return jsonify({"error": "Precio y cantidad deben ser números positivos."}), 400

    db.record_price(item_id, unit_price, quantity, apply_ah_cut=ah_cut)
    return jsonify({"ok": True}), 201


@app.route("/api/prices/all", methods=["DELETE"])
def api_clear_prices():
    conn = db.get_connection()
    conn.execute("DELETE FROM price_history")
    conn.commit()
    conn.close()
    return jsonify({"ok": True})


# ---------------------------------------------------------------------------
# SESSIONS
# ---------------------------------------------------------------------------

@app.route("/api/sessions", methods=["GET"])
def api_get_sessions():
    sessions = db.get_all_sessions()
    result = []
    for s in sessions:
        summary = logic.get_session_summary(s["id"])
        items   = db.get_session_items(s["id"])
        summary["items"] = [{"name": i["name"], "quantity": i["quantity"]} for i in items]
        result.append(summary)
    return jsonify(result)


@app.route("/api/sessions", methods=["POST"])
def api_add_session():
    data = request.json or {}
    zone      = (data.get("zone") or "").strip()
    expansion = data.get("expansion", "Unknown")
    notes     = (data.get("notes") or "").strip()

    if not zone:
        return jsonify({"error": "La zona es obligatoria."}), 400

    try:
        duration = int(data.get("duration_min", 0))
        if duration <= 0:
            raise ValueError
    except (ValueError, TypeError):
        return jsonify({"error": "La duración debe ser un número entero positivo."}), 400

    session_id = db.add_session(zone, expansion, duration, notes)

    # Items de sesión
    all_items_map = {i["name"].lower(): i["id"] for i in db.get_all_items()}
    for row in data.get("items", []):
        name = (row.get("name") or "").strip().lower()
        qty  = row.get("quantity", 0)
        if name in all_items_map and qty > 0:
            try:
                db.add_session_item(session_id, all_items_map[name], int(qty))
            except Exception:
                pass

    # Gastos
    for exp in data.get("expenses", []):
        desc   = (exp.get("description") or "").strip()
        amount = exp.get("amount", 0)
        if desc and amount >= 0:
            try:
                db.add_expense(session_id, desc, float(amount))
            except Exception:
                pass

    summary = logic.get_session_summary(session_id)
    return jsonify(summary), 201


@app.route("/api/sessions/<int:session_id>", methods=["DELETE"])
def api_delete_session(session_id: int):
    db.delete_session(session_id)
    return jsonify({"ok": True})


@app.route("/api/sessions/all", methods=["DELETE"])
def api_clear_sessions():
    conn = db.get_connection()
    conn.execute("DELETE FROM sessions")
    conn.commit()
    conn.close()
    return jsonify({"ok": True})


# ---------------------------------------------------------------------------
# EXPORT
# ---------------------------------------------------------------------------

@app.route("/api/export/csv")
def api_export_csv():
    output = io.StringIO()
    writer = csv.writer(output)

    writer.writerow(["=== SESIONES ==="])
    writer.writerow(["ID", "Zona", "Expansión", "Duración (min)", "Notas", "Fecha"])
    for s in db.get_all_sessions():
        writer.writerow([s["id"], s["zone"], s["expansion"],
                         s["duration_min"], s["notes"], s["created_at"]])

    writer.writerow([])
    writer.writerow(["=== HISTORIAL DE PRECIOS ==="])
    writer.writerow(["ID", "Item", "Expansión", "Precio Neto/Unidad",
                     "Cantidad Vendida", "AH Cut Aplicado", "Fecha"])
    for ph in db.get_all_price_history():
        writer.writerow([ph["id"], ph["item_name"], ph["expansion"],
                         ph["unit_price"], ph["quantity_sold"],
                         "Sí" if ph["ah_cut_applied"] else "No",
                         ph["recorded_at"]])

    writer.writerow([])
    writer.writerow(["=== GASTOS ==="])
    writer.writerow(["ID", "Sesión ID", "Descripción", "Cantidad (oro)", "Fecha"])
    for e in db.get_all_expenses():
        writer.writerow([e["id"], e["session_id"], e["description"],
                         e["amount"], e["created_at"]])

    output.seek(0)
    return Response(
        output.getvalue(),
        mimetype="text/csv",
        headers={"Content-Disposition": "attachment; filename=godfarm_export.csv"}
    )


# ---------------------------------------------------------------------------
# METADATA (para combos del frontend)
# ---------------------------------------------------------------------------

@app.route("/api/meta")
def api_meta():
    from ui import theme as T
    return jsonify({
        "expansions": T.EXPANSIONS,
        "categories": T.CATEGORIES,
    })


# ---------------------------------------------------------------------------
# ENTRY POINT
# ---------------------------------------------------------------------------

if __name__ == "__main__":
    db.initialize_database()
    print("GodFarm Web — http://localhost:5000")
    app.run(debug=True, port=5000)
