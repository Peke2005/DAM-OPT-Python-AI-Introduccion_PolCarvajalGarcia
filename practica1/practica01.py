"""
Practica 1
Programa sin funciones, listas ni diccionarios.
Lee N empleados, cuenta cuantas entradas son <= a la hora de referencia
y determina el empleado con la salida mas temprana.
"""

entrada = input("Cuantos empleados vas a introducir? ").strip()
while not entrada.isdigit() or int(entrada) < 0:
    print("Valor invalido. Introduce un entero >= 0.")
    entrada = input("Cuantos empleados vas a introducir? ").strip()

total_empleados = int(entrada)

ref = input("Introduce la hora de referencia (0-23): ").strip()
while not ref.isdigit() or not (0 <= int(ref) <= 23):
    print("Hora invalida. Debe ser un numero entre 0 y 23.")
    ref = input("Introduce la hora de referencia (0-23): ").strip()

hora_referencia = int(ref)

contador_entradas = 0
salida_mas_temprana = None
nombre_salida_mas_temprana = ""

procesados = 0
while procesados < total_empleados:
    print(f"\nEmpleado {procesados + 1} de {total_empleados}")
    nombre = input("Nombre del empleado: ").strip()
    if nombre == "":
        print("Nombre vacio. Repite la iteracion.")
        continue
    entrada_str = input("Hora de entrada (0-23): ").strip()
    salida_str = input("Hora de salida (0-23): ").strip()

    if not entrada_str.isdigit() or not salida_str.isdigit():
        print("Datos invalidos: las horas deben ser numeros enteros entre 0 y 23. Repite la iteracion.")
        continue

    hora_entrada = int(entrada_str)
    hora_salida = int(salida_str)

    if not (0 <= hora_entrada <= 23) or not (0 <= hora_salida <= 23):
        print("Datos invalidos: horas fuera de rango (0-23). Repite la iteracion.")
        continue

    if not (hora_salida > hora_entrada):
        print("Datos invalidos: la hora de salida debe ser mayor que la de entrada. Repite la iteracion.")
        continue

    if hora_entrada <= hora_referencia:
        contador_entradas = contador_entradas + 1

    if salida_mas_temprana is None or hora_salida < salida_mas_temprana:
        salida_mas_temprana = hora_salida
        nombre_salida_mas_temprana = nombre

    procesados = procesados + 1

print("\n========= RESULTADOS =========")
print(f"Empleados con entrada <= {hora_referencia}: {contador_entradas}")
if salida_mas_temprana is not None and nombre_salida_mas_temprana != "":

    print(f"Salida mas temprana: {nombre_salida_mas_temprana} a las {salida_mas_temprana:02d}:00")
else:
    print("No se determino salida mas temprana (sin empleados).")

