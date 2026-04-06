"""
core/database.py
Capa de acceso a datos. Gestiona la conexión SQLite y define
el esquema de tablas. Toda operación de lectura/escritura pasa por aquí.
"""

import sqlite3
import os
from datetime import datetime

# Ruta de la base de datos relativa al directorio raíz del proyecto
DB_PATH = os.path.join(os.path.dirname(os.path.dirname(__file__)), "data", "wow_tracker.db")


def get_connection() -> sqlite3.Connection:
    """Devuelve una conexión SQLite con soporte de claves foráneas activado."""
    os.makedirs(os.path.dirname(DB_PATH), exist_ok=True)
    conn = sqlite3.connect(DB_PATH)
    conn.execute("PRAGMA foreign_keys = ON")
    conn.row_factory = sqlite3.Row  # Acceso a columnas por nombre
    return conn


def initialize_database():
    """
    Crea todas las tablas si no existen.
    Se llama una sola vez al arrancar la aplicación.

    Esquema:
    - items          : catálogo maestro de materiales
    - sessions       : cada sesión de farmeo (zona, expansión, minutos)
    - session_items  : relación N:M entre sesión y objetos farmeados
    - price_history  : historial de precios por objeto (1 registro por venta)
    - expenses       : gastos adicionales ligados a una sesión
    """
    conn = get_connection()
    cursor = conn.cursor()

    cursor.executescript("""
        -- Catálogo maestro de objetos/materiales
        CREATE TABLE IF NOT EXISTS items (
            id          INTEGER PRIMARY KEY AUTOINCREMENT,
            name        TEXT    NOT NULL UNIQUE,
            expansion   TEXT    NOT NULL DEFAULT 'Unknown',
            category    TEXT    NOT NULL DEFAULT 'Material',
            created_at  TEXT    NOT NULL DEFAULT (datetime('now'))
        );

        -- Sesiones de farmeo
        CREATE TABLE IF NOT EXISTS sessions (
            id           INTEGER PRIMARY KEY AUTOINCREMENT,
            zone         TEXT    NOT NULL,
            expansion    TEXT    NOT NULL,
            duration_min INTEGER NOT NULL CHECK(duration_min > 0),
            notes        TEXT,
            created_at   TEXT    NOT NULL DEFAULT (datetime('now'))
        );

        -- Objetos farmeados dentro de una sesión (cantidad)
        CREATE TABLE IF NOT EXISTS session_items (
            id          INTEGER PRIMARY KEY AUTOINCREMENT,
            session_id  INTEGER NOT NULL REFERENCES sessions(id) ON DELETE CASCADE,
            item_id     INTEGER NOT NULL REFERENCES items(id)    ON DELETE CASCADE,
            quantity    INTEGER NOT NULL CHECK(quantity > 0),
            UNIQUE(session_id, item_id)
        );

        -- Historial de precios: cada fila = un registro de precio en una fecha concreta.
        -- Se permite registrar el precio al vender en la AH.
        -- ah_cut_applied: si 1, el precio_neto ya tiene descontado el 5% de comisión.
        CREATE TABLE IF NOT EXISTS price_history (
            id              INTEGER PRIMARY KEY AUTOINCREMENT,
            item_id         INTEGER NOT NULL REFERENCES items(id) ON DELETE CASCADE,
            session_item_id INTEGER REFERENCES session_items(id) ON DELETE SET NULL,
            unit_price      REAL    NOT NULL CHECK(unit_price >= 0),
            quantity_sold   INTEGER NOT NULL DEFAULT 1,
            ah_cut_applied  INTEGER NOT NULL DEFAULT 1,  -- 1 = True
            recorded_at     TEXT    NOT NULL DEFAULT (datetime('now'))
        );

        -- Gastos adicionales vinculados a una sesión
        CREATE TABLE IF NOT EXISTS expenses (
            id          INTEGER PRIMARY KEY AUTOINCREMENT,
            session_id  INTEGER NOT NULL REFERENCES sessions(id) ON DELETE CASCADE,
            description TEXT    NOT NULL,
            amount      REAL    NOT NULL CHECK(amount >= 0),
            created_at  TEXT    NOT NULL DEFAULT (datetime('now'))
        );
    """)

    conn.commit()
    conn.close()


# ---------------------------------------------------------------------------
# ITEMS
# ---------------------------------------------------------------------------

def get_all_items() -> list:
    """Devuelve todos los items del catálogo ordenados por nombre."""
    conn = get_connection()
    rows = conn.execute("SELECT * FROM items ORDER BY name").fetchall()
    conn.close()
    return [dict(r) for r in rows]


def add_item(name: str, expansion: str, category: str) -> int:
    """Inserta un nuevo item. Devuelve el id generado."""
    conn = get_connection()
    cursor = conn.execute(
        "INSERT INTO items (name, expansion, category) VALUES (?, ?, ?)",
        (name.strip().title(), expansion.strip(), category.strip())
    )
    conn.commit()
    item_id = cursor.lastrowid
    conn.close()
    return item_id


def delete_item(item_id: int):
    """Elimina un item del catálogo (cascade borra su historial)."""
    conn = get_connection()
    conn.execute("DELETE FROM items WHERE id = ?", (item_id,))
    conn.commit()
    conn.close()


# ---------------------------------------------------------------------------
# SESSIONS
# ---------------------------------------------------------------------------

def add_session(zone: str, expansion: str, duration_min: int, notes: str = "") -> int:
    """Crea una sesión de farmeo. Devuelve el id de la sesión."""
    conn = get_connection()
    cursor = conn.execute(
        "INSERT INTO sessions (zone, expansion, duration_min, notes) VALUES (?, ?, ?, ?)",
        (zone.strip(), expansion.strip(), duration_min, notes.strip())
    )
    conn.commit()
    session_id = cursor.lastrowid
    conn.close()
    return session_id


def get_all_sessions() -> list:
    """Devuelve todas las sesiones ordenadas por fecha descendente."""
    conn = get_connection()
    rows = conn.execute(
        "SELECT * FROM sessions ORDER BY created_at DESC"
    ).fetchall()
    conn.close()
    return [dict(r) for r in rows]


def delete_session(session_id: int):
    """Elimina una sesión y sus datos relacionados en cascada."""
    conn = get_connection()
    conn.execute("DELETE FROM sessions WHERE id = ?", (session_id,))
    conn.commit()
    conn.close()


# ---------------------------------------------------------------------------
# SESSION ITEMS
# ---------------------------------------------------------------------------

def add_session_item(session_id: int, item_id: int, quantity: int) -> int:
    """Vincula un item a una sesión con su cantidad farmeada."""
    conn = get_connection()
    cursor = conn.execute(
        """INSERT INTO session_items (session_id, item_id, quantity)
           VALUES (?, ?, ?)
           ON CONFLICT(session_id, item_id) DO UPDATE SET quantity = excluded.quantity""",
        (session_id, item_id, quantity)
    )
    conn.commit()
    row_id = cursor.lastrowid
    conn.close()
    return row_id


def get_session_items(session_id: int) -> list:
    """Devuelve los items de una sesión con nombre y cantidad."""
    conn = get_connection()
    rows = conn.execute("""
        SELECT si.id, si.item_id, si.quantity, i.name, i.expansion, i.category
        FROM session_items si
        JOIN items i ON si.item_id = i.id
        WHERE si.session_id = ?
    """, (session_id,)).fetchall()
    conn.close()
    return [dict(r) for r in rows]


# ---------------------------------------------------------------------------
# PRICE HISTORY
# ---------------------------------------------------------------------------

def record_price(item_id: int, unit_price: float, quantity_sold: int = 1,
                 session_item_id: int = None, apply_ah_cut: bool = True):
    """
    Registra un precio de venta para un item.
    Si apply_ah_cut=True, el precio_neto = unit_price * 0.95 (5% comisión AH).
    Guarda el precio neto final en la tabla.
    """
    net_price = round(unit_price * 0.95, 4) if apply_ah_cut else unit_price
    conn = get_connection()
    conn.execute("""
        INSERT INTO price_history (item_id, session_item_id, unit_price, quantity_sold, ah_cut_applied)
        VALUES (?, ?, ?, ?, ?)
    """, (item_id, session_item_id, net_price, quantity_sold, int(apply_ah_cut)))
    conn.commit()
    conn.close()


def get_price_history(item_id: int) -> list:
    """Devuelve el historial completo de precios para un item, ordenado por fecha."""
    conn = get_connection()
    rows = conn.execute("""
        SELECT unit_price, quantity_sold, ah_cut_applied, recorded_at
        FROM price_history
        WHERE item_id = ?
        ORDER BY recorded_at ASC
    """, (item_id,)).fetchall()
    conn.close()
    return [dict(r) for r in rows]


def get_last_price(item_id: int) -> float | None:
    """Devuelve el último precio registrado para un item, o None si no hay."""
    conn = get_connection()
    row = conn.execute("""
        SELECT unit_price FROM price_history
        WHERE item_id = ?
        ORDER BY recorded_at DESC LIMIT 1
    """, (item_id,)).fetchone()
    conn.close()
    return row["unit_price"] if row else None


def get_all_price_history() -> list:
    """Devuelve todo el historial de precios con nombre de item (para exportar)."""
    conn = get_connection()
    rows = conn.execute("""
        SELECT ph.id, i.name as item_name, i.expansion,
               ph.unit_price, ph.quantity_sold, ph.ah_cut_applied, ph.recorded_at
        FROM price_history ph
        JOIN items i ON ph.item_id = i.id
        ORDER BY ph.recorded_at DESC
    """).fetchall()
    conn.close()
    return [dict(r) for r in rows]


# ---------------------------------------------------------------------------
# EXPENSES
# ---------------------------------------------------------------------------

def add_expense(session_id: int, description: str, amount: float):
    """Registra un gasto adicional para una sesión."""
    conn = get_connection()
    conn.execute(
        "INSERT INTO expenses (session_id, description, amount) VALUES (?, ?, ?)",
        (session_id, description.strip(), amount)
    )
    conn.commit()
    conn.close()


def get_session_expenses(session_id: int) -> list:
    """Devuelve los gastos de una sesión."""
    conn = get_connection()
    rows = conn.execute(
        "SELECT * FROM expenses WHERE session_id = ? ORDER BY created_at",
        (session_id,)
    ).fetchall()
    conn.close()
    return [dict(r) for r in rows]


def get_all_expenses() -> list:
    """Devuelve todos los gastos (para exportar)."""
    conn = get_connection()
    rows = conn.execute("SELECT * FROM expenses ORDER BY created_at DESC").fetchall()
    conn.close()
    return [dict(r) for r in rows]
