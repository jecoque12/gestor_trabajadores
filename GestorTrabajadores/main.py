from rich.console import Console
from rich.table import Table
from rich.panel import Panel
from rich.prompt import Prompt, Confirm
from rich.text import Text
from rich import box
import sys
import src.gestor_contratos as gestor_contratos
import src.gestor_empleados as gestor_empleados

console = Console()

# ─────────────────────────────────────────────
# Datos desde el gestor
# ─────────────────────────────────────────────
def _empleados() -> list[dict]:
    return gestor_empleados.obtener_empleados()


# ─────────────────────────────────────────────
# Helpers visuales
# ─────────────────────────────────────────────

def limpiar():
    console.clear()


def mostrar_banner():
    banner = Text()
    banner.append("👥  DIRECTORIO DE EMPLEADOS\n", style="bold cyan")
    banner.append("    Sistema de gestión laboral", style="dim")
    console.print(Panel(banner, border_style="cyan", padding=(1, 4)))


def mostrar_menu():
    table = Table(box=box.SIMPLE, show_header=False, padding=(0, 2))
    table.add_column(style="bold cyan")
    table.add_column(style="white")

    table.add_row("1", "Agregar empleado")
    table.add_row("2", "Eliminar empleado")
    table.add_row("3", "Buscar empleado")
    table.add_row("4", "Listar todos los empleados")
    table.add_row("5", "Asociar contrato a empleado")
    table.add_row("6", "Contratos vencidos")
    table.add_row("0", "Salir")

    console.print(Panel(table, title="[bold]Menú principal[/bold]", border_style="cyan"))


def mostrar_empleado(emp: dict):
    table = Table(box=box.ROUNDED, border_style="cyan", show_header=False, padding=(0, 2))
    table.add_column(style="bold dim")
    table.add_column(style="white")

    table.add_row("ID",     str(emp["id"]))
    table.add_row("Nombre", emp["nombre"])
    table.add_row("Cargo",  emp["cargo"])
    table.add_row("Contratos", str(len(emp.get("contratos", []))))

    console.print(table)

    contratos = emp.get("contratos", [])
    if contratos:
        c_table = Table(box=box.SIMPLE, border_style="dim", header_style="bold dim", padding=(0, 2))
        c_table.add_column("ID",           justify="center", width=6)
        c_table.add_column("Inicio",       min_width=12)
        c_table.add_column("Fin",          min_width=12)
        c_table.add_column("Salario",      justify="right", min_width=12)

        for c in contratos:
            c_table.add_row(
                str(c["id_contrato"]),
                c["fecha_inicio"],
                c["fecha_fin"],
                f"${c['salario']:,.2f}",
            )

        console.print(Panel(c_table, title="[dim]Contratos[/dim]", border_style="dim"))


def mostrar_tabla_empleados(lista: list[dict]):
    if not lista:
        console.print("\n[yellow]⚠  No hay empleados registrados.[/yellow]\n")
        return

    table = Table(box=box.ROUNDED, border_style="cyan", header_style="bold cyan")
    table.add_column("ID",      justify="center", width=6)
    table.add_column("Nombre",  min_width=20)
    table.add_column("Cargo",   min_width=18)
    table.add_column("Contratos", justify="center", width=12)

    for emp in lista:
        table.add_row(
            str(emp["id"]),
            emp["nombre"],
            emp["cargo"],
            str(len(emp.get("contratos", []))),
        )

    console.print(table)


def ok(msg: str):
    console.print(f"\n[bold green]✔  {msg}[/bold green]\n")


def error(msg: str):
    console.print(f"\n[bold red]✘  {msg}[/bold red]\n")


def pausa():
    Prompt.ask("\n[dim]Pulsa Enter para continuar[/dim]", default="")


# ─────────────────────────────────────────────
# Acciones
# ─────────────────────────────────────────────

def agregar_empleado():
    limpiar()
    console.print(Panel("[bold cyan]Agregar empleado[/bold cyan]", border_style="cyan"))

    nombre = Prompt.ask("  Nombre completo").strip()
    if not nombre:
        error("El nombre no puede estar vacío.")
        pausa()
        return

    cargo = Prompt.ask("  Cargo").strip()
    if not cargo:
        error("El cargo no puede estar vacío.")
        pausa()
        return   
    
    emp = gestor_empleados.agregar_empleado(nombre, cargo)

    ok(f'Empleado "{nombre}" con cargo "{cargo}" agregado con ID {emp["id"]}.')
    pausa()


def eliminar_empleado():
    limpiar()
    console.print(Panel("[bold cyan]Eliminar empleado[/bold cyan]", border_style="cyan"))
    empleados = _empleados()
    mostrar_tabla_empleados(empleados)

    if not empleados:
        pausa()
        return

    try:
        id_input = int(Prompt.ask("  ID del empleado a eliminar"))
    except ValueError:
        error("ID inválido.")
        pausa()
        return

    emp = gestor_empleados.buscar_empleado(id_input)
    if not emp:
        error(f"No se encontró ningún empleado con ID {id_input}.")
        pausa()
        return

    confirmar = Confirm.ask(f'  ¿Eliminar a [bold]{emp["nombre"]}[/bold]?')
    if confirmar:
        gestor_empleados.eliminar_empleado(id_input)
        ok(f'Empleado "{emp["nombre"]}" eliminado.')
    else:
        console.print("\n[dim]Operación cancelada.[/dim]\n")

    pausa()


def buscar_empleado():
    limpiar()
    console.print(Panel("[bold cyan]Buscar empleado[/bold cyan]", border_style="cyan"))

    try:
        id_input = int(Prompt.ask("  ID del empleado"))
    except ValueError:
        error("ID inválido.")
        pausa()
        return

    emp = gestor_empleados.buscar_empleado(id_input)
    if emp:
        console.print()
        mostrar_empleado(emp)
    else:
        error(f"No se encontró ningún empleado con ID {id_input}.")

    pausa()


def listar_empleados():
    limpiar()
    console.print(Panel("[bold cyan]Todos los empleados[/bold cyan]", border_style="cyan"))
    mostrar_tabla_empleados(_empleados())
    pausa()
def listar_contratos_vencidos():
    limpiar()
    console.print(Panel("[bold cyan]Contratos vencidos[/bold cyan]", border_style="cyan"))

    vencidos = gestor_contratos.listar_contratos_vencidos()

    if not vencidos:
        console.print("\n[yellow]⚠  No hay contratos vencidos.[/yellow]\n")
        pausa()
        return

    table = Table(box=box.ROUNDED, border_style="cyan", header_style="bold cyan")
    table.add_column("ID Empleado", justify="center", width=12)
    table.add_column("Nombre",     min_width=20)
    table.add_column("ID Contrato", justify="center", width=12)
    table.add_column("Fecha fin",  min_width=12)

    for c in vencidos:
        table.add_row(
            str(c["id_empleado"]),
            c["nombre_empleado"],
            str(c["id_contrato"]),
            c["fecha_fin"],
        )

    console.print(table)
    pausa()


def asociar_contrato():
    limpiar()
    console.print(Panel("[bold cyan]Asociar contrato a empleado[/bold cyan]", border_style="cyan"))
    empleados = _empleados()
    mostrar_tabla_empleados(empleados)

    if not empleados:
        pausa()
        return

    try:
        id_input = int(Prompt.ask("  ID del empleado para asociar contrato"))
    except ValueError:
        error("ID inválido.")
        pausa()
        return

    emp = gestor_empleados.buscar_empleado(id_input)
    if not emp:
        error(f"No se encontró ningún empleado con ID {id_input}.")
        pausa()
        return

    fecha_inicio = Prompt.ask("  Fecha de inicio (YYYY-MM-DD)").strip()
    fecha_fin = Prompt.ask("  Fecha de fin (YYYY-MM-DD)").strip()
    salario_input = Prompt.ask("  Salario").strip()

    try:
        salario = float(salario_input)
    except ValueError:
        error("Salario inválido.")
        pausa()
        return

    try:
        contrato = gestor_contratos.asociar_contrato(id_input, fecha_inicio, fecha_fin, salario)
        ok(f"Contrato asociado al empleado {emp['nombre']} con ID de contrato {contrato['id_contrato']}.")
    except ValueError as e:
        error(str(e))

    pausa()

# ─────────────────────────────────────────────
# Bucle principal
# ─────────────────────────────────────────────

ACCIONES = {
    "1": agregar_empleado,
    "2": eliminar_empleado,
    "3": buscar_empleado,
    "4": listar_empleados,
    "5": asociar_contrato,
    "6": listar_contratos_vencidos,
}


def main():
    while True:
        limpiar()
        mostrar_banner()
        mostrar_menu()

        opcion = Prompt.ask("  Elige una opción", choices=["0", "1", "2", "3", "4", "5", "6"])

        if opcion == "0":
            limpiar()
            console.print("\n[bold cyan]¡Hasta luego! 👋[/bold cyan]\n")
            sys.exit(0)

        accion = ACCIONES.get(opcion)
        if accion:
            accion()


if __name__ == "__main__":
    main()