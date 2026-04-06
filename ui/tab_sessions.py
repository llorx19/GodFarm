"""
ui/tab_sessions.py
Pestaña de Gestión de Sesiones.
Permite crear sesiones de farmeo, añadir items farmeados,
registrar gastos y ver el resumen de GPH.
"""

import customtkinter as ctk
from tkinter import messagebox
from ui import theme as T
from core import database as db
from core import logic


def build(parent: ctk.CTkFrame) -> ctk.CTkFrame:
    frame = ctk.CTkFrame(parent, fg_color=T.BG_DEEP)
    frame.pack(fill="both", expand=True)
    frame.columnconfigure(0, weight=1)
    frame.columnconfigure(1, weight=1)
    frame.rowconfigure(1, weight=1)

    _build_header(frame)
    _build_new_session_panel(frame)
    _build_sessions_list(frame)

    return frame


def _build_header(frame):
    header = ctk.CTkFrame(frame, fg_color=T.BG_PANEL, corner_radius=0)
    header.grid(row=0, column=0, columnspan=2, sticky="ew")
    ctk.CTkLabel(header, text="⚔  Sesiones de Farmeo",
                 font=T.FONT_TITLE, text_color=T.TEXT_PRIMARY, anchor="w"
                 ).pack(side="left", padx=T.PAD_X, pady=T.PAD_Y)


def _labeled_entry(parent, label: str, placeholder: str = "") -> ctk.CTkEntry:
    """Helper: etiqueta + campo de texto apilados."""
    ctk.CTkLabel(parent, text=label, font=T.FONT_SMALL,
                 text_color=T.TEXT_SECONDARY, anchor="w").pack(fill="x", pady=(8, 2))
    entry = ctk.CTkEntry(parent, placeholder_text=placeholder,
                         fg_color=T.BG_WIDGET, border_color=T.BORDER,
                         text_color=T.TEXT_PRIMARY, font=T.FONT_BODY,
                         corner_radius=T.RADIUS)
    entry.pack(fill="x")
    return entry


def _labeled_combo(parent, label: str, values: list) -> ctk.CTkComboBox:
    ctk.CTkLabel(parent, text=label, font=T.FONT_SMALL,
                 text_color=T.TEXT_SECONDARY, anchor="w").pack(fill="x", pady=(8, 2))
    combo = ctk.CTkComboBox(parent, values=values,
                            fg_color=T.BG_WIDGET, border_color=T.BORDER,
                            button_color=T.CRIMSON, button_hover_color=T.CRIMSON_BRIGHT,
                            text_color=T.TEXT_PRIMARY, dropdown_fg_color=T.BG_PANEL,
                            font=T.FONT_BODY, corner_radius=T.RADIUS)
    combo.set(values[0])
    combo.pack(fill="x")
    return combo


def _build_new_session_panel(frame):
    """Panel izquierdo: formulario de nueva sesión + items + gastos."""
    panel = ctk.CTkScrollableFrame(frame, fg_color=T.BG_PANEL, corner_radius=T.RADIUS,
                                   border_width=1, border_color=T.BORDER, width=380)
    panel.grid(row=1, column=0, sticky="nsew", padx=(T.PAD_X, 8), pady=T.PAD_Y)

    ctk.CTkLabel(panel, text="Nueva Sesión", font=T.FONT_SUBTITLE,
                 text_color=T.CRIMSON_BRIGHT).pack(anchor="w", pady=(4, 0))

    # Campos de sesión
    e_zone     = _labeled_entry(panel, "Zona / Ubicación", "Ej: Plaguefall, Thaldraszus…")
    cb_expand  = _labeled_combo(panel, "Expansión", T.EXPANSIONS)
    e_duration = _labeled_entry(panel, "Duración (minutos)", "60")
    e_notes    = _labeled_entry(panel, "Notas (opcional)", "")

    # --- Sección items farmeados ---
    ctk.CTkFrame(panel, fg_color=T.BORDER, height=1).pack(fill="x", pady=(14, 6))
    ctk.CTkLabel(panel, text="Items Farmeados", font=T.FONT_SUBTITLE,
                 text_color=T.CRIMSON_BRIGHT).pack(anchor="w")

    item_rows_frame = ctk.CTkFrame(panel, fg_color=T.BG_DEEP, corner_radius=4)
    item_rows_frame.pack(fill="x", pady=4)

    # Lista dinámica de filas (item + cantidad)
    item_rows: list[tuple] = []  # [(combo_item, entry_qty)]

    def add_item_row():
        all_items = db.get_all_items()
        names = [i["name"] for i in all_items] or ["— Sin items —"]

        row_frame = ctk.CTkFrame(item_rows_frame, fg_color=T.BG_WIDGET, corner_radius=4)
        row_frame.pack(fill="x", pady=2, padx=4)

        cb_item = ctk.CTkComboBox(row_frame, values=names,
                                   fg_color=T.BG_WIDGET, border_color=T.BORDER,
                                   button_color=T.CRIMSON, text_color=T.TEXT_PRIMARY,
                                   font=T.FONT_BODY, corner_radius=T.RADIUS, width=180)
        cb_item.pack(side="left", padx=(6, 4), pady=6)

        e_qty = ctk.CTkEntry(row_frame, placeholder_text="Cantidad",
                             fg_color=T.BG_WIDGET, border_color=T.BORDER,
                             text_color=T.TEXT_PRIMARY, font=T.FONT_BODY,
                             corner_radius=T.RADIUS, width=80)
        e_qty.pack(side="left", padx=4, pady=6)

        def remove_row():
            row_frame.destroy()
            item_rows.remove((cb_item, e_qty))

        ctk.CTkButton(row_frame, text="✕", width=28, height=28,
                      fg_color=T.CRIMSON, hover_color=T.CRIMSON_BRIGHT,
                      corner_radius=4, command=remove_row
                      ).pack(side="left", padx=4)

        item_rows.append((cb_item, e_qty))

    ctk.CTkButton(panel, text="+ Añadir Item", fg_color=T.BG_WIDGET,
                  hover_color=T.BG_HOVER, border_color=T.BORDER, border_width=1,
                  text_color=T.TEXT_SECONDARY, corner_radius=T.RADIUS,
                  command=add_item_row).pack(fill="x", pady=(4, 2))

    # --- Gastos adicionales ---
    ctk.CTkFrame(panel, fg_color=T.BORDER, height=1).pack(fill="x", pady=(14, 6))
    ctk.CTkLabel(panel, text="Gastos Adicionales", font=T.FONT_SUBTITLE,
                 text_color=T.CRIMSON_BRIGHT).pack(anchor="w")

    expense_rows: list[tuple] = []

    expense_rows_frame = ctk.CTkFrame(panel, fg_color=T.BG_DEEP, corner_radius=4)
    expense_rows_frame.pack(fill="x", pady=4)

    def add_expense_row():
        row_frame = ctk.CTkFrame(expense_rows_frame, fg_color=T.BG_WIDGET, corner_radius=4)
        row_frame.pack(fill="x", pady=2, padx=4)

        e_desc = ctk.CTkEntry(row_frame, placeholder_text="Descripción",
                              fg_color=T.BG_WIDGET, border_color=T.BORDER,
                              text_color=T.TEXT_PRIMARY, font=T.FONT_BODY,
                              corner_radius=T.RADIUS, width=160)
        e_desc.pack(side="left", padx=(6, 4), pady=6)

        e_amount = ctk.CTkEntry(row_frame, placeholder_text="Oro",
                                fg_color=T.BG_WIDGET, border_color=T.BORDER,
                                text_color=T.TEXT_PRIMARY, font=T.FONT_BODY,
                                corner_radius=T.RADIUS, width=80)
        e_amount.pack(side="left", padx=4, pady=6)

        def remove_expense():
            row_frame.destroy()
            expense_rows.remove((e_desc, e_amount))

        ctk.CTkButton(row_frame, text="✕", width=28, height=28,
                      fg_color=T.CRIMSON, hover_color=T.CRIMSON_BRIGHT,
                      corner_radius=4, command=remove_expense
                      ).pack(side="left", padx=4)

        expense_rows.append((e_desc, e_amount))

    ctk.CTkButton(panel, text="+ Añadir Gasto", fg_color=T.BG_WIDGET,
                  hover_color=T.BG_HOVER, border_color=T.BORDER, border_width=1,
                  text_color=T.TEXT_SECONDARY, corner_radius=T.RADIUS,
                  command=add_expense_row).pack(fill="x", pady=(4, 2))

    # --- Botón guardar ---
    ctk.CTkFrame(panel, fg_color=T.BORDER, height=1).pack(fill="x", pady=(14, 6))

    def save_session():
        zone = e_zone.get().strip()
        expansion = cb_expand.get()
        duration_str = e_duration.get().strip()
        notes = e_notes.get().strip()

        if not zone or not duration_str:
            messagebox.showerror("Error", "La zona y la duración son obligatorias.")
            return
        try:
            duration = int(duration_str)
            if duration <= 0:
                raise ValueError
        except ValueError:
            messagebox.showerror("Error", "La duración debe ser un número entero positivo.")
            return

        session_id = db.add_session(zone, expansion, duration, notes)

        # Guardar items
        all_items_map = {i["name"]: i["id"] for i in db.get_all_items()}
        for cb_item, e_qty in item_rows:
            name = cb_item.get()
            qty_str = e_qty.get().strip()
            if name in all_items_map and qty_str:
                try:
                    qty = int(qty_str)
                    if qty > 0:
                        db.add_session_item(session_id, all_items_map[name], qty)
                except ValueError:
                    pass

        # Guardar gastos
        for e_desc, e_amount in expense_rows:
            desc = e_desc.get().strip()
            amount_str = e_amount.get().strip()
            if desc and amount_str:
                try:
                    amount = float(amount_str)
                    db.add_expense(session_id, desc, amount)
                except ValueError:
                    pass

        messagebox.showinfo("✓ Sesión Guardada",
                            f"Sesión registrada correctamente.\n"
                            f"GPH estimado: {logic.calculate_session_gold_per_hour(session_id):,.0f} g/h")

        # Limpiar formulario
        e_zone.delete(0, "end")
        e_duration.delete(0, "end")
        e_notes.delete(0, "end")
        for widget in item_rows_frame.winfo_children():
            widget.destroy()
        item_rows.clear()
        for widget in expense_rows_frame.winfo_children():
            widget.destroy()
        expense_rows.clear()

        _refresh_sessions_list(frame)

    ctk.CTkButton(panel, text="💾  Guardar Sesión",
                  fg_color=T.CRIMSON, hover_color=T.CRIMSON_BRIGHT,
                  text_color="white", font=(T.FONT_FAMILY, 12, "bold"),
                  corner_radius=T.RADIUS, height=40,
                  command=save_session).pack(fill="x", pady=6)

    frame._save_session = save_session


def _build_sessions_list(frame):
    """Panel derecho: historial de sesiones con sus resúmenes."""
    right = ctk.CTkFrame(frame, fg_color=T.BG_DEEP, corner_radius=0)
    right.grid(row=1, column=1, sticky="nsew", padx=(0, T.PAD_X), pady=T.PAD_Y)
    right.rowconfigure(1, weight=1)
    right.columnconfigure(0, weight=1)

    ctk.CTkLabel(right, text="Historial de Sesiones", font=T.FONT_SUBTITLE,
                 text_color=T.TEXT_PRIMARY, anchor="w").grid(row=0, column=0, sticky="w",
                                                              pady=(4, 8))

    scroll = ctk.CTkScrollableFrame(right, fg_color=T.BG_DEEP, corner_radius=4)
    scroll.grid(row=1, column=0, sticky="nsew")
    scroll.columnconfigure(0, weight=1)

    frame._sessions_scroll = scroll
    _refresh_sessions_list(frame)


def _refresh_sessions_list(frame):
    scroll = frame._sessions_scroll
    for w in scroll.winfo_children():
        w.destroy()

    sessions = db.get_all_sessions()
    if not sessions:
        ctk.CTkLabel(scroll, text="No hay sesiones registradas.",
                     text_color=T.TEXT_MUTED, font=T.FONT_BODY).pack(pady=20)
        return

    for s in sessions:
        summary = logic.get_session_summary(s["id"])
        _session_card(scroll, summary, frame)


def _session_card(parent, summary: dict, frame):
    """Tarjeta compacta para una sesión con su resumen."""
    card = ctk.CTkFrame(parent, fg_color=T.BG_PANEL, corner_radius=T.RADIUS,
                        border_width=1, border_color=T.BORDER)
    card.pack(fill="x", pady=4)
    card.columnconfigure(1, weight=1)

    # Barra lateral de color
    accent = ctk.CTkFrame(card, fg_color=T.CRIMSON, corner_radius=0, width=4)
    accent.grid(row=0, column=0, rowspan=4, sticky="ns", padx=(0, 10), pady=4)

    # Encabezado
    ctk.CTkLabel(card, text=f"📍 {summary['zone']}",
                 font=(T.FONT_FAMILY, 12, "bold"), text_color=T.TEXT_PRIMARY,
                 anchor="w").grid(row=0, column=1, sticky="w", padx=(0, 8), pady=(10, 2))

    ctk.CTkLabel(card, text=f"{summary['expansion']}  •  {summary['duration_min']} min",
                 font=T.FONT_SMALL, text_color=T.TEXT_SECONDARY, anchor="w"
                 ).grid(row=1, column=1, sticky="w", padx=(0, 8))

    # Items farmeados en la sesión
    session_items = db.get_session_items(summary["session_id"])
    if session_items:
        items_text = "  ".join(f"{it['name']} ×{it['quantity']}" for it in session_items)
        ctk.CTkLabel(card, text=f"🧪 {items_text}",
                     font=T.FONT_SMALL, text_color=T.TEXT_MUTED, anchor="w",
                     wraplength=340).grid(row=2, column=1, sticky="w", padx=(0, 8), pady=(2, 0))

    # Notas (si existen)
    notes = summary.get("notes", "").strip() if summary.get("notes") else ""
    if notes:
        ctk.CTkLabel(card, text=f"📝 {notes}",
                     font=T.FONT_SMALL, text_color=T.TEXT_MUTED, anchor="w",
                     wraplength=340).grid(row=3, column=1, sticky="w", padx=(0, 8), pady=(2, 0))

    # Stats
    stats_row = ctk.CTkFrame(card, fg_color=T.BG_DEEP, corner_radius=4)
    stats_row.grid(row=4, column=1, sticky="ew", padx=(0, 8), pady=(6, 10))

    def stat_chip(parent, label, value, color=T.TEXT_PRIMARY):
        f = ctk.CTkFrame(parent, fg_color=T.BG_WIDGET, corner_radius=4)
        f.pack(side="left", padx=(0, 6))
        ctk.CTkLabel(f, text=label, font=T.FONT_SMALL,
                     text_color=T.TEXT_MUTED).pack(padx=8, pady=(4, 0))
        ctk.CTkLabel(f, text=value, font=(T.FONT_FAMILY, 11, "bold"),
                     text_color=color).pack(padx=8, pady=(0, 4))

    stat_chip(stats_row, "Neto", f"{summary['net_gold']:,.0f} g", T.GOLD_WOW)
    stat_chip(stats_row, "Gastos", f"{summary['expenses']:,.0f} g", T.DANGER)
    stat_chip(stats_row, "GPH", f"{summary['gph']:,.0f} g/h", T.CRIMSON_GLOW)

    # Fecha + botón eliminar
    date_str = summary["created_at"][:16] if summary.get("created_at") else ""
    ctk.CTkLabel(card, text=date_str, font=T.FONT_SMALL, text_color=T.TEXT_MUTED
                 ).grid(row=0, column=2, sticky="e", padx=(0, 8), pady=(10, 0))

    def delete_session():
        if messagebox.askyesno("Confirmar", "¿Eliminar esta sesión y todos sus datos?"):
            db.delete_session(summary["session_id"])
            _refresh_sessions_list(frame)

    ctk.CTkButton(card, text="🗑", width=30, height=30,
                  fg_color=T.BG_WIDGET, hover_color=T.CRIMSON,
                  text_color=T.TEXT_MUTED, corner_radius=4,
                  command=delete_session
                  ).grid(row=1, column=2, sticky="e", padx=(0, 8))
