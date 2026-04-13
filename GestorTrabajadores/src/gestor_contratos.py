import dataclasses
import json
import os
from datetime import date
from src.models.contrato import Contrato

RUTA_JSON = os.path.join(os.path.dirname(__file__), "..", "data", "empleados.json")


def asociar_contrato(
    id_empleado: int,
    fecha_inicio: str,
    fecha_fin: str,
    salario: float,
) -> dict:
    """Asocia un nuevo contrato a un empleado existente.

    Args:
        id_empleado: ID del empleado al que se asocia el contrato.
        fecha_inicio: Fecha de inicio en formato YYYY-MM-DD.
        fecha_fin: Fecha de fin en formato YYYY-MM-DD.
        salario: Salario del contrato.

    Returns:
        Dict con los datos del contrato creado.

    Raises:
        ValueError: Si la fecha de fin es anterior a la de inicio.
        ValueError: Si no existe ningún empleado con ese ID.
    """
    if fecha_fin < fecha_inicio:
        raise ValueError("La fecha de fin no puede ser anterior a la fecha de inicio.")
    datos = _cargar_datos()

    emp = next((e for e in datos["empleados"] if e["id"] == id_empleado), None)

    if not emp:
        raise ValueError(f"No se encontró ningún empleado con ID {id_empleado}.")

    nuevo_contrato = Contrato(
        id_contrato=_siguiente_id_contrato(emp["contratos"]),
        fecha_inicio=fecha_inicio,
        fecha_fin=fecha_fin,
        salario=salario,
    )
    emp["contratos"].append(dataclasses.asdict(nuevo_contrato))

    _guardar_datos(datos)

    return dataclasses.asdict(nuevo_contrato)


def listar_contratos_vencidos() -> list[dict]:
    """Retorna todos los contratos cuya fecha de fin ya ha pasado.

    Returns:
        Lista de dicts con id_empleado, nombre_empleado, id_contrato y fecha_fin.
    """
    datos = _cargar_datos()
    hoy = str(date.today())
    return [
        {
            "id_empleado": emp["id"],
            "nombre_empleado": emp["nombre"],
            "id_contrato": contrato["id_contrato"],
            "fecha_fin": contrato["fecha_fin"],
        }
        for emp in datos["empleados"]
        for contrato in emp["contratos"]
        if contrato["fecha_fin"] < hoy
    ]


def listar_contratos_activos() -> list[dict]:
    """Retorna todos los contratos vigentes a fecha de hoy.

    Returns:
        Lista de dicts con id_empleado, nombre_empleado, id_contrato,
        fecha_fin y salario.
    """
    datos = _cargar_datos()
    hoy = str(date.today())
    return [
        {
            "id_empleado": emp["id"],
            "nombre_empleado": emp["nombre"],
            "id_contrato": contrato["id_contrato"],
            "fecha_inicio": contrato["fecha_inicio"],
            "fecha_fin": contrato["fecha_fin"],
            "salario": contrato["salario"],
        }
        for emp in datos["empleados"]
        for contrato in emp["contratos"]
        if contrato["fecha_fin"] >= hoy
    ]


def listar_contratos_proximos_a_vencer(dias: int = 30) -> list[dict]:
    """Retorna contratos que vencen dentro de los próximos N días.

    Args:
        dias: Ventana de días a partir de hoy. Por defecto 30.

    Returns:
        Lista de dicts con id_empleado, nombre_empleado, id_contrato,
        fecha_fin y días restantes.
    """
    from datetime import timedelta

    datos = _cargar_datos()
    hoy = date.today()
    limite = str(hoy + timedelta(days=dias))
    hoy_str = str(hoy)
    resultado = []
    for emp in datos["empleados"]:
        for contrato in emp["contratos"]:
            if hoy_str <= contrato["fecha_fin"] <= limite:
                dias_restantes = (date.fromisoformat(contrato["fecha_fin"]) - hoy).days
                resultado.append({
                    "id_empleado": emp["id"],
                    "nombre_empleado": emp["nombre"],
                    "id_contrato": contrato["id_contrato"],
                    "fecha_fin": contrato["fecha_fin"],
                    "dias_restantes": dias_restantes,
                })
    return sorted(resultado, key=lambda c: c["fecha_fin"])


def actualizar_contrato(
    id_empleado: int,
    id_contrato: int,
    fecha_inicio: str,
    fecha_fin: str,
    salario: float,
) -> dict:
    """Actualiza los datos de un contrato existente.

    Args:
        id_empleado: ID del empleado propietario del contrato.
        id_contrato: ID del contrato a actualizar.
        fecha_inicio: Nueva fecha de inicio en formato YYYY-MM-DD.
        fecha_fin: Nueva fecha de fin en formato YYYY-MM-DD.
        salario: Nuevo salario.

    Returns:
        Dict con los datos actualizados del contrato.

    Raises:
        ValueError: Si la fecha de fin es anterior a la de inicio.
        ValueError: Si no existe el empleado o el contrato.
    """
    if fecha_fin < fecha_inicio:
        raise ValueError("La fecha de fin no puede ser anterior a la fecha de inicio.")

    datos = _cargar_datos()

    emp = next((e for e in datos["empleados"] if e["id"] == id_empleado), None)
    if not emp:
        raise ValueError(f"No se encontró ningún empleado con ID {id_empleado}.")

    contrato = next((c for c in emp["contratos"] if c["id_contrato"] == id_contrato), None)
    if not contrato:
        raise ValueError(f"No se encontró ningún contrato con ID {id_contrato}.")

    contrato["fecha_inicio"] = fecha_inicio
    contrato["fecha_fin"] = fecha_fin
    contrato["salario"] = salario

    _guardar_datos(datos)
    return dict(contrato)


def _siguiente_id_contrato(contratos: list[dict]) -> int:
    """Calcula el siguiente ID disponible para un contrato.

    Args:
        contratos: Lista de contratos existentes como dicts.

    Returns:
        El ID máximo existente + 1, o 1 si la lista está vacía.
    """
    if not contratos:
        return 1
    return max(c["id_contrato"] for c in contratos) + 1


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
