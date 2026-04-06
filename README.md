# ⚔ WoW Farm Tracker — Horde Edition

Aplicación de escritorio local, ligera y privada para gestionar sesiones de farmeo
y controlar tu economía en World of Warcraft (Retail: Midnight y expansiones anteriores).

## Stack Tecnológico

| Capa | Tecnología |
|------|-----------|
| GUI | CustomTkinter 5.x |
| BD | SQLite 3 (integrado en Python) |
| Lógica | Python 3.10+ |
| Exportación | csv (stdlib) |

---

## Estructura del Proyecto

```
wow_farm_tracker/
│
├── main.py                  # Punto de entrada; ventana principal + navegación
│
├── core/
│   ├── __init__.py
│   ├── database.py          # Capa de datos: esquema SQLite + todas las queries
│   └── logic.py             # Lógica de negocio: GPH, tendencias, exportación
│
├── ui/
│   ├── __init__.py
│   ├── theme.py             # Paleta de colores, fuentes y constantes visuales
│   ├── tab_dashboard.py     # Pestaña Dashboard (KPIs + tabla de items)
│   ├── tab_sessions.py      # Pestaña Sesiones (crear + historial)
│   ├── tab_items.py         # Pestaña Items & Precios (catálogo + historial AH)
│   └── tab_export.py        # Pestaña Exportación y utilidades
│
├── data/
│   └── wow_tracker.db       # Base de datos SQLite (se crea automáticamente)
│
├── assets/
│   └── icon.ico             # (Opcional) Icono de la ventana
│
└── requirements.txt
```

---

## Esquema de la Base de Datos

```sql
items          — Catálogo maestro de materiales/objetos
sessions       — Cada sesión de farmeo (zona, expansión, duración)
session_items  — Relación N:M sesión ↔ item (con cantidad farmeada)
price_history  — Historial de precios por item (precio neto post-AH cut)
expenses       — Gastos adicionales vinculados a una sesión
```

### Cómo se evita solapamiento en `price_history`

Cada fila de `price_history` es **un registro independiente** con timestamp `recorded_at`.
No hay upsert ni solapamiento: cada vez que registras una venta se inserta una fila nueva.
Esto permite calcular tendencias (últimos 5 precios), máximos históricos, etc.

---

## Instalación y Ejecución

### 1. Requisitos previos

- **Python 3.10 o superior** instalado y en el PATH.
  Verifica con: `python --version`

### 2. Crear entorno virtual (recomendado)

```bash
# Windows
python -m venv .venv
.venv\Scripts\activate

# macOS / Linux
python3 -m venv .venv
source .venv/bin/activate
```

### 3. Instalar dependencias

```bash
pip install -r requirements.txt
```

CustomTkinter es la **única dependencia externa**. SQLite y csv son parte de la stdlib de Python.

### 4. Ejecutar la aplicación

```bash
python main.py
```

La base de datos `data/wow_tracker.db` se crea automáticamente en el primer arranque.

---

## Guía de Uso Rápido

### Añadir materiales al catálogo
1. Ve a **📦 Items & Precios**
2. Rellena nombre, expansión y categoría → **+ Añadir Material**

### Registrar una sesión de farmeo
1. Ve a **⚔ Sesiones**
2. Rellena zona, expansión y duración en minutos
3. Pulsa **+ Añadir Item** para cada material farmeado (nombre + cantidad)
4. Añade gastos opcionales (reparaciones, consumibles, WoW Token...)
5. **💾 Guardar Sesión** — verás el GPH estimado al instante

### Registrar una venta en la AH
1. Ve a **📦 Items & Precios**
2. Selecciona el item en el combobox "Registrar Venta (AH)"
3. Introduce precio bruto unitario y cantidad vendida
4. El toggle **"Descontar 5% comisión AH"** descuenta automáticamente la comisión
5. **📈 Registrar Precio de Venta**

### Ver tendencias de precio
- En la tarjeta de cada item verás: **↑ Subiendo / ↓ Bajando / → Estable**
- Se calcula comparando los últimos 5 registros de precio
- Pulsa **▼** en cualquier tarjeta para ver el historial completo

### Exportar datos
1. Ve a **📤 Exportar**
2. Pulsa **💾 Seleccionar Ruta y Exportar**
3. Elige ubicación → se genera un `.csv` con tres secciones: Sesiones, Precios, Gastos

---

## Cálculos Principales

| Métrica | Fórmula |
|---------|---------|
| Precio neto | `precio_bruto × 0.95` (AH cut 5%) |
| GPH | `(oro_neto - gastos) / (minutos / 60)` |
| Tendencia | Promedio de diferencias entre últimos 5 precios |
| Beneficio neto | `Σ(precio_neto × cantidad) - Σgastos` por sesión |

---

## Notas Técnicas

- **Privacidad total**: todo funciona offline, sin APIs externas, sin telemetría.
- **SQLite con CASCADE**: borrar una sesión elimina automáticamente sus `session_items` y `expenses`.
- **Historial de precios no destructivo**: nunca se sobrescriben registros anteriores.
- El archivo `.db` puede abrirse con cualquier cliente SQLite (DB Browser, DBeaver, etc.).
