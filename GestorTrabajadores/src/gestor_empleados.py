import json
import os
import dataclasses
from src.models.empleado import Empleado

RUTA_JSON = os.path.join(os.path.dirname(__file__), "..", "data", "empleados.json")

def _cargar_datos() -> dict:
    """Lee el archivo JSON y retorna el contenido como dict.
 
    Returns:
        Dict con la clave 'empleados' y una lista de empleados.
    """
    if not os.path.exists(RUTA_JSON):
        return {"empleados": []}
 
    with open(RUTA_JSON, "r", encoding="utf-8") as f:
        contenido = f.read().strip()
        if not contenido:
            return {"empleados": []}
        return json.loads(contenido)
 
 
def _guardar_datos(datos: dict) -> None:
    """Escribe el dict completo en el archivo JSON.
 
    Args:
        datos: Dict con la clave 'empleados' a persistir.
    """
    os.makedirs(os.path.dirname(RUTA_JSON), exist_ok=True)
 
    with open(RUTA_JSON, "w", encoding="utf-8") as f:
        json.dump(datos, f, indent=4, ensure_ascii=False)
 
 
def _siguiente_id(empleados: list[dict]) -> int:
    """Calcula el siguiente ID disponible.
 
    Args:
        empleados: Lista de empleados como dicts.
 
    Returns:
        El ID máximo existente + 1, o 1 si la lista está vacía.
    """
    if not empleados:
        return 1
    return max(e["id"] for e in empleados) + 1
 
 
 
def agregar_empleado(nombre: str, cargo: str) -> dict:
    """Agrega un nuevo empleado al archivo JSON.
 
    Args:
        nombre: Nombre completo del empleado.
        cargo: Cargo o puesto del empleado.
 
    Returns:
        El objeto Empleado recién creado y persistido.
 
    Raises:
        ValueError: Si el nombre o el cargo están vacíos.
    """
    if not nombre.strip():
        raise ValueError("El nombre no puede estar vacío.")
    if not cargo.strip():
        raise ValueError("El cargo no puede estar vacío.")
 
    # 1. Cargar datos existentes
    datos = _cargar_datos()
 
    # 2. Crear el nuevo empleado
    nuevo_empleado = Empleado(
        id=_siguiente_id(datos["empleados"]),
        nombre=nombre.strip(),
        cargo=cargo.strip(),
        contratos=[],
    )
 
    # 3. Añadir a la lista y guardar
    datos["empleados"].append(dataclasses.asdict(nuevo_empleado))
    _guardar_datos(datos)
 
    return dataclasses.asdict(nuevo_empleado)


def actualizar_empleado(id_empleado: int, nombre: str, cargo: str) -> dict | None:
    """Actualiza el nombre y cargo de un empleado existente.

    Args:
        id_empleado: ID del empleado a actualizar.
        nombre: Nuevo nombre del empleado.
        cargo: Nuevo cargo del empleado.

    Returns:
        Dict con los datos actualizados, o None si no existe.

    Raises:
        ValueError: Si el nombre o el cargo están vacíos.
    """
    if not nombre.strip():
        raise ValueError("El nombre no puede estar vacío.")
    if not cargo.strip():
        raise ValueError("El cargo no puede estar vacío.")

    datos = _cargar_datos()
    emp = next((e for e in datos["empleados"] if e["id"] == id_empleado), None)
    if not emp:
        return None

    emp["nombre"] = nombre.strip()
    emp["cargo"] = cargo.strip()
    _guardar_datos(datos)
    return dict(emp)


def eliminar_empleado(id_empleado):
    datos = _cargar_datos()
    empleados = datos["empleados"]
    empleado_a_eliminar = next((e for e in empleados if e["id"] == id_empleado), None)
    if empleado_a_eliminar:
        empleados.remove(empleado_a_eliminar)
        _guardar_datos(datos)
        return True
    return False

def obtener_empleados() -> list[dict]:
    """Retorna la lista completa de empleados desde el JSON."""
    return _cargar_datos()["empleados"]


def obtener_empleados_sin_contrato() -> list[dict]:
    """Retorna los empleados que no tienen ningún contrato asignado.

    Returns:
        Lista de dicts de empleados sin contratos.
    """
    return [
        emp for emp in _cargar_datos()["empleados"]
        if not emp.get("contratos")
    ]


def buscar_empleado(id_empleado):
    
    datos = _cargar_datos()
    empleados = datos["empleados"]
    return next((e for e in empleados if e["id"] == id_empleado), None)
