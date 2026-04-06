"""
ui/tab_export.py
Pestaña de Exportación y utilidades.
Permite exportar a CSV, ver estadísticas globales y limpiar datos.
"""

import customtkinter as ctk
from tkinter import filedialog, messagebox
import os
from ui import theme as T
from core import logic
from core import database as db


def build(parent: ctk.CTkFrame) -> ctk.CTkFrame:
    frame = ctk.CTkFrame(parent, fg_color=T.BG_DEEP)
    frame.pack(fill="both", expand=True)

    _build_header(frame)

    content = ctk.CTkScrollableFrame(frame, fg_color=T.BG_DEEP, corner_radius=0)
    content.pack(fill="both", expand=True, padx=T.PAD_X, pady=T.PAD_Y)
    content.columnconfigure(0, weight=1)
    content.columnconfigure(1, weight=1)

    _build_export_card(content)
    _build_stats_card(content)
    _build_danger_zone(content)

    return frame


def _build_header(frame):
    header = ctk.CTkFrame(frame, fg_color=T.BG_PANEL, corner_radius=0)
    header.pack(fill="x")
    ctk.CTkLabel(header, text="📤  Exportación y Utilidades",
                 font=T.FONT_TITLE, text_color=T.TEXT_PRIMARY, anchor="w"
                 ).pack(side="left", padx=T.PAD_X, pady=T.PAD_Y)


def _section_card(parent, title: str, col: int) -> ctk.CTkFrame:
    card = ctk.CTkFrame(parent, fg_color=T.BG_PANEL, corner_radius=T.RADIUS,
                        border_width=1, border_color=T.BORDER)
    card.grid(row=0, column=col, sticky="nsew", padx=(0, 8 if col == 0 else 0), pady=8)
    ctk.CTkLabel(card, text=title, font=T.FONT_SUBTITLE,
                 text_color=T.CRIMSON_BRIGHT).pack(anchor="w", padx=16, pady=(14, 8))
    return card


def _build_export_card(parent):
    card = _section_card(parent, "📊  Exportar a CSV", col=0)

    ctk.CTkLabel(card, text=(
        "Exporta todas las sesiones, historial de precios y gastos\n"
        "a un archivo .csv para análisis externo o copia de seguridad."
    ), font=T.FONT_BODY, text_color=T.TEXT_SECONDARY,
       justify="left", wraplength=300).pack(anchor="w", padx=16, pady=(0, 12))

    # Path label
    path_label = ctk.CTkLabel(card, text="Sin ruta seleccionada",
                               font=T.FONT_SMALL, text_color=T.TEXT_MUTED)
    path_label.pack(anchor="w", padx=16, pady=(0, 4))

    result_label = ctk.CTkLabel(card, text="", font=T.FONT_SMALL,
                                 text_color=T.SUCCESS)
    result_label.pack(anchor="w", padx=16)

    def choose_and_export():
        filepath = filedialog.asksaveasfilename(
            defaultextension=".csv",
            filetypes=[("CSV files", "*.csv"), ("All files", "*.*")],
            initialfile="wow_farm_tracker_export.csv",
            title="Guardar exportación CSV"
        )
        if not filepath:
            return
        path_label.configure(text=filepath, text_color=T.TEXT_SECONDARY)
        try:
            rows = logic.export_to_csv(filepath)
            result_label.configure(
                text=f"✓ Exportado correctamente — {rows} filas escritas.",
                text_color=T.SUCCESS
            )
        except Exception as ex:
            result_label.configure(text=f"✗ Error: {ex}", text_color=T.DANGER)

    ctk.CTkButton(card, text="💾  Seleccionar Ruta y Exportar",
                  fg_color=T.CRIMSON, hover_color=T.CRIMSON_BRIGHT,
                  text_color="white", font=(T.FONT_FAMILY, 11, "bold"),
                  corner_radius=T.RADIUS, height=38,
                  command=choose_and_export).pack(fill="x", padx=16, pady=(12, 16))


def _build_stats_card(parent):
    card = _section_card(parent, "📈  Estadísticas Globales", col=1)

    stat_labels: list[tuple[str, str, ctk.CTkLabel]] = []

    row_defs = [
        ("Sesiones totales registradas", T.TEXT_PRIMARY),
        ("Horas totales farmeadas",      T.TEXT_PRIMARY),
        ("Beneficio neto acumulado",     T.GOLD_BRIGHT),
        ("Mejor GPH registrado",         T.CRIMSON_GLOW),
        ("Mejor zona",                   T.TEXT_SECONDARY),
        ("Material más rentable",        T.GOLD_WOW),
    ]

    for label, color in row_defs:
        row = ctk.CTkFrame(card, fg_color=T.BG_WIDGET, corner_radius=4)
        row.pack(fill="x", padx=14, pady=3)
        ctk.CTkLabel(row, text=label, font=T.FONT_SMALL,
                     text_color=T.TEXT_SECONDARY, anchor="w", width=220
                     ).pack(side="left", padx=10, pady=7)
        val_lbl = ctk.CTkLabel(row, text="—", font=(T.FONT_FAMILY, 11, "bold"),
                               text_color=color, anchor="e")
        val_lbl.pack(side="right", padx=10)
        stat_labels.append((label, color, val_lbl))

    ctk.CTkButton(card, text="⟳  Actualizar Estadísticas",
                  fg_color=T.BG_WIDGET, hover_color=T.BG_HOVER,
                  border_color=T.BORDER, border_width=1,
                  text_color=T.TEXT_SECONDARY, corner_radius=T.RADIUS,
                  command=lambda: _refresh_stats(stat_labels)
                  ).pack(fill="x", padx=14, pady=(10, 14))

    # Carga inicial
    _refresh_stats(stat_labels)


def _refresh_stats(stat_labels: list):
    """Reconsulta la BD y actualiza los labels de estadísticas."""
    stats = logic.get_dashboard_stats()
    values = [
        str(stats["total_sessions"]),
        f"{stats['total_hours']} h",
        f"{stats['total_net_gold']:,.0f} g",
        f"{stats['best_gph']:,.0f} g/h",
        stats["best_zone"],
        stats["best_item"],
    ]
    for (_, color, lbl), value in zip(stat_labels, values):
        lbl.configure(text=value, text_color=color)


def _build_danger_zone(parent):
    """Zona de acciones destructivas (segunda fila, ancho completo)."""
    card = ctk.CTkFrame(parent, fg_color=T.BG_PANEL, corner_radius=T.RADIUS,
                        border_width=1, border_color=T.CRIMSON)
    card.grid(row=1, column=0, columnspan=2, sticky="ew", pady=(8, 0))

    ctk.CTkLabel(card, text="⚠️  Zona de Peligro", font=T.FONT_SUBTITLE,
                 text_color=T.DANGER).pack(anchor="w", padx=16, pady=(14, 4))
    ctk.CTkLabel(card, text="Estas acciones son irreversibles. Exporta tus datos antes de proceder.",
                 font=T.FONT_SMALL, text_color=T.TEXT_SECONDARY).pack(anchor="w", padx=16, pady=(0, 10))

    btn_row = ctk.CTkFrame(card, fg_color="transparent")
    btn_row.pack(fill="x", padx=16, pady=(0, 14))

    def clear_price_history():
        if messagebox.askyesno("⚠️ Confirmar",
                               "¿Eliminar TODO el historial de precios?\nEsta acción no se puede deshacer."):
            conn = db.get_connection()
            conn.execute("DELETE FROM price_history")
            conn.commit()
            conn.close()
            messagebox.showinfo("✓", "Historial de precios eliminado.")

    def clear_all_sessions():
        if messagebox.askyesno("⚠️ Confirmar",
                               "¿Eliminar TODAS las sesiones y sus datos relacionados?\nEsta acción no se puede deshacer."):
            conn = db.get_connection()
            conn.execute("DELETE FROM sessions")
            conn.commit()
            conn.close()
            messagebox.showinfo("✓", "Todas las sesiones eliminadas.")

    ctk.CTkButton(btn_row, text="🗑  Borrar Historial de Precios",
                  fg_color=T.BG_WIDGET, hover_color=T.CRIMSON,
                  border_color=T.CRIMSON, border_width=1,
                  text_color=T.TEXT_SECONDARY, corner_radius=T.RADIUS,
                  command=clear_price_history).pack(side="left", padx=(0, 10))

    ctk.CTkButton(btn_row, text="🗑  Borrar Todas las Sesiones",
                  fg_color=T.BG_WIDGET, hover_color=T.CRIMSON,
                  border_color=T.CRIMSON, border_width=1,
                  text_color=T.TEXT_SECONDARY, corner_radius=T.RADIUS,
                  command=clear_all_sessions).pack(side="left")
