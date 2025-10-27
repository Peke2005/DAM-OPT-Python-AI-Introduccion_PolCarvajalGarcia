import argparse
import csv
from collections import defaultdict
from dataclasses import dataclass, field
from pathlib import Path
from typing import Dict, Iterable, List, Sequence, Set

# Hay que ejecutarlo para que se creen los ficheros de salida (csv).

def resolver_ruta_csv(ruta: Path) -> Path:
    """Intenta localizar el fichero CSV respetando rutas relativas al script."""
    path = Path(ruta)
    if path.exists():
        return path
    if path.is_absolute():
        return path

    script_dir = Path(__file__).resolve().parent
    candidatos = [
        script_dir / path,
        script_dir.parent / path,
    ]
    for candidato in candidatos:
        if candidato.exists():
            return candidato
    return path


@dataclass
class RegistroHorario:
    empleado: str
    dia: str
    entrada: int
    salida: int

    def duracion(self) -> int:
        """Devuelve la cantidad de horas trabajadas en este registro."""
        return self.salida - self.entrada


@dataclass
class Empleado:
    nombre: str
    registros: List[RegistroHorario] = field(default_factory=list)

    def agregar_registro(self, registro: RegistroHorario) -> None:
        self.registros.append(registro)

    def horas_totales(self) -> int:
        return sum(registro.duracion() for registro in self.registros)

    def dias_trabajados(self) -> int:
        return len({registro.dia for registro in self.registros})

    def fila_csv(self) -> List[object]:
        return [self.nombre, self.dias_trabajados(), self.horas_totales()]


class GestorHorarios:
    def __init__(self, ruta_csv: Path):
        self.ruta_csv = resolver_ruta_csv(Path(ruta_csv))
        self.registros: List[RegistroHorario] = []
        self.empleados: Dict[str, Empleado] = {}

    def leer_registros(self) -> List[RegistroHorario]:
        registros: List[RegistroHorario] = []
        if not self.ruta_csv.exists():
            raise FileNotFoundError(f"No se encontró el archivo {self.ruta_csv}")

        with self.ruta_csv.open(newline="", encoding="utf-8") as fichero:
            lector = csv.reader(fichero, delimiter=";", quotechar='"')
            for fila in lector:
                if not fila or all(not campo.strip() for campo in fila):
                    continue

                if fila[0].strip().lower() == "nombre_empleado":
                    continue

                if len(fila) != 4:
                    print(f"Se ignora una fila con formato inválido: {fila}")
                    continue

                nombre, dia, h_entrada, h_salida = [campo.strip() for campo in fila]
                try:
                    entrada = int(h_entrada)
                    salida = int(h_salida)
                except ValueError:
                    print(f"Se ignora una fila con horas inválidas: {fila}")
                    continue

                if salida < entrada:
                    print(f"Se ignora un registro con salida anterior a la entrada: {fila}")
                    continue

                registro = RegistroHorario(nombre, dia, entrada, salida)
                registros.append(registro)

        self.registros = registros
        return registros

    def agrupar_por_empleado(self) -> Dict[str, Empleado]:
        if not self.registros:
            self.leer_registros()

        empleados: Dict[str, Empleado] = {}
        for registro in self.registros:
            empleados.setdefault(registro.empleado, Empleado(registro.empleado)).agregar_registro(registro)

        self.empleados = empleados
        return empleados

    def escribir_resumen(self, ruta_salida: Path) -> None:
        if not self.empleados:
            self.agrupar_por_empleado()

        filas = [empleado.fila_csv() for empleado in self.empleados.values()]
        escribir_csv(ruta_salida, ["empleado", "dias_trabajados", "horas_totales"], filas)


def construir_empleados_por_dia(registros: Iterable[RegistroHorario]) -> Dict[str, Set[str]]:
    empleados_por_dia: Dict[str, Set[str]] = defaultdict(set)
    for registro in registros:
        empleados_por_dia[registro.dia].add(registro.empleado)
    return dict(empleados_por_dia)


def calcular_horas_totales(registros: Iterable[RegistroHorario]) -> Dict[str, int]:
    horas_totales: Dict[str, int] = defaultdict(int)
    for registro in registros:
        horas_totales[registro.empleado] += registro.duracion()
    return dict(horas_totales)


def calcular_dias_trabajados(registros: Iterable[RegistroHorario]) -> Dict[str, Set[str]]:
    dias_trabajados: Dict[str, Set[str]] = defaultdict(set)
    for registro in registros:
        dias_trabajados[registro.empleado].add(registro.dia)
    return dict(dias_trabajados)


def obtener_madrugadores(
    registros: Iterable[RegistroHorario], hora_referencia: int
) -> Dict[str, int]:
    madrugadores: Dict[str, int] = {}
    for registro in registros:
        if registro.entrada < hora_referencia:
            hora_minima = madrugadores.get(registro.empleado, registro.entrada)
            madrugadores[registro.empleado] = min(hora_minima, registro.entrada)
    return madrugadores


def empleados_interseccion_dias(
    empleados_por_dia: Dict[str, Set[str]], dias: Sequence[str]
) -> Set[str]:
    conjuntos: List[Set[str]] = []
    for dia in dias:
        conjunto = empleados_por_dia.get(dia, set())
        if not conjunto:
            return set()
        conjuntos.append(conjunto)
    return set.intersection(*conjuntos) if conjuntos else set()


def empleados_exclusivos(
    empleados_por_dia: Dict[str, Set[str]], dia_principal: str, dia_exclusion: str
) -> Set[str]:
    return empleados_por_dia.get(dia_principal, set()) - empleados_por_dia.get(dia_exclusion, set())


def empleados_turno_minimo(empleados: Dict[str, Empleado], minimo_horas: int) -> Set[str]:
    return {
        nombre
        for nombre, empleado in empleados.items()
        if empleado.registros and all(registro.duracion() >= minimo_horas for registro in empleado.registros)
    }


def escribir_csv(ruta: Path, cabecera: Sequence[str], filas: Iterable[Sequence[object]]) -> None:
    ruta.parent.mkdir(parents=True, exist_ok=True)
    with ruta.open("w", newline="", encoding="utf-8") as fichero:
        escritor = csv.writer(fichero, delimiter=";", quotechar='"', quoting=csv.QUOTE_MINIMAL)
        escritor.writerow(cabecera)
        for fila in filas:
            escritor.writerow(list(fila))


def imprimir_resumen_sets(empleados_por_dia: Dict[str, Set[str]]) -> None:
    for dia, empleados in sorted(empleados_por_dia.items()):
        print(f"{dia}: {sorted(empleados)}")

    conjuntos = list(empleados_por_dia.values())
    if conjuntos:
        union_total = set.union(*conjuntos)
        interseccion_total = set.intersection(*conjuntos) if len(conjuntos) > 1 else next(iter(conjuntos))
        diferencia_simetrica = set()
        if len(conjuntos) > 1:
            diferencia_simetrica = conjuntos[0].copy()
            for conjunto in conjuntos[1:]:
                diferencia_simetrica = diferencia_simetrica.symmetric_difference(conjunto)
        print(f"Empleados que trabajaron al menos un día: {sorted(union_total)}")
        print(f"Empleados que trabajaron todos los días: {sorted(interseccion_total)}")
        if diferencia_simetrica:
            print(f"Empleados que trabajaron en días distintos sin coincidencia exacta: {sorted(diferencia_simetrica)}")


def generar_resumenes(
    registros: List[RegistroHorario],
    empleados_por_dia: Dict[str, Set[str]],
    empleados: Dict[str, Empleado],
    hora_referencia: int,
) -> None:
    horas_totales = calcular_horas_totales(registros)
    salida_dir = Path(__file__).resolve().parent
    filas_horas = sorted([[empleado, horas] for empleado, horas in horas_totales.items()])
    escribir_csv(salida_dir / "resumen_horarios.csv", ["Empleado", "Horas totales"], filas_horas)

    dias_trabajados = calcular_dias_trabajados(registros)
    filas_semanal = []
    for empleado, dias in dias_trabajados.items():
        filas_semanal.append([empleado, len(dias), horas_totales.get(empleado, 0)])
    filas_semanal.sort()
    escribir_csv(salida_dir / "resumen_semanal.csv", ["empleado", "dias_trabajados", "horas_totales"], filas_semanal)

    madrugadores = obtener_madrugadores(registros, hora_referencia)
    filas_madrugadores = sorted([[empleado, hora] for empleado, hora in madrugadores.items()])
    escribir_csv(salida_dir / "madrugadores.csv", ["empleado", "hora_entrada"], filas_madrugadores)

    lunes_y_viernes = sorted(empleados_interseccion_dias(empleados_por_dia, ["Lunes", "Viernes"]))
    escribir_csv(salida_dir / "en_dos_dias.csv", ["empleado"], [[empleado] for empleado in lunes_y_viernes])
    if lunes_y_viernes:
        print("Empleados que trabajaron lunes y viernes:", lunes_y_viernes)
    else:
        print("No hay empleados que trabajaran lunes y viernes.")

    sabado_sin_domingo = sorted(empleados_exclusivos(empleados_por_dia, "Sabado", "Domingo"))
    if sabado_sin_domingo:
        print("Empleados que trabajaron el sábado pero no el domingo:", sabado_sin_domingo)
    else:
        print("No hay empleados exclusivos del sábado frente al domingo.")

    turnos_largos = {registro.empleado for registro in registros if registro.duracion() >= 8}
    if turnos_largos:
        print("Empleados con turnos de al menos 8 horas en algún día:", sorted(turnos_largos))

    turnos_minimos = empleados_turno_minimo(empleados, 6)
    if turnos_minimos:
        print("Empleados que trabajaron al menos 6 horas en todas sus jornadas:", sorted(turnos_minimos))


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Procesa horarios de empleados utilizando clases, conjuntos y ficheros CSV."
    )
    parser.add_argument(
        "--fichero",
        default="horarios.csv",
        help="Ruta al fichero de horarios de entrada en formato CSV separado por punto y coma.",
    )
    parser.add_argument(
        "--hora-referencia",
        type=int,
        default=8,
        help="Hora de referencia para considerar a un empleado como madrugador (por defecto 8).",
    )
    return parser.parse_args()


def main() -> int:
    args = parse_args()
    gestor = GestorHorarios(Path(args.fichero))

    try:
        registros = gestor.leer_registros()
    except FileNotFoundError as error:
        print(error)
        return 1

    if not registros:
        print("No se han leído registros válidos desde el fichero de entrada.")
        return 0

    empleados_por_dia = construir_empleados_por_dia(registros)
    imprimir_resumen_sets(empleados_por_dia)

    empleados = gestor.agrupar_por_empleado()
    generar_resumenes(registros, empleados_por_dia, empleados, args.hora_referencia)

    salida_dir = Path(__file__).resolve().parent
    gestor.escribir_resumen(salida_dir / "resumen_clases.csv")

    print("Se han generado los ficheros resumen_horarios.csv, resumen_semanal.csv, madrugadores.csv, en_dos_dias.csv y resumen_clases.csv.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
