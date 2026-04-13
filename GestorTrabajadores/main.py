from rich.console import Console
from rich.table import Table
from rich.panel import Panel
from rich.prompt import Prompt, Confirm
from rich.text import Text
from rich import box
from datetime import date
import sys
import src.gestor_contratos as gestor_contratos
import src.gestor_empleados as gestor_empleados

console = Console()
HOY = str(date.today())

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
    table.add_column(style="bold cyan", width=4)
    table.add_column(style="white")

    table.add_row("", "[dim]── Empleados ──[/dim]")
    table.add_row("1", "Agregar empleado")
    table.add_row("2", "Actualizar empleado")
    table.add_row("3", "Eliminar empleado")
    table.add_row("4", "Buscar empleado")
    table.add_row("5", "Listar todos los empleados")
    table.add_row("", "")
    table.add_row("", "[dim]── Contratos ──[/dim]")
    table.add_row("6", "Asociar contrato a empleado")
    table.add_row("7", "Actualizar contrato")
    table.add_row("", "")
    table.add_row("", "[dim]── Reportes ──[/dim]")
    table.add_row("8", "Contratos vencidos")
    table.add_row("9", "Contratos activos")
    table.add_row("10", "Contratos próximos a vencer")
    table.add_row("11", "Empleados sin contrato")
    table.add_row("", "")
    table.add_row("0", "[dim]Salir[/dim]")

    console.print(Panel(table, title="[bold]Menú principal[/bold]", border_style="cyan"))


def _color_fecha(fecha: str) -> str:
    """Devuelve la fecha coloreada: rojo si vencida, verde si vigente."""
    if fecha < HOY:
        return f"[red]{fecha}[/red]"
    return f"[green]{fecha}[/green]"


def mostrar_empleado(emp: dict):
    table = Table(box=box.ROUNDED, border_style="cyan", show_header=False, padding=(0, 2))
    table.add_column(style="bold dim")
    table.add_column(style="white")

    table.add_row("ID",        str(emp["id"]))
    table.add_row("Nombre",    emp["nombre"])
    table.add_row("Cargo",     emp["cargo"])
    table.add_row("Contratos", str(len(emp.get("contratos", []))))

    console.print(table)

    contratos = emp.get("contratos", [])
    if contratos:
        c_table = Table(box=box.SIMPLE, border_style="dim", header_style="bold dim", padding=(0, 2))
        c_table.add_column("ID",      justify="center", width=6)
        c_table.add_column("Inicio",  min_width=12)
        c_table.add_column("Fin",     min_width=12)
        c_table.add_column("Salario", justify="right", min_width=12)

        for c in contratos:
            c_table.add_row(
                str(c["id_contrato"]),
                c["fecha_inicio"],
                _color_fecha(c["fecha_fin"]),
                f"${c['salario']:,.2f}",
            )

        console.print(Panel(c_table, title="[dim]Contratos[/dim]", border_style="dim"))


def mostrar_tabla_empleados(lista: list[dict]):
    if not lista:
        console.print("\n[yellow]⚠  No hay empleados registrados.[/yellow]\n")
        return

    table = Table(box=box.ROUNDED, border_style="cyan", header_style="bold cyan")
    table.add_column("ID",        justify="center", width=6)
    table.add_column("Nombre",    min_width=20)
    table.add_column("Cargo",     min_width=18)
    table.add_column("Contratos", justify="center", width=12)

    for emp in lista:
        table.add_row(
            str(emp["id"]),
            emp["nombre"],
            emp["cargo"],
            str(len(emp.get("contratos", []))),
        )

    console.print(table)
    console.print(f"[dim]  {len(lista)} empleado(s) en total.[/dim]\n")


def ok(msg: str):
    console.print(f"\n[bold green]✔  {msg}[/bold green]\n")


def error(msg: str):
    console.print(f"\n[bold red]✘  {msg}[/bold red]\n")


def info(msg: str):
    console.print(f"\n[dim]ℹ  {msg}[/dim]\n")


def pausa():
    Prompt.ask("\n[dim]Pulsa Enter para continuar[/dim]", default="")


# ─────────────────────────────────────────────
# Helpers de entrada validada
# ─────────────────────────────────────────────

def _pedir_int(prompt: str) -> int | None:
    """Pide un entero por consola. Retorna None si el usuario no introduce nada."""
    while True:
        valor = Prompt.ask(prompt).strip()
        if not valor:
            return None
        if valor.isdigit():
            return int(valor)
        error("Introduce un número entero válido.")


def _pedir_float(prompt: str) -> float | None:
    """Pide un float por consola. Retorna None si el usuario no introduce nada."""
    while True:
        valor = Prompt.ask(prompt).strip()
        if not valor:
            return None
        try:
            return float(valor)
        except ValueError:
            error("Introduce un número válido (ej: 35000.50).")


def _pedir_fecha(prompt: str, actual: str = "") -> str:
    """Pide una fecha en formato YYYY-MM-DD con reintento."""
    hint = f"{prompt} [dim](YYYY-MM-DD{f', actual: {actual}' if actual else ''})[/dim]"
    while True:
        valor = Prompt.ask(hint).strip()
        if not valor and actual:
            return actual
        partes = valor.split("-")
        if len(partes) == 3 and len(partes[0]) == 4 and all(p.isdigit() for p in partes):
            return valor
        error("Formato de fecha inválido. Usa YYYY-MM-DD (ej: 2025-01-31).")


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
    ok(f'Empleado "{nombre}" ({cargo}) agregado con ID [bold]{emp["id"]}[/bold].')
    pausa()


def actualizar_empleado():
    limpiar()
    console.print(Panel("[bold cyan]Actualizar empleado[/bold cyan]", border_style="cyan"))
    mostrar_tabla_empleados(_empleados())

    id_input = _pedir_int("  ID del empleado a actualizar")
    if id_input is None:
        info("Operación cancelada.")
        pausa()
        return

    emp = gestor_empleados.buscar_empleado(id_input)
    if not emp:
        error(f"No se encontró ningún empleado con ID {id_input}.")
        pausa()
        return

    console.print(f"\n  [dim]Deja en blanco para conservar el valor actual.[/dim]\n")

    nombre_input = Prompt.ask(
        f"  Nombre [dim](actual: {emp['nombre']})[/dim]"
    ).strip()
    cargo_input = Prompt.ask(
        f"  Cargo  [dim](actual: {emp['cargo']})[/dim]"
    ).strip()

    nombre = nombre_input or emp["nombre"]
    cargo  = cargo_input  or emp["cargo"]

    try:
        gestor_empleados.actualizar_empleado(id_input, nombre, cargo)
        ok(f'Empleado [bold]#{id_input}[/bold] actualizado: "{nombre}" — {cargo}.')
    except ValueError as e:
        error(str(e))

    pausa()


def eliminar_empleado():
    limpiar()
    console.print(Panel("[bold cyan]Eliminar empleado[/bold cyan]", border_style="cyan"))
    empleados = _empleados()
    mostrar_tabla_empleados(empleados)

    if not empleados:
        pausa()
        return

    id_input = _pedir_int("  ID del empleado a eliminar")
    if id_input is None:
        info("Operación cancelada.")
        pausa()
        return

    emp = gestor_empleados.buscar_empleado(id_input)
    if not emp:
        error(f"No se encontró ningún empleado con ID {id_input}.")
        pausa()
        return

    confirmar = Confirm.ask(f'  ¿Eliminar a [bold]{emp["nombre"]}[/bold]? Esta acción no se puede deshacer')
    if confirmar:
        gestor_empleados.eliminar_empleado(id_input)
        ok(f'Empleado "{emp["nombre"]}" eliminado.')
    else:
        info("Operación cancelada.")

    pausa()


def buscar_empleado():
    limpiar()
    console.print(Panel("[bold cyan]Buscar empleado[/bold cyan]", border_style="cyan"))

    id_input = _pedir_int("  ID del empleado")
    if id_input is None:
        info("Operación cancelada.")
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
    table.add_column("ID Empleado",  justify="center", width=12)
    table.add_column("Nombre",       min_width=20)
    table.add_column("ID Contrato",  justify="center", width=12)
    table.add_column("Fecha fin",    min_width=12)

    for c in vencidos:
        table.add_row(
            str(c["id_empleado"]),
            c["nombre_empleado"],
            str(c["id_contrato"]),
            f"[red]{c['fecha_fin']}[/red]",
        )

    console.print(table)
    console.print(f"[dim]  {len(vencidos)} contrato(s) vencido(s).[/dim]\n")
    pausa()


def asociar_contrato():
    limpiar()
    console.print(Panel("[bold cyan]Asociar contrato a empleado[/bold cyan]", border_style="cyan"))
    empleados = _empleados()
    mostrar_tabla_empleados(empleados)

    if not empleados:
        pausa()
        return

    id_input = _pedir_int("  ID del empleado")
    if id_input is None:
        info("Operación cancelada.")
        pausa()
        return

    emp = gestor_empleados.buscar_empleado(id_input)
    if not emp:
        error(f"No se encontró ningún empleado con ID {id_input}.")
        pausa()
        return

    console.print(f"\n  Asociando contrato a [bold]{emp['nombre']}[/bold] ({emp['cargo']})\n")

    fecha_inicio = _pedir_fecha("  Fecha de inicio")
    fecha_fin    = _pedir_fecha("  Fecha de fin   ")
    salario      = _pedir_float("  Salario [dim](ej: 35000.00)[/dim]")

    if salario is None:
        info("Operación cancelada.")
        pausa()
        return

    try:
        contrato = gestor_contratos.asociar_contrato(id_input, fecha_inicio, fecha_fin, salario)
        ok(f"Contrato [bold]#{contrato['id_contrato']}[/bold] asociado a {emp['nombre']}.")
    except ValueError as e:
        error(str(e))

    pausa()


def actualizar_contrato():
    limpiar()
    console.print(Panel("[bold cyan]Actualizar contrato[/bold cyan]", border_style="cyan"))
    mostrar_tabla_empleados(_empleados())

    id_emp = _pedir_int("  ID del empleado")
    if id_emp is None:
        info("Operación cancelada.")
        pausa()
        return

    emp = gestor_empleados.buscar_empleado(id_emp)
    if not emp:
        error(f"No se encontró ningún empleado con ID {id_emp}.")
        pausa()
        return

    if not emp.get("contratos"):
        error("Este empleado no tiene contratos.")
        pausa()
        return

    mostrar_empleado(emp)

    id_contrato = _pedir_int("  ID del contrato a actualizar")
    if id_contrato is None:
        info("Operación cancelada.")
        pausa()
        return

    contrato_actual = next(
        (c for c in emp["contratos"] if c["id_contrato"] == id_contrato), None
    )
    if not contrato_actual:
        error(f"No se encontró ningún contrato con ID {id_contrato}.")
        pausa()
        return

    console.print("\n  [dim]Deja en blanco para conservar el valor actual.[/dim]\n")

    fecha_inicio = _pedir_fecha("  Nueva fecha de inicio", actual=contrato_actual["fecha_inicio"])
    fecha_fin    = _pedir_fecha("  Nueva fecha de fin   ", actual=contrato_actual["fecha_fin"])
    salario      = _pedir_float(
        f"  Nuevo salario [dim](actual: ${contrato_actual['salario']:,.2f})[/dim]"
    )
    if salario is None:
        salario = contrato_actual["salario"]

    try:
        gestor_contratos.actualizar_contrato(id_emp, id_contrato, fecha_inicio, fecha_fin, salario)
        ok(f"Contrato [bold]#{id_contrato}[/bold] actualizado correctamente.")
    except ValueError as e:
        error(str(e))

    pausa()


def listar_contratos_activos():
    limpiar()
    console.print(Panel("[bold cyan]Contratos activos[/bold cyan]", border_style="cyan"))

    activos = gestor_contratos.listar_contratos_activos()

    if not activos:
        console.print("\n[yellow]⚠  No hay contratos activos.[/yellow]\n")
        pausa()
        return

    table = Table(box=box.ROUNDED, border_style="cyan", header_style="bold cyan")
    table.add_column("ID Emp.",     justify="center", width=8)
    table.add_column("Nombre",      min_width=20)
    table.add_column("ID Cont.",    justify="center", width=8)
    table.add_column("Inicio",      min_width=12)
    table.add_column("Fin",         min_width=12)
    table.add_column("Salario",     justify="right", min_width=12)

    for c in activos:
        table.add_row(
            str(c["id_empleado"]),
            c["nombre_empleado"],
            str(c["id_contrato"]),
            c["fecha_inicio"],
            f"[green]{c['fecha_fin']}[/green]",
            f"${c['salario']:,.2f}",
        )

    console.print(table)
    console.print(f"[dim]  {len(activos)} contrato(s) activo(s).[/dim]\n")
    pausa()


def listar_contratos_proximos_a_vencer():
    limpiar()
    console.print(Panel("[bold cyan]Contratos próximos a vencer[/bold cyan]", border_style="cyan"))

    dias = _pedir_int("  Vencen en los próximos N días [dim](Enter = 30)[/dim]")
    if dias is None:
        dias = 30

    proximos = gestor_contratos.listar_contratos_proximos_a_vencer(dias)

    if not proximos:
        console.print(f"\n[yellow]⚠  No hay contratos que venzan en los próximos {dias} días.[/yellow]\n")
        pausa()
        return

    table = Table(box=box.ROUNDED, border_style="cyan", header_style="bold cyan")
    table.add_column("ID Emp.",      justify="center", width=8)
    table.add_column("Nombre",       min_width=20)
    table.add_column("ID Cont.",     justify="center", width=8)
    table.add_column("Vence",        min_width=12)
    table.add_column("Días restantes", justify="center", width=14)

    for c in proximos:
        dias_rest = c["dias_restantes"]
        color = "red" if dias_rest <= 7 else "yellow" if dias_rest <= 15 else "white"
        table.add_row(
            str(c["id_empleado"]),
            c["nombre_empleado"],
            str(c["id_contrato"]),
            c["fecha_fin"],
            f"[{color}]{dias_rest}[/{color}]",
        )

    console.print(table)
    console.print(f"[dim]  {len(proximos)} contrato(s) próximos a vencer en {dias} días.[/dim]\n")
    pausa()


def listar_empleados_sin_contrato():
    limpiar()
    console.print(Panel("[bold cyan]Empleados sin contrato[/bold cyan]", border_style="cyan"))

    sin_contrato = gestor_empleados.obtener_empleados_sin_contrato()

    if not sin_contrato:
        console.print("\n[green]✔  Todos los empleados tienen al menos un contrato.[/green]\n")
        pausa()
        return

    table = Table(box=box.ROUNDED, border_style="cyan", header_style="bold cyan")
    table.add_column("ID",     justify="center", width=6)
    table.add_column("Nombre", min_width=20)
    table.add_column("Cargo",  min_width=18)

    for emp in sin_contrato:
        table.add_row(str(emp["id"]), emp["nombre"], emp["cargo"])

    console.print(table)
    console.print(f"[dim]  {len(sin_contrato)} empleado(s) sin contrato.[/dim]\n")
    pausa()


# ─────────────────────────────────────────────
# Bucle principal
# ─────────────────────────────────────────────

ACCIONES = {
    "1": agregar_empleado,
    "2": actualizar_empleado,
    "3": eliminar_empleado,
    "4": buscar_empleado,
    "5": listar_empleados,
    "6": asociar_contrato,
    "7": actualizar_contrato,
    "8": listar_contratos_vencidos,
    "9": listar_contratos_activos,
    "10": listar_contratos_proximos_a_vencer,
    "11": listar_empleados_sin_contrato,
}


def main():
    while True:
        limpiar()
        mostrar_banner()
        mostrar_menu()

        opcion = Prompt.ask("  Elige una opción", choices=["0","1","2","3","4","5","6","7","8","9","10","11"])

        if opcion == "0":
            limpiar()
            console.print("\n[bold cyan]¡Hasta luego! 👋[/bold cyan]\n")
            sys.exit(0)

        accion = ACCIONES.get(opcion)
        if accion:
            accion()


if __name__ == "__main__":
    main()
