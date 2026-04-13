from dataclasses import dataclass,field
from .contrato import Contrato


@dataclass
class Empleado:
    id: int
    nombre: str
    cargo: str
    contratos: list[Contrato] = field(default_factory=list)

