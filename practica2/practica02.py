import json
import os


def _cargar_horarios_desde_json(ruta=None):
    """
    Carga horarios desde un JSON en el mismo directorio que este archivo.
    Formato esperado: { "Nombre": ["HH[:MM]", "HH[:MM]"], ... }
    Devuelve un dict con valores como tuplas de strings.
    """
    if ruta is None:
        base = os.path.dirname(__file__)
        ruta = os.path.join(base, 'horarios.json')
    try:
        with open(ruta, 'r', encoding='utf-8') as f:
            data = json.load(f)
        horarios_dict = {}
        for nombre, par in data.items():
            if isinstance(par, list) and len(par) == 2:
                entrada = str(par[0])
                salida = str(par[1])
                horarios_dict[str(nombre)] = (entrada, salida)
        return horarios_dict
    except FileNotFoundError:
        print('Aviso: No se encontró horarios.json. Usando diccionario vacío.')
        return {}
    except Exception as e:
        print('Error cargando horarios.json:', e)
        return {}


# Carga inicial desde JSON
horarios = _cargar_horarios_desde_json()


def menu():
    """
    Menu principal repetitivo (bucle while) para elegir acciones:
        1) Mostrar registros
        2) Contar entradas
        3) Salir
    """

    while True:
        print("========== MENU ==========")
        print("1) Mostrar registros")
        print("2) Contar entradas")
        print("3) Salir")
        opcion = input("Elige una opcion (1-3): ").strip()

        if opcion == '1':
            mostrar_registros()
        elif opcion == '2':
            contar_entradas()
        elif opcion == '3':
            print("Hasta luego!")
            break
        else:
            print("Opcion invalida. Intenta de nuevo.\n")


def mostrar_registros():
    """
    Muestra los registros de horarios de entrada y salida de los empleados.
    """

    print("\nRegistros de horarios:")
    print("----------------------")
    for indice, (empleado, (entrada, salida)) in enumerate(horarios.items(), start=0):
        entrada_fmt = formatear_hora_display(entrada)
        salida_fmt = formatear_hora_display(salida)
        print(f"{indice}. {empleado}: Entrada a las {entrada_fmt}, Salida a las {salida_fmt}")
    print("----------------------")


def validar_hora(texto_hora):
    """
    Valida una hora en formato 'H'/'HH' o 'H:MM'/'HH:MM'.
    Devuelve el total de minutos desde 00:00 si es valida; en caso contrario, None.
    """
    texto = str(texto_hora).strip()
    if texto.isdigit():
        h = int(texto)
        if 0 <= h <= 23:
            return h * 60
        return None
    if ":" in texto:
        partes = texto.split(":", 1)
        if len(partes) == 2 and partes[0].isdigit() and partes[1].isdigit():
            h = int(partes[0])
            m = int(partes[1])
            if 0 <= h <= 23 and 0 <= m <= 59:
                return h * 60 + m
    return None


def formatear_hora_display(texto_hora):
    """Devuelve 'HH:MM' si la hora es válida; si no, devuelve el texto original."""
    minutos = validar_hora(texto_hora)
    if minutos is None:
        return str(texto_hora)
    h = minutos // 60
    m = minutos % 60
    return f"{h:02d}:{m:02d}"


def contar_entradas():
    """
    Cuenta cuantos empleados han entrado antes o a una hora dada.
    Acepta entrada en formato 'HH' o 'HH:MM'.
    """

    # Punto de apoyo para depuracion con VS Code (activar con env var)
    import os  # import local
    if os.getenv("DEBUG_CONTAR") == "1":
        try:
            import debugpy  # type: ignore # opcional
            debugpy.breakpoint()
        except Exception:
            breakpoint()

    hora_str = input("Introduce una hora ('HH' o 'HH:MM') para contar entradas antes o a esa hora: ").strip()
    minutos_umbral = validar_hora(hora_str)
    if minutos_umbral is None:
        print("Hora no valida. Usa 'HH' (0-23) o 'HH:MM' (00-59).\n")
        return

    contador_total = 0
    contador_exactos = 0
    for entrada, _ in horarios.values():
        minutos_entrada = validar_hora(entrada)
        if minutos_entrada is None:
            # Si hubiera datos corruptos, ignora ese registro.
            continue
        if minutos_entrada <= minutos_umbral:
            contador_total += 1
        if minutos_entrada == minutos_umbral:
            contador_exactos += 1

    umbral_legible = formatear_hora_display(hora_str)
    print(
        f"Empleados antes o a las {umbral_legible}: {contador_total} "
        f"(exactamente a esa hora: {contador_exactos})\n"
    )


# ---------------------------------------------------------------------------

# 4) Punto de entrada

# ---------------------------------------------------------------------------

if __name__ == '__main__':

# Consejo de depuracion: descomenta las dos lineas siguientes para pausar en este punto

# import debugpy

# debugpy.breakpoint()

    menu()

