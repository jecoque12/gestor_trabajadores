import dataclasses
import json
import os
from datetime import date
from src.models.contrato import Contrato

RUTA_JSON = os.path.join(os.path.dirname(__file__), "..", "data", "empleados.json")


def asociar_contrato(id_empleado, fecha_inicio, fecha_fin, salario):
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


def listar_contratos_vencidos():
    datos = _cargar_datos()
    contratos_vencidos = []
    for emp in datos["empleados"]:
        for contrato in emp["contratos"]:
            if contrato["fecha_fin"] < str(date.today()):
                contratos_vencidos.append(
                    {
                        "id_empleado": emp["id"],
                        "nombre_empleado": emp["nombre"],
                        "id_contrato": contrato["id_contrato"],
                        "fecha_fin": contrato["fecha_fin"],
                    }
                )

    return contratos_vencidos


def _siguiente_id_contrato(contratos):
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
