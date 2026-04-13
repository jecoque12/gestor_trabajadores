import json
import pytest

import src.gestor_contratos as gestor_contratos
import src.gestor_empleados as gestor_empleados


# ─────────────────────────────────────────────
# Fixture: JSON temporal para no tocar datos reales
# ─────────────────────────────────────────────

@pytest.fixture(autouse=True)
def json_temporal(tmp_path, monkeypatch):
    """Redirige RUTA_JSON de ambos gestores a un archivo temporal vacío para cada test."""
    ruta_temp = str(tmp_path / "empleados.json")
    monkeypatch.setattr(gestor_empleados, "RUTA_JSON", ruta_temp)
    monkeypatch.setattr(gestor_contratos, "RUTA_JSON", ruta_temp)


# ─────────────────────────────────────────────
# Tests: agregar_empleado
# ─────────────────────────────────────────────

def test_agregar_empleado_devuelve_datos_correctos():
    """El empleado devuelto tiene los datos que le pasamos."""
    # Act
    emp = gestor_empleados.agregar_empleado("Ana García", "Desarrolladora")

    # Assert
    assert emp["nombre"] == "Ana García"
    assert emp["cargo"] == "Desarrolladora"
    assert emp["contratos"] == []


def test_agregar_empleado_asigna_id_autoincremental():
    """El primer empleado recibe ID 1 y el siguiente ID 2."""
    # Act
    emp1 = gestor_empleados.agregar_empleado("Ana García", "Desarrolladora")
    emp2 = gestor_empleados.agregar_empleado("Luis Pérez", "Diseñador")

    # Assert
    assert emp1["id"] == 1
    assert emp2["id"] == 2


def test_agregar_empleado_persiste_en_json(tmp_path, monkeypatch):
    """El empleado quedó guardado en el archivo JSON."""
    # Arrange
    ruta_temp = tmp_path / "empleados.json"
    monkeypatch.setattr(gestor_empleados, "RUTA_JSON", str(ruta_temp))

    # Act
    gestor_empleados.agregar_empleado("Ana García", "Desarrolladora")

    # Assert
    datos = json.loads(ruta_temp.read_text(encoding="utf-8"))
    assert len(datos["empleados"]) == 1
    assert datos["empleados"][0]["nombre"] == "Ana García"


def test_agregar_empleado_nombre_vacio_lanza_error():
    """Nombre vacío debe lanzar ValueError."""
    # Arrange / Act / Assert
    with pytest.raises(ValueError, match="nombre"):
        gestor_empleados.agregar_empleado("", "Desarrolladora")


def test_agregar_empleado_cargo_vacio_lanza_error():
    """Cargo vacío debe lanzar ValueError."""
    # Arrange / Act / Assert
    with pytest.raises(ValueError, match="cargo"):
        gestor_empleados.agregar_empleado("Ana García", "")

# ─────────────────────────────────────────────
# Tests: eliminar_empleado
# ─────────────────────────────────────────────

def test_eliminar_empleado_elimina_correctamente():
    """Eliminar un empleado existente devuelve True."""
    # Arrange
    emp = gestor_empleados.agregar_empleado("Ana García", "Desarrolladora")

    # Act
    resultado = gestor_empleados.eliminar_empleado(emp["id"])
    deleted_emp = gestor_empleados.buscar_empleado(emp["id"])

    # Assert

    assert resultado is True
    assert deleted_emp is None

def test_eliminar_empleado_id_inexistente_devuelve_false():
    """Eliminar un ID que no existe devuelve False."""
    # Arrange / Act / Assert
    assert gestor_empleados.eliminar_empleado(999) is False


# ─────────────────────────────────────────────
# Tests: buscar_empleado
# ─────────────────────────────────────────────
def test_buscar_empleado_id_existente_devuelve_empleado():
    """Buscar un ID existente devuelve el empleado correcto."""
    # Arrange
    emp = gestor_empleados.agregar_empleado("Ana García", "Desarrolladora")

    # Act
    encontrado = gestor_empleados.buscar_empleado(emp["id"])

    # Assert
    assert encontrado is not None
    assert encontrado["id"] == emp["id"]
    assert encontrado["nombre"] == emp["nombre"]
    assert encontrado["cargo"] == emp["cargo"]

def test_buscar_empleado_id_inexistente_devuelve_none():
    """Buscar un ID que no existe devuelve None."""
    # Arrange / Act / Assert
    assert gestor_empleados.buscar_empleado(999) is None

# ─────────────────────────────────────────────
# Tests: empleado tiene contrato
# ─────────────────────────────────────────────

def test_empleado_contrato_asociado():
    """Un empleado con contrato asociado debe tenerlo reflejado en su lista de contratos."""
    # Arrange
    emp = gestor_empleados.agregar_empleado("Ana García", "Desarrolladora")
    id_emp = emp["id"]

    # Act
    contrato = gestor_contratos.asociar_contrato(
        id_empleado=id_emp,
        fecha_inicio="2024-01-01",
        fecha_fin="2024-12-31",
        salario=3000.0
    )

    emp_actualizado = gestor_empleados.buscar_empleado(id_emp)

    # Assert
    assert len(emp_actualizado["contratos"]) == 1
    assert emp_actualizado["contratos"][0]["id_contrato"] == contrato["id_contrato"]