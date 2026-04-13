# Gestor de Trabajadores

Aplicación de consola para gestionar empleados y sus contratos.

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
