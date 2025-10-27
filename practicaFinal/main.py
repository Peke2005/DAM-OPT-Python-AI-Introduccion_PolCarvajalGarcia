from __future__ import annotations

import csv
from collections import defaultdict
from dataclasses import dataclass
from datetime import date, datetime
from pathlib import Path
from typing import Dict, Iterable, List, Optional, Set, Tuple

DATE_FMT = "%Y-%m-%d"


def parse_iso_date(value: str) -> date:
    """Parse a YYYY-MM-DD string into a date."""
    return datetime.strptime(value, DATE_FMT).date()


@dataclass
class Cliente:
    cliente_id: str
    nombre: str
    email: str
    fecha_alta: date

    def antiguedad_dias(self) -> int:
        return (date.today() - self.fecha_alta).days

    def to_csv_row(self) -> List[str]:
        return [self.cliente_id, self.nombre, self.email, self.fecha_alta.isoformat()]

    def __str__(self) -> str:
        return (
            f"[{self.cliente_id}] {self.nombre} <{self.email}> "
            f"(alta: {self.fecha_alta.isoformat()}, antiguedad: {self.antiguedad_dias()} dias)"
        )


@dataclass
class Evento:
    evento_id: str
    nombre: str
    categoria: str
    fecha_evento: date
    precio: float

    def dias_hasta_evento(self) -> int:
        return (self.fecha_evento - date.today()).days

    def __str__(self) -> str:
        return (
            f"[{self.evento_id}] {self.nombre} ({self.categoria}) el "
            f"{self.fecha_evento.isoformat()} - {self.precio:.2f} EUR"
        )


@dataclass
class Venta:
    venta_id: str
    evento_id: str
    cliente_id: str
    cantidad: int
    fecha_compra: date

    def total(self, eventos_index: Dict[str, Evento]) -> float:
        evento = eventos_index.get(self.evento_id)
        return (evento.precio if evento else 0.0) * self.cantidad

    def __str__(self) -> str:
        return (
            f"[{self.venta_id}] cliente {self.cliente_id} -> evento {self.evento_id} "
            f"x{self.cantidad} el {self.fecha_compra.isoformat()}"
        )


class CRMApp:
    def __init__(self) -> None:
        self.base_dir = Path(__file__).resolve().parent
        self.data_dir = self.base_dir / "data"
        self.clientes: List[Cliente] = []
        self.eventos: List[Evento] = []
        self.ventas: List[Venta] = []
        self.clientes_index: Dict[str, Cliente] = {}
        self.eventos_index: Dict[str, Evento] = {}

    # ---------------------------
    # Carga y persistencia de CSV
    # ---------------------------
    def cargar_datos(self) -> None:
        self.clientes.clear()
        self.eventos.clear()
        self.ventas.clear()
        self.clientes_index.clear()
        self.eventos_index.clear()

        self._cargar_clientes()
        self._cargar_eventos()
        self._cargar_ventas()

        print("Datos cargados correctamente.")
        print(f" - Clientes: {len(self.clientes)}")
        print(f" - Eventos:  {len(self.eventos)}")
        print(f" - Ventas:   {len(self.ventas)}")

    def _cargar_clientes(self) -> None:
        path = self.data_dir / "clientes.csv"
        try:
            with path.open(newline="", encoding="utf-8") as fh:
                reader = csv.DictReader(fh)
                for row in reader:
                    cliente = Cliente(
                        cliente_id=row["cliente_id"],
                        nombre=row["nombre"],
                        email=row["email"],
                        fecha_alta=parse_iso_date(row["fecha_alta"]),
                    )
                    self.clientes.append(cliente)
                    self.clientes_index[cliente.cliente_id] = cliente
        except FileNotFoundError:
            print(f"[Aviso] No se encontro {path}. La tabla de clientes queda vacia.")

    def _cargar_eventos(self) -> None:
        path = self.data_dir / "eventos.csv"
        try:
            with path.open(newline="", encoding="utf-8") as fh:
                reader = csv.DictReader(fh)
                for row in reader:
                    evento = Evento(
                        evento_id=row["evento_id"],
                        nombre=row["nombre"],
                        categoria=row["categoria"],
                        fecha_evento=parse_iso_date(row["fecha_evento"]),
                        precio=float(row["precio"]),
                    )
                    self.eventos.append(evento)
                    self.eventos_index[evento.evento_id] = evento
        except FileNotFoundError:
            print(f"[Aviso] No se encontro {path}. La tabla de eventos queda vacia.")

    def _cargar_ventas(self) -> None:
        path = self.data_dir / "ventas.csv"
        try:
            with path.open(newline="", encoding="utf-8") as fh:
                reader = csv.DictReader(fh)
                for row in reader:
                    venta = Venta(
                        venta_id=row["venta_id"],
                        evento_id=row["evento_id"],
                        cliente_id=row["cliente_id"],
                        cantidad=int(row["cantidad"]),
                        fecha_compra=parse_iso_date(row["fecha_compra"]),
                    )
                    self.ventas.append(venta)
        except FileNotFoundError:
            print(f"[Aviso] No se encontro {path}. La tabla de ventas queda vacia.")

    def _guardar_cliente(self, cliente: Cliente) -> None:
        self.data_dir.mkdir(parents=True, exist_ok=True)
        path = self.data_dir / "clientes.csv"
        file_exists = path.exists()
        write_header = not file_exists or path.stat().st_size == 0
        with path.open("a", newline="", encoding="utf-8") as fh:
            writer = csv.writer(fh)
            if write_header:
                writer.writerow(["cliente_id", "nombre", "email", "fecha_alta"])
            writer.writerow(cliente.to_csv_row())

    # ------------------
    # Funcionalidades UX
    # ------------------
    def listar(self, tabla: str) -> None:
        tabla = tabla.lower()
        if tabla == "clientes":
            if not self.clientes:
                print("No hay clientes cargados.")
                return
            for cliente in self.clientes:
                print(cliente)
        elif tabla == "eventos":
            if not self.eventos:
                print("No hay eventos cargados.")
                return
            for evento in self.eventos:
                print(evento)
        elif tabla == "ventas":
            if not self.ventas:
                print("No hay ventas cargadas.")
                return
            for venta in self.ventas:
                evento = self.eventos_index.get(venta.evento_id)
                cliente = self.clientes_index.get(venta.cliente_id)
                evento_info = evento.nombre if evento else "Evento desconocido"
                cliente_info = cliente.nombre if cliente else "Cliente desconocido"
                total = venta.total(self.eventos_index)
                print(
                    f"[{venta.venta_id}] {cliente_info} compro {venta.cantidad} plaza(s) "
                    f"para {evento_info} el {venta.fecha_compra.isoformat()} - {total:.2f} EUR"
                )
        else:
            print("Tabla no reconocida. Usa: clientes, eventos o ventas.")

    def alta_cliente(self) -> None:
        print("=== Alta de cliente ===")
        nombre = self._pedir_no_vacio("Nombre: ")
        email = self._pedir_email("Email: ")
        fecha = self._pedir_fecha("Fecha de alta (YYYY-MM-DD) [hoy]: ", allow_empty=True) or date.today()

        nuevo_id = self._generar_id(prefix="C", existentes=self.clientes_index.keys())
        cliente = Cliente(nuevo_id, nombre, email, fecha)
        self.clientes.append(cliente)
        self.clientes_index[cliente.cliente_id] = cliente
        self._guardar_cliente(cliente)
        print(f"Cliente {cliente.cliente_id} creado correctamente.")

    def filtrar_ventas_por_rango(self) -> None:
        if not self.ventas:
            print("No hay ventas cargadas. Carga los datos primero.")
            return

        print("=== Filtro de ventas por rango de fechas ===")
        fecha_inicio = self._pedir_fecha("Fecha inicio (YYYY-MM-DD): ")
        fecha_fin = self._pedir_fecha("Fecha fin (YYYY-MM-DD): ")

        while fecha_fin < fecha_inicio:
            print("La fecha fin no puede ser anterior a la fecha inicio. Intentalo de nuevo.")
            fecha_inicio = self._pedir_fecha("Fecha inicio (YYYY-MM-DD): ")
            fecha_fin = self._pedir_fecha("Fecha fin (YYYY-MM-DD): ")

        ventas_filtradas = [
            venta for venta in self.ventas if fecha_inicio <= venta.fecha_compra <= fecha_fin
        ]

        if not ventas_filtradas:
            print("No se encontraron ventas en el rango indicado.")
            return

        for venta in ventas_filtradas:
            evento = self.eventos_index.get(venta.evento_id)
            cliente = self.clientes_index.get(venta.cliente_id)
            total = venta.total(self.eventos_index)
            print(
                f"{venta.fecha_compra.isoformat()} - {venta.venta_id} - "
                f"{cliente.nombre if cliente else venta.cliente_id} -> "
                f"{evento.nombre if evento else venta.evento_id} - {total:.2f} EUR"
            )

    def estadisticas(self) -> None:
        if not self.eventos:
            print("No hay eventos cargados.")
            return

        ingresos_totales = sum(venta.total(self.eventos_index) for venta in self.ventas)

        ingresos_por_evento: Dict[str, float] = defaultdict(float)
        for venta in self.ventas:
            evento = self.eventos_index.get(venta.evento_id)
            if evento:
                ingresos_por_evento[evento.nombre] += venta.total(self.eventos_index)

        categorias: Set[str] = {evento.categoria for evento in self.eventos}

        proximos = [
            evento.dias_hasta_evento() for evento in self.eventos if evento.dias_hasta_evento() >= 0
        ]
        dias_hasta_proximo: Optional[int] = min(proximos) if proximos else None

        precios = [evento.precio for evento in self.eventos]
        precios_resumen: Optional[Tuple[float, float, float]] = None
        if precios:
            minimo = min(precios)
            maximo = max(precios)
            media = sum(precios) / len(precios)
            precios_resumen = (minimo, maximo, media)

        print("=== Estadisticas ===")
        print(f"Ingresos totales: {ingresos_totales:.2f} EUR")
        print("Ingresos por evento:")
        if ingresos_por_evento:
            for nombre_evento, total in ingresos_por_evento.items():
                print(f" - {nombre_evento}: {total:.2f} EUR")
        else:
            print(" - No hay ingresos registrados.")
        print(f"Categorias disponibles: {', '.join(sorted(categorias)) if categorias else 'N/D'}")
        if dias_hasta_proximo is not None:
            print(f"Dias hasta el evento mas proximo: {dias_hasta_proximo}")
        else:
            print("No hay eventos futuros programados.")
        if precios_resumen:
            minimo, maximo, media = precios_resumen
            print(
                "Precios (min, max, media): "
                f"({minimo:.2f} EUR, {maximo:.2f} EUR, {media:.2f} EUR)"
            )
        else:
            print("No hay informacion de precios disponible.")

    def exportar_informe(self) -> None:
        if not self.eventos:
            print("No hay eventos cargados.")
            return

        resumen = defaultdict(lambda: {"nombre": "", "entradas": 0, "ingresos": 0.0})
        for evento in self.eventos:
            resumen[evento.evento_id]["nombre"] = evento.nombre

        for venta in self.ventas:
            evento = self.eventos_index.get(venta.evento_id)
            if not evento:
                continue
            datos_evento = resumen[venta.evento_id]
            datos_evento["entradas"] += venta.cantidad
            datos_evento["ingresos"] += venta.total(self.eventos_index)

        informe_path = self.data_dir / "informe_resumen.csv"
        with informe_path.open("w", newline="", encoding="utf-8") as fh:
            writer = csv.writer(fh)
            writer.writerow(["evento_id", "nombre", "total_entradas", "ingresos"])
            for evento_id, datos in resumen.items():
                writer.writerow(
                    [evento_id, datos["nombre"], datos["entradas"], f"{datos['ingresos']:.2f}"]
                )

        print(f"Informe generado en {informe_path}")

    # -----------------
    # Helpers de inputs
    # -----------------
    def _pedir_no_vacio(self, mensaje: str) -> str:
        while True:
            valor = input(mensaje).strip()
            if valor:
                return valor
            print("Este campo no puede quedar vacio.")

    def _pedir_email(self, mensaje: str) -> str:
        while True:
            email = input(mensaje).strip()
            if self._es_email_valido(email):
                return email
            print("Email no valido. Debe contener '@' y un dominio.")

    def _es_email_valido(self, email: str) -> bool:
        if "@" not in email or email.count("@") != 1:
            return False
        local, dominio = email.split("@")
        return bool(local) and "." in dominio

    def _pedir_fecha(self, mensaje: str, allow_empty: bool = False) -> Optional[date]:
        while True:
            valor = input(mensaje).strip()
            if not valor and allow_empty:
                return None
            try:
                return parse_iso_date(valor)
            except ValueError:
                print("Formato incorrecto. Usa YYYY-MM-DD.")

    def _generar_id(self, prefix: str, existentes: Iterable[str]) -> str:
        numeros = [
            int(codigo.replace(prefix, ""))
            for codigo in existentes
            if codigo.startswith(prefix) and codigo.replace(prefix, "").isdigit()
        ]
        siguiente = max(numeros, default=0) + 1
        return f"{prefix}{siguiente:03d}"

    # ---------------
    # Bucle principal
    # ---------------
    def run(self) -> None:
        opciones = {
            "1": ("Cargar datos desde CSV", self.cargar_datos),
            "2": ("Listar tabla", self._menu_listar),
            "3": ("Alta de cliente", self.alta_cliente),
            "4": ("Filtrar ventas por rango de fechas", self.filtrar_ventas_por_rango),
            "5": ("Estadisticas", self.estadisticas),
            "6": ("Exportar informe", self.exportar_informe),
            "7": ("Salir", None),
        }

        while True:
            print("\n=== Mini CRM de Eventos ===")
            for clave, (descripcion, _) in opciones.items():
                print(f"{clave}. {descripcion}")
            eleccion = input("Selecciona una opcion: ").strip()

            if eleccion == "7":
                print("Hasta pronto.")
                break

            accion = opciones.get(eleccion)
            if not accion:
                print("Opcion no valida.")
                continue

            _, funcion = accion
            if funcion:
                funcion()

    def _menu_listar(self) -> None:
        print("Que tabla deseas listar? (clientes/eventos/ventas)")
        tabla = input("> ").strip()
        self.listar(tabla)


if __name__ == "__main__":
    app = CRMApp()
    app.run()
