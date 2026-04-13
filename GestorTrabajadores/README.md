# Gestor de Trabajadores

## Objetivo

Aplicación de consola para gestionar el directorio de empleados de una empresa y sus contratos laborales. Permite:

- Agregar, actualizar y eliminar empleados.
- Buscar y listar empleados con sus contratos.
- Asociar y actualizar contratos a empleados con fecha de inicio, fin y salario.
- Generar reportes: contratos vencidos, activos, próximos a vencer y empleados sin contrato.

Los datos se persisten automáticamente en un archivo JSON local.

## Requisitos

- Python 3.10+

## Instalación

```bash
# 1. Clonar o descomprimir el proyecto
# 2. Crear entorno virtual (recomendado)
python -m venv .venv
.venv\Scripts\activate      # Windows
source .venv/bin/activate   # Mac/Linux

# 3. Instalar dependencias
pip install -r requeriments.txt
```

## Ejecutar la aplicación

```bash
python main.py
```

## Ejecutar los tests

```bash
python -m pytest tests/ -v
```

---

## Ejemplo de uso

Al ejecutar `python main.py` aparece el menú principal:

```
╭──────────────────────────────────╮
│          Menú principal          │
│   ── Empleados ──                │
│  1   Agregar empleado            │
│  2   Actualizar empleado         │
│  3   Eliminar empleado           │
│  4   Buscar empleado             │
│  5   Listar todos los empleados  │
│                                  │
│   ── Contratos ──                │
│  6   Asociar contrato            │
│  7   Actualizar contrato         │
│                                  │
│   ── Reportes ──                 │
│  8   Contratos vencidos          │
│  9   Contratos activos           │
│  10  Contratos próximos a vencer │
│  11  Empleados sin contrato      │
│                                  │
│  0   Salir                       │
╰──────────────────────────────────╯
```

**Agregar un empleado** — opción `1`:
```
Nombre completo: Ana García
Cargo: Desarrolladora
✔  Empleado "Ana García" (Desarrolladora) agregado con ID 1.
```

**Actualizar un empleado** — opción `2`, muestra los valores actuales y permite dejar en blanco para conservarlos:
```
ID del empleado a actualizar: 1
Nombre (actual: Ana García) : Ana García López
Cargo  (actual: Desarrolladora):
✔  Empleado #1 actualizado: "Ana García López" — Desarrolladora.
```

**Eliminar un empleado** — opción `3`, pide confirmación antes de borrar:
```
ID del empleado a eliminar: 2
¿Eliminar a Luis Pérez? Esta acción no se puede deshacer: y
✔  Empleado "Luis Pérez" eliminado.
```

**Buscar un empleado** — opción `4`, muestra sus datos y la tabla de contratos con fechas coloreadas:
```
ID del empleado: 1
┌────────────┬────────────────────┐
│ ID         │ 1                  │
│ Nombre     │ Ana García López   │
│ Cargo      │ Desarrolladora     │
│ Contratos  │ 1                  │
└────────────┴────────────────────┘
 ID  │ Inicio     │ Fin        │ Salario
──────────────────────────────────────────
  1  │ 2025-01-01 │ 2025-12-31 │ $35,000.00
```

**Listar todos** — opción `5`:
```
 ID  │ Nombre             │ Cargo          │ Contratos
──────────────────────────────────────────────────────
  1  │ Ana García López   │ Desarrolladora │     1
  2  │ Luis Pérez         │ Diseñador      │     0
  2 empleado(s) en total.
```

**Asociar un contrato** — opción `6`:
```
ID del empleado: 1
Fecha de inicio (YYYY-MM-DD): 2025-01-01
Fecha de fin    (YYYY-MM-DD): 2025-12-31
Salario: 35000
✔  Contrato #1 asociado a Ana García López.
```

**Actualizar un contrato** — opción `7`, muestra los valores actuales y permite dejar en blanco para conservarlos:
```
ID del empleado: 1
ID del contrato a actualizar: 1
Nueva fecha de inicio (actual: 2025-01-01):
Nueva fecha de fin    (actual: 2025-12-31): 2026-06-30
Nuevo salario (actual: $35,000.00): 38000
✔  Contrato #1 actualizado correctamente.
```

**Contratos vencidos** — opción `8`, muestra los contratos cuya fecha de fin ya pasó:
```
 ID Empleado │ Nombre           │ ID Contrato │ Fecha fin
──────────────────────────────────────────────────────────
      1      │ Ana García López │      1      │ 2025-12-31
  1 contrato(s) vencido(s).
```

**Contratos activos** — opción `9`:
```
 ID Emp. │ Nombre           │ ID Cont. │ Inicio     │ Fin        │ Salario
───────────────────────────────────────────────────────────────────────────
    1    │ Ana García López │    1     │ 2025-01-01 │ 2026-06-30 │ $38,000.00
  1 contrato(s) activo(s).
```

**Contratos próximos a vencer** — opción `10`, pide ventana de días (por defecto 30):
```
Vencen en los próximos N días (Enter = 30): 15
 ID Emp. │ Nombre           │ ID Cont. │ Vence      │ Días restantes
──────────────────────────────────────────────────────────────────────
    1    │ Ana García López │    1     │ 2026-04-20 │      7
  1 contrato(s) próximos a vencer en 15 días.
```

**Empleados sin contrato** — opción `11`:
```
 ID  │ Nombre      │ Cargo
──────────────────────────────
  2  │ Luis Pérez  │ Diseñador
  1 empleado(s) sin contrato.
```

---

## Estructura

```
GestorTrabajadores/
├── main.py                  # Punto de entrada
├── requeriments.txt
├── data/
│   └── empleados.json       # Persistencia de datos
├── src/
│   ├── gestor_empleados.py
│   ├── gestor_contratos.py
│   └── models/
│       ├── empleado.py
│       └── contrato.py
└── tests/
    └── test_gestor_empleados.py
```
