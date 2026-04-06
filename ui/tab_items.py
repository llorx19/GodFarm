"""
ui/tab_items.py
Pestaña de Gestión de Items y Registro de Precios.
Permite añadir materiales al catálogo, registrar ventas en la AH
y ver el historial completo de precios de cada item.
"""

import customtkinter as ctk
from tkinter import messagebox
from ui import theme as T
from core import database as db
from core import logic


def build(parent: ctk.CTkFrame) -> ctk.CTkFrame:
    frame = ctk.CTkFrame(parent, fg_color=T.BG_DEEP)
    frame.pack(fill="both", expand=True)
    frame.columnconfigure(0, weight=1, minsize=340)
    frame.columnconfigure(1, weight=2)
    frame.rowconfigure(1, weight=1)

    _build_header(frame)
    _build_left_panel(frame)
    _build_right_panel(frame)

    return frame


def _build_header(frame):
    header = ctk.CTkFrame(frame, fg_color=T.BG_PANEL, corner_radius=0)
    header.grid(row=0, column=0, columnspan=2, sticky="ew")
    ctk.CTkLabel(header, text="📦  Catálogo & Precios de Mercado",
                 font=T.FONT_TITLE, text_color=T.TEXT_PRIMARY, anchor="w"
                 ).pack(side="left", padx=T.PAD_X, pady=T.PAD_Y)


def _build_left_panel(frame):
    """Panel izquierdo: añadir items + registrar venta en AH."""
    panel = ctk.CTkFrame(frame, fg_color=T.BG_PANEL, corner_radius=T.RADIUS,
                         border_width=1, border_color=T.BORDER)
    panel.grid(row=1, column=0, sticky="nsew", padx=(T.PAD_X, 8), pady=T.PAD_Y)
    panel.columnconfigure(0, weight=1)

    # ----- Nuevo item -----
    ctk.CTkLabel(panel, text="Nuevo Material", font=T.FONT_SUBTITLE,
                 text_color=T.CRIMSON_BRIGHT).pack(anchor="w", padx=14, pady=(14, 4))

    def lbl_entry(lbl, placeholder=""):
        ctk.CTkLabel(panel, text=lbl, font=T.FONT_SMALL,
                     text_color=T.TEXT_SECONDARY, anchor="w").pack(fill="x", padx=14)
        e = ctk.CTkEntry(panel, placeholder_text=placeholder,
                         fg_color=T.BG_WIDGET, border_color=T.BORDER,
                         text_color=T.TEXT_PRIMARY, font=T.FONT_BODY,
                         corner_radius=T.RADIUS)
        e.pack(fill="x", padx=14, pady=(2, 6))
        return e

    def lbl_combo(lbl, values):
        ctk.CTkLabel(panel, text=lbl, font=T.FONT_SMALL,
                     text_color=T.TEXT_SECONDARY, anchor="w").pack(fill="x", padx=14)
        cb = ctk.CTkComboBox(panel, values=values,
                             fg_color=T.BG_WIDGET, border_color=T.BORDER,
                             button_color=T.CRIMSON, button_hover_color=T.CRIMSON_BRIGHT,
                             text_color=T.TEXT_PRIMARY, dropdown_fg_color=T.BG_PANEL,
                             font=T.FONT_BODY, corner_radius=T.RADIUS)
        cb.set(values[0])
        cb.pack(fill="x", padx=14, pady=(2, 6))
        return cb

    e_name     = lbl_entry("Nombre del Material", "Ej: Ironweed, Twilight Jasmine…")
    cb_expand  = lbl_combo("Expansión", T.EXPANSIONS)
    cb_category= lbl_combo("Categoría", T.CATEGORIES)

    def add_item():
        name = e_name.get().strip()
        if not name:
            messagebox.showerror("Error", "El nombre es obligatorio.")
            return
        try:
            db.add_item(name, cb_expand.get(), cb_category.get())
            e_name.delete(0, "end")
            _refresh_all(frame)
            messagebox.showinfo("✓", f"'{name}' añadido al catálogo.")
        except Exception as ex:
            messagebox.showerror("Error", f"Ya existe un item con ese nombre.\n{ex}")

    ctk.CTkButton(panel, text="+ Añadir Material",
                  fg_color=T.CRIMSON, hover_color=T.CRIMSON_BRIGHT,
                  text_color="white", font=(T.FONT_FAMILY, 11, "bold"),
                  corner_radius=T.RADIUS, height=36,
                  command=add_item).pack(fill="x", padx=14, pady=(4, 12))

    # ----- Registrar precio de venta -----
    ctk.CTkFrame(panel, fg_color=T.BORDER, height=1).pack(fill="x", padx=14, pady=4)
    ctk.CTkLabel(panel, text="Registrar Venta (AH)", font=T.FONT_SUBTITLE,
                 text_color=T.CRIMSON_BRIGHT).pack(anchor="w", padx=14, pady=(10, 4))

    all_items_cb = ctk.CTkComboBox(panel, values=["— Selecciona item —"],
                                    fg_color=T.BG_WIDGET, border_color=T.BORDER,
                                    button_color=T.CRIMSON, button_hover_color=T.CRIMSON_BRIGHT,
                                    text_color=T.TEXT_PRIMARY, dropdown_fg_color=T.BG_PANEL,
                                    font=T.FONT_BODY, corner_radius=T.RADIUS)
    all_items_cb.pack(fill="x", padx=14, pady=(2, 6))
    frame._price_item_cb = all_items_cb

    e_unit_price = lbl_entry("Precio Unitario Bruto (oro)", "Ej: 120.5")
    e_quantity   = lbl_entry("Cantidad Vendida", "1")

    # Toggle AH Cut
    ah_cut_var = ctk.BooleanVar(value=True)
    ah_row = ctk.CTkFrame(panel, fg_color="transparent")
    ah_row.pack(fill="x", padx=14, pady=4)
    ctk.CTkSwitch(ah_row, text="Descontar 5% comisión AH",
                  variable=ah_cut_var,
                  font=T.FONT_SMALL, text_color=T.TEXT_SECONDARY,
                  fg_color=T.BG_WIDGET, progress_color=T.CRIMSON,
                  button_color=T.CRIMSON_BRIGHT
                  ).pack(side="left")

    # Label con el precio neto calculado
    net_label = ctk.CTkLabel(panel, text="Precio neto: —",
                             font=T.FONT_SMALL, text_color=T.GOLD_WOW)
    net_label.pack(anchor="w", padx=14)

    def update_net_label(*_):
        try:
            unit = float(e_unit_price.get())
            qty = int(e_quantity.get() or "1")
            net = unit * 0.95 if ah_cut_var.get() else unit
            net_label.configure(text=f"Precio neto/unidad: {net:,.4f} g  |  Total: {net * qty:,.2f} g")
        except ValueError:
            net_label.configure(text="Precio neto: —")

    e_unit_price.bind("<KeyRelease>", update_net_label)
    e_quantity.bind("<KeyRelease>", update_net_label)
    ah_cut_var.trace_add("write", update_net_label)

    def record_price():
        item_name = all_items_cb.get()
        price_str = e_unit_price.get().strip()
        qty_str   = e_quantity.get().strip() or "1"

        items_map = {i["name"]: i["id"] for i in db.get_all_items()}
        if item_name not in items_map:
            messagebox.showerror("Error", "Selecciona un item válido.")
            return
        if not price_str:
            messagebox.showerror("Error", "Introduce el precio unitario.")
            return
        try:
            unit_price = float(price_str)
            quantity   = int(qty_str)
            if unit_price < 0 or quantity < 1:
                raise ValueError
        except ValueError:
            messagebox.showerror("Error", "Precio y cantidad deben ser números positivos.")
            return

        db.record_price(items_map[item_name], unit_price, quantity, apply_ah_cut=ah_cut_var.get())
        e_unit_price.delete(0, "end")
        e_quantity.delete(0, "end")
        net_label.configure(text="Precio neto: —")
        _refresh_all(frame)
        messagebox.showinfo("✓", "Precio registrado correctamente.")

    ctk.CTkButton(panel, text="📈  Registrar Precio de Venta",
                  fg_color=T.CRIMSON, hover_color=T.CRIMSON_BRIGHT,
                  text_color="white", font=(T.FONT_FAMILY, 11, "bold"),
                  corner_radius=T.RADIUS, height=36,
                  command=record_price).pack(fill="x", padx=14, pady=(8, 14))

    frame._e_unit_price = e_unit_price
    frame._e_quantity   = e_quantity
    frame._ah_cut_var   = ah_cut_var
    frame._net_label    = net_label


def _build_right_panel(frame):
    """Panel derecho: lista de items con historial de precios expandible."""
    right = ctk.CTkFrame(frame, fg_color=T.BG_DEEP, corner_radius=0)
    right.grid(row=1, column=1, sticky="nsew", padx=(0, T.PAD_X), pady=T.PAD_Y)
    right.columnconfigure(0, weight=1)
    right.rowconfigure(1, weight=1)

    # Búsqueda
    search_row = ctk.CTkFrame(right, fg_color="transparent")
    search_row.grid(row=0, column=0, sticky="ew", pady=(0, 8))
    search_row.columnconfigure(0, weight=1)

    search_entry = ctk.CTkEntry(search_row, placeholder_text="🔍  Buscar material…",
                                fg_color=T.BG_WIDGET, border_color=T.BORDER,
                                text_color=T.TEXT_PRIMARY, font=T.FONT_BODY,
                                corner_radius=T.RADIUS)
    search_entry.grid(row=0, column=0, sticky="ew", padx=(0, 8))
    frame._search_entry = search_entry

    ctk.CTkButton(search_row, text="Buscar", fg_color=T.CRIMSON,
                  hover_color=T.CRIMSON_BRIGHT, text_color="white",
                  font=T.FONT_BODY, corner_radius=T.RADIUS, width=90,
                  command=lambda: _refresh_items_list(frame)
                  ).grid(row=0, column=1)

    search_entry.bind("<Return>", lambda _: _refresh_items_list(frame))

    scroll = ctk.CTkScrollableFrame(right, fg_color=T.BG_DEEP, corner_radius=4)
    scroll.grid(row=1, column=0, sticky="nsew")
    scroll.columnconfigure(0, weight=1)
    frame._items_scroll = scroll

    _refresh_items_list(frame)


def _refresh_items_list(frame):
    """Reconstruye la lista de items, opcionalmente filtrando por búsqueda."""
    scroll = frame._items_scroll
    for w in scroll.winfo_children():
        w.destroy()

    query = frame._search_entry.get().strip().lower() if hasattr(frame, "_search_entry") else ""
    items = logic.get_items_with_stats()
    items = [i for i in items if query in i["name"].lower()] if query else items

    if not items:
        ctk.CTkLabel(scroll, text="No se encontraron materiales.",
                     text_color=T.TEXT_MUTED, font=T.FONT_BODY).pack(pady=20)
        return

    for item in items:
        _item_card(scroll, item, frame)


def _item_card(parent, item: dict, frame):
    """Tarjeta expandible para un item con su historial de precios."""
    card = ctk.CTkFrame(parent, fg_color=T.BG_PANEL, corner_radius=T.RADIUS,
                        border_width=1, border_color=T.BORDER)
    card.pack(fill="x", pady=4)
    card.columnconfigure(1, weight=1)

    expanded = ctk.BooleanVar(value=False)

    # --- Cabecera de la tarjeta ---
    header = ctk.CTkFrame(card, fg_color="transparent")
    header.pack(fill="x", padx=10, pady=8)
    header.columnconfigure(1, weight=1)

    # Indicador de tendencia
    trend_color = {
        "↑ Subiendo": T.SUCCESS,
        "↓ Bajando": T.DANGER,
        "→ Estable": T.TEXT_SECONDARY,
        "→ Sin datos": T.TEXT_MUTED,
    }.get(item["trend"], T.TEXT_MUTED)

    ctk.CTkLabel(header, text=item["name"],
                 font=(T.FONT_FAMILY, 12, "bold"), text_color=T.TEXT_PRIMARY,
                 anchor="w").grid(row=0, column=0, sticky="w")

    ctk.CTkLabel(header, text=f"{item['expansion']}  •  {item['category']}",
                 font=T.FONT_SMALL, text_color=T.TEXT_SECONDARY, anchor="w"
                 ).grid(row=1, column=0, sticky="w")

    # Precio + tendencia
    price_frame = ctk.CTkFrame(header, fg_color="transparent")
    price_frame.grid(row=0, column=1, rowspan=2, sticky="e")

    ctk.CTkLabel(price_frame, text=f"{item['last_price']:,.2f} g",
                 font=(T.FONT_FAMILY, 14, "bold"), text_color=T.GOLD_WOW
                 ).pack(side="left", padx=(0, 8))
    ctk.CTkLabel(price_frame, text=item["trend"],
                 font=T.FONT_SMALL, text_color=trend_color
                 ).pack(side="left", padx=(0, 12))

    # Botón expandir / eliminar
    def toggle_expand():
        expanded.set(not expanded.get())
        if expanded.get():
            _show_history(card, item["id"])
            toggle_btn.configure(text="▲")
        else:
            if hasattr(card, "_history_frame") and card._history_frame:
                card._history_frame.destroy()
                card._history_frame = None
            toggle_btn.configure(text="▼")

    toggle_btn = ctk.CTkButton(header, text="▼", width=30, height=28,
                                fg_color=T.BG_WIDGET, hover_color=T.BG_HOVER,
                                text_color=T.TEXT_SECONDARY, corner_radius=4,
                                command=toggle_expand)
    toggle_btn.grid(row=0, column=2, rowspan=2, sticky="e", padx=(0, 4))

    def delete_item():
        if messagebox.askyesno("Confirmar", f"¿Eliminar '{item['name']}' y su historial?"):
            db.delete_item(item["id"])
            _refresh_all(frame)

    ctk.CTkButton(header, text="🗑", width=30, height=28,
                  fg_color=T.BG_WIDGET, hover_color=T.CRIMSON,
                  text_color=T.TEXT_MUTED, corner_radius=4,
                  command=delete_item).grid(row=0, column=3, rowspan=2, sticky="e")

    card._history_frame = None


def _show_history(card, item_id: int):
    """Despliega el historial de precios de un item bajo su tarjeta."""
    history = db.get_price_history(item_id)

    hist_frame = ctk.CTkFrame(card, fg_color=T.BG_DEEP, corner_radius=4)
    hist_frame.pack(fill="x", padx=10, pady=(0, 10))
    card._history_frame = hist_frame

    if not history:
        ctk.CTkLabel(hist_frame, text="Sin registros de precio todavía.",
                     text_color=T.TEXT_MUTED, font=T.FONT_SMALL).pack(pady=8)
        return

    # Cabecera de la mini-tabla
    header_row = ctk.CTkFrame(hist_frame, fg_color=T.BG_WIDGET, corner_radius=3)
    header_row.pack(fill="x", pady=(4, 2))
    for col, w in [("Fecha", 150), ("Precio Neto/u", 110), ("Cantidad", 80), ("AH Cut", 70)]:
        ctk.CTkLabel(header_row, text=col, font=(T.FONT_FAMILY, 9, "bold"),
                     text_color=T.TEXT_SECONDARY, width=w, anchor="w"
                     ).pack(side="left", padx=(8, 4), pady=4)

    # Mostrar últimas 20 filas (las más recientes primero)
    for rec in reversed(history[-20:]):
        row = ctk.CTkFrame(hist_frame, fg_color="transparent")
        row.pack(fill="x")
        values = [
            (rec["recorded_at"][:16], T.TEXT_SECONDARY, 150),
            (f"{rec['unit_price']:,.4f} g",   T.GOLD_WOW,      110),
            (str(rec["quantity_sold"]),         T.TEXT_PRIMARY,   80),
            ("✓" if rec["ah_cut_applied"] else "✗", T.SUCCESS if rec["ah_cut_applied"] else T.DANGER, 70),
        ]
        for text, color, width in values:
            ctk.CTkLabel(row, text=text, font=T.FONT_SMALL, text_color=color,
                         width=width, anchor="w").pack(side="left", padx=(8, 4), pady=2)


def _refresh_all(frame):
    """Refresca tanto la lista de items como el combobox de precios."""
    _refresh_items_list(frame)

    all_items = db.get_all_items()
    names = [i["name"] for i in all_items]
    if hasattr(frame, "_price_item_cb"):
        frame._price_item_cb.configure(values=names if names else ["— Sin items —"])
        if names:
            frame._price_item_cb.set(names[0])
