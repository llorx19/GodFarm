"""
ui/tab_dashboard.py
Pestaña de Dashboard principal.
Muestra KPIs globales, el mejor item y la tabla de items con tendencias.
"""

import customtkinter as ctk
from ui import theme as T
from core import logic


def build(parent: ctk.CTkFrame) -> ctk.CTkFrame:
    """
    Construye y devuelve el frame completo del dashboard.
    `parent` es el frame contenedor de la pestaña.
    """
    frame = ctk.CTkFrame(parent, fg_color=T.BG_DEEP)
    frame.pack(fill="both", expand=True)

    # Referencia para poder refrescar
    frame._widgets = {}

    _build_header(frame)
    _build_kpi_row(frame)
    _build_items_table(frame)

    return frame


def _build_header(frame: ctk.CTkFrame):
    header = ctk.CTkFrame(frame, fg_color=T.BG_PANEL, corner_radius=0,
                          border_width=0, border_color=T.BORDER)
    header.pack(fill="x", padx=0, pady=(0, 2))

    # Símbolo de la Horda + título
    ctk.CTkLabel(
        header,
        text="⚔  WoW Farm Tracker — Dashboard",
        font=T.FONT_TITLE,
        text_color=T.TEXT_PRIMARY,
        anchor="w",
    ).pack(side="left", padx=T.PAD_X, pady=T.PAD_Y)

    ctk.CTkButton(
        header,
        text="⟳  Actualizar",
        font=T.FONT_BODY,
        fg_color=T.BG_WIDGET,
        hover_color=T.BG_HOVER,
        border_color=T.BORDER,
        border_width=1,
        text_color=T.TEXT_SECONDARY,
        corner_radius=T.RADIUS,
        width=120,
        command=lambda: refresh(frame),
    ).pack(side="right", padx=T.PAD_X, pady=T.PAD_Y)


def _kpi_card(parent, label: str, value: str, color: str = T.GOLD_WOW) -> ctk.CTkFrame:
    """Crea una tarjeta de KPI con etiqueta y valor grande."""
    card = ctk.CTkFrame(parent, fg_color=T.BG_PANEL, corner_radius=T.RADIUS,
                        border_width=1, border_color=T.BORDER)
    ctk.CTkLabel(card, text=label, font=T.FONT_SMALL,
                 text_color=T.TEXT_SECONDARY).pack(anchor="w", padx=14, pady=(12, 0))
    lbl = ctk.CTkLabel(card, text=value, font=T.FONT_STAT, text_color=color)
    lbl.pack(anchor="w", padx=14, pady=(2, 14))
    card._value_label = lbl
    return card


def _build_kpi_row(frame: ctk.CTkFrame):
    stats = logic.get_dashboard_stats()

    row = ctk.CTkFrame(frame, fg_color=T.BG_DEEP)
    row.pack(fill="x", padx=T.PAD_X, pady=(T.PAD_Y, 4))

    # Los 4 KPIs principales
    kpis = [
        ("💰  Beneficio Neto Total",  f"{stats['total_net_gold']:,.0f} g",  T.GOLD_BRIGHT),
        ("⏱  Horas Farmeadas",        f"{stats['total_hours']} h",           T.TEXT_PRIMARY),
        ("🔥  Mejor GPH",              f"{stats['best_gph']:,.0f} g/h\n{stats['best_zone']}", T.CRIMSON_GLOW),
        ("🏆  Mejor Material",         f"{stats['best_item']}\n{stats['best_item_gold']:,.0f} g", T.GOLD_WOW),
    ]

    cards = []
    for i, (label, value, color) in enumerate(kpis):
        card = _kpi_card(row, label, value, color)
        card.grid(row=0, column=i, sticky="nsew", padx=(0, 8 if i < 3 else 0))
        cards.append(card)

    for i in range(4):
        row.columnconfigure(i, weight=1)

    frame._widgets["kpi_row"] = row
    frame._widgets["kpi_cards"] = cards
    frame._widgets["kpi_data"] = kpis


def _build_items_table(frame: ctk.CTkFrame):
    """Tabla de items con precio actual y tendencia."""
    section = ctk.CTkFrame(frame, fg_color=T.BG_DEEP)
    section.pack(fill="both", expand=True, padx=T.PAD_X, pady=(8, T.PAD_Y))

    ctk.CTkLabel(section, text="Catálogo de Materiales — Precios y Tendencias",
                 font=T.FONT_SUBTITLE, text_color=T.TEXT_PRIMARY,
                 anchor="w").pack(fill="x", pady=(0, 8))

    # Cabecera de la tabla
    headers = ["Material", "Expansión", "Categoría", "Último Precio", "Registros", "Tendencia"]
    widths   = [220, 160, 130, 110, 80, 100]
    colors   = [T.TEXT_SECONDARY] * 6

    header_row = ctk.CTkFrame(section, fg_color=T.BG_PANEL, corner_radius=4)
    header_row.pack(fill="x", pady=(0, 2))
    for i, (h, w) in enumerate(zip(headers, widths)):
        ctk.CTkLabel(header_row, text=h, font=(T.FONT_FAMILY, 10, "bold"),
                     text_color=T.TEXT_SECONDARY, width=w, anchor="w"
                     ).pack(side="left", padx=(10 if i == 0 else 4, 4), pady=6)

    # Scroll de filas
    scroll = ctk.CTkScrollableFrame(section, fg_color=T.BG_DEEP, corner_radius=4)
    scroll.pack(fill="both", expand=True)

    frame._widgets["items_scroll"] = scroll
    _populate_items_table(scroll, widths)


def _populate_items_table(scroll, widths):
    """Limpia y rellena la tabla de items."""
    for w in scroll.winfo_children():
        w.destroy()

    items = logic.get_items_with_stats()
    if not items:
        ctk.CTkLabel(scroll, text="No hay materiales registrados todavía.",
                     text_color=T.TEXT_MUTED, font=T.FONT_BODY).pack(pady=30)
        return

    # Colores de tendencia
    trend_colors = {
        "↑ Subiendo": T.SUCCESS,
        "↓ Bajando": T.DANGER,
        "→ Estable":  T.TEXT_SECONDARY,
        "→ Sin datos": T.TEXT_MUTED,
    }

    for idx, item in enumerate(items):
        bg = T.BG_WIDGET if idx % 2 == 0 else T.BG_PANEL
        row = ctk.CTkFrame(scroll, fg_color=bg, corner_radius=3)
        row.pack(fill="x", pady=1)

        values = [
            (item["name"],          T.TEXT_PRIMARY,  widths[0]),
            (item["expansion"],     T.TEXT_SECONDARY, widths[1]),
            (item["category"],      T.TEXT_SECONDARY, widths[2]),
            (f"{item['last_price']:,.2f} g", T.GOLD_WOW, widths[3]),
            (str(item["price_records"]), T.TEXT_SECONDARY, widths[4]),
            (item["trend"],         trend_colors.get(item["trend"], T.TEXT_SECONDARY), widths[5]),
        ]

        for i, (text, color, width) in enumerate(values):
            ctk.CTkLabel(row, text=text, font=T.FONT_BODY, text_color=color,
                         width=width, anchor="w"
                         ).pack(side="left", padx=(10 if i == 0 else 4, 4), pady=5)


def refresh(frame: ctk.CTkFrame):
    """Recarga todos los datos del dashboard."""
    stats = logic.get_dashboard_stats()

    # Actualiza KPI cards si existen
    cards = frame._widgets.get("kpi_cards", [])
    kpi_data = [
        (f"{stats['total_net_gold']:,.0f} g", T.GOLD_BRIGHT),
        (f"{stats['total_hours']} h",          T.TEXT_PRIMARY),
        (f"{stats['best_gph']:,.0f} g/h\n{stats['best_zone']}", T.CRIMSON_GLOW),
        (f"{stats['best_item']}\n{stats['best_item_gold']:,.0f} g", T.GOLD_WOW),
    ]
    for card, (value, color) in zip(cards, kpi_data):
        card._value_label.configure(text=value, text_color=color)

    # Refresca tabla de items
    scroll = frame._widgets.get("items_scroll")
    if scroll:
        widths = [220, 160, 130, 110, 80, 100]
        _populate_items_table(scroll, widths)
