from dataclasses import dataclass


@dataclass
class Contrato:
    id_contrato: int
    fecha_inicio: str
    fecha_fin: str
    salario: float
