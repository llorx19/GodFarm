"""
main.py
Punto de entrada de la aplicación WoW Farm Tracker.
Inicializa la base de datos, configura CustomTkinter en modo oscuro
y construye la ventana principal con sus pestañas.
"""

import customtkinter as ctk
from core.database import initialize_database
from ui import theme as T
from ui import tab_dashboard, tab_sessions, tab_items, tab_export


# ---------------------------------------------------------------------------
# CONFIGURACIÓN GLOBAL DE CUSTOMTKINTER
# ---------------------------------------------------------------------------

ctk.set_appearance_mode("dark")
ctk.set_default_color_theme("dark-blue")  # Base; sobreescrita por nuestros colores


class WoWFarmTracker(ctk.CTk):
    """Ventana principal de la aplicación."""

    def __init__(self):
        super().__init__()

        # --- Metadatos de la ventana ---
        self.title("⚔  WoW Farm Tracker — Horde Edition")
        self.geometry("1280x780")
        self.minsize(1024, 680)
        self.configure(fg_color=T.BG_DEEP)

        # Icono (si existe assets/icon.ico)
        try:
            self.iconbitmap("assets/icon.ico")
        except Exception:
            pass

        # --- Construcción de la UI ---
        self._build_sidebar()
        self._build_content_area()
        self._switch_tab("dashboard")

    # ------------------------------------------------------------------
    # SIDEBAR DE NAVEGACIÓN VERTICAL
    # ------------------------------------------------------------------

    def _build_sidebar(self):
        """Barra lateral izquierda con logo y navegación."""
        self.sidebar = ctk.CTkFrame(self, fg_color=T.BG_PANEL, corner_radius=0,
                                    border_width=0, width=220)
        self.sidebar.pack(side="left", fill="y")
        self.sidebar.pack_propagate(False)

        # Logo / Título
        logo_frame = ctk.CTkFrame(self.sidebar, fg_color=T.CRIMSON, corner_radius=0, height=70)
        logo_frame.pack(fill="x")
        logo_frame.pack_propagate(False)

        ctk.CTkLabel(logo_frame, text="⚔", font=(T.FONT_FAMILY, 28),
                     text_color="white").pack(side="left", padx=(16, 8), pady=10)
        title_col = ctk.CTkFrame(logo_frame, fg_color="transparent")
        title_col.pack(side="left")
        ctk.CTkLabel(title_col, text="Farm Tracker",
                     font=(T.FONT_FAMILY, 13, "bold"), text_color="white").pack(anchor="w")
        ctk.CTkLabel(title_col, text="Horde Edition",
                     font=T.FONT_SMALL, text_color="#FFB0B0").pack(anchor="w")

        # Separador
        ctk.CTkFrame(self.sidebar, fg_color=T.BORDER, height=1).pack(fill="x")

        # Botones de navegación
        self._nav_buttons = {}
        nav_items = [
            ("dashboard", "🏠  Dashboard",        "dashboard"),
            ("sessions",  "⚔  Sesiones",          "sessions"),
            ("items",     "📦  Items & Precios",   "items"),
            ("export",    "📤  Exportar",          "export"),
        ]

        nav_frame = ctk.CTkFrame(self.sidebar, fg_color="transparent")
        nav_frame.pack(fill="x", pady=16, padx=10)

        for key, label, tab_key in nav_items:
            btn = ctk.CTkButton(
                nav_frame,
                text=label,
                anchor="w",
                font=T.FONT_BODY,
                fg_color="transparent",
                hover_color=T.BG_HOVER,
                text_color=T.TEXT_SECONDARY,
                corner_radius=T.RADIUS,
                height=40,
                command=lambda k=tab_key: self._switch_tab(k),
            )
            btn.pack(fill="x", pady=2)
            self._nav_buttons[key] = btn

        # Versión en el fondo del sidebar
        ctk.CTkLabel(self.sidebar, text="v1.0.0  •  SQLite Local",
                     font=T.FONT_SMALL, text_color=T.TEXT_MUTED
                     ).pack(side="bottom", pady=12)

    # ------------------------------------------------------------------
    # ÁREA DE CONTENIDO (pestañas)
    # ------------------------------------------------------------------

    def _build_content_area(self):
        """Frame principal que aloja las pestañas."""
        self.content = ctk.CTkFrame(self, fg_color=T.BG_DEEP, corner_radius=0)
        self.content.pack(side="left", fill="both", expand=True)

        # Construimos todas las pestañas y las ocultamos; mostramos la activa
        self._tabs: dict[str, ctk.CTkFrame] = {}

        builders = {
            "dashboard": tab_dashboard.build,
            "sessions":  tab_sessions.build,
            "items":     tab_items.build,
            "export":    tab_export.build,
        }

        for key, builder in builders.items():
            tab_frame = ctk.CTkFrame(self.content, fg_color=T.BG_DEEP, corner_radius=0)
            tab_frame.place(relx=0, rely=0, relwidth=1, relheight=1)
            builder(tab_frame)
            self._tabs[key] = tab_frame
            tab_frame.lower()  # Ocultar inicialmente

    def _switch_tab(self, key: str):
        """Muestra la pestaña indicada y actualiza el estado visual del sidebar."""
        # Ocultar todas
        for tab in self._tabs.values():
            tab.lower()

        # Mostrar la seleccionada
        if key in self._tabs:
            self._tabs[key].lift()

        # Actualizar estilo de botones del sidebar
        for btn_key, btn in self._nav_buttons.items():
            if btn_key == key:
                btn.configure(fg_color=T.CRIMSON, text_color="white",
                              hover_color=T.CRIMSON_BRIGHT)
            else:
                btn.configure(fg_color="transparent", text_color=T.TEXT_SECONDARY,
                              hover_color=T.BG_HOVER)


# ---------------------------------------------------------------------------
# ARRANQUE
# ---------------------------------------------------------------------------

if __name__ == "__main__":
    # 1. Inicializar BD (crea tablas si no existen)
    initialize_database()

    # 2. Lanzar la aplicación
    app = WoWFarmTracker()
    app.mainloop()
