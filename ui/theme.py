"""
ui/theme.py
Paleta de colores y estilos unificados.
Modo oscuro estricto con acentos en rojo carmesí de la Horda.
Todos los widgets importan desde aquí para garantizar coherencia visual.
"""

# ---------------------------------------------------------------------------
# PALETA DE COLORES
# ---------------------------------------------------------------------------

# Fondos
BG_DEEP    = "#0A0A0B"   # Fondo principal (casi negro)
BG_PANEL   = "#111214"   # Paneles y tarjetas
BG_WIDGET  = "#1A1C1F"   # Inputs, tablas, campos
BG_HOVER   = "#222528"   # Estado hover de filas/botones

# Acentos Horda
CRIMSON        = "#8B0000"   # Rojo carmesí principal
CRIMSON_BRIGHT = "#C0392B"   # Hover / acento brillante
CRIMSON_GLOW   = "#FF2D2D"   # Resaltado máximo / éxito
GOLD_WOW       = "#C8A55A"   # Dorado WoW (para indicadores de oro)
GOLD_BRIGHT    = "#F0C060"   # Dorado brillante (highlight)

# Texto
TEXT_PRIMARY   = "#E8E4DC"   # Blanco cálido principal
TEXT_SECONDARY = "#8A8680"   # Gris apagado para subtítulos
TEXT_MUTED     = "#4A4745"   # Muy apagado, placeholders
TEXT_ACCENT    = CRIMSON_BRIGHT

# Bordes
BORDER         = "#2A2D31"
BORDER_ACCENT  = CRIMSON

# Estado
SUCCESS = "#2ECC71"
WARNING = "#F39C12"
DANGER  = CRIMSON_BRIGHT

# ---------------------------------------------------------------------------
# TIPOGRAFÍA
# ---------------------------------------------------------------------------

FONT_FAMILY    = "Segoe UI"   # Windows; fallback a TkDefaultFont
FONT_TITLE     = (FONT_FAMILY, 22, "bold")
FONT_SUBTITLE  = (FONT_FAMILY, 13, "bold")
FONT_BODY      = (FONT_FAMILY, 11)
FONT_SMALL     = (FONT_FAMILY, 9)
FONT_MONO      = ("Consolas", 10)
FONT_STAT      = (FONT_FAMILY, 28, "bold")  # Números grandes del dashboard

# ---------------------------------------------------------------------------
# DIMENSIONES
# ---------------------------------------------------------------------------

PAD_X  = 20
PAD_Y  = 14
RADIUS = 8   # corner_radius para CustomTkinter

# ---------------------------------------------------------------------------
# EXPANSIONES DISPONIBLES
# ---------------------------------------------------------------------------

EXPANSIONS = [
    "Midnight (TWW2)",
    "The War Within",
    "Dragonflight",
    "Shadowlands",
    "Battle for Azeroth",
    "Legion",
    "Warlords of Draenor",
    "Mists of Pandaria",
    "Cataclysm",
    "Wrath of the Lich King",
    "The Burning Crusade",
    "Classic / Vanilla",
]

CATEGORIES = [
    "Herb",
    "Ore / Metal",
    "Leather / Hide",
    "Cloth",
    "Gem",
    "Enchanting Material",
    "Crafting Component",
    "Transmog",
    "Mount / Pet",
    "Consumable",
    "Other",
]
