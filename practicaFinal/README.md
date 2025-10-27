# Mini CRM de Eventos

¡Hola! Este proyecto es un mini CRM pensado para personas o equipos que organizan eventos y quieren tener a mano a sus clientes, la agenda y las ventas en un mismo lugar. Todo vive en un único script de Python y funciona desde la terminal sin complicaciones.

## ¿Qué puedes hacer con él?
- Organizar tu base de clientes y consultar su antigüedad.
- Revisar el calendario de eventos y saber cuántos días faltan para cada uno.
- Ver las ventas cruzando clientes y eventos, incluso filtrando por fechas.
- Obtener estadísticas rápidas de ingresos, categorías y precios.
- Exportar un informe resumido listo para compartir o analizar en Excel.

## Antes de empezar
1. Ten a mano Python 3.10 o superior.
2. En la carpeta `data/` hay CSV de ejemplo (`clientes.csv`, `eventos.csv`, `ventas.csv`). Puedes usarlos tal cual o reemplazarlos por tus datos.

## Cómo se usa
1. Abre una terminal en `practicaFinal/`.
2. Si trabajas con entornos virtuales, actívalo ahora.
3. Ejecuta el programa:
   ```bash
   python main.py
   ```
4. Navega por el menú interactivo: elige una opción, sigue las indicaciones y deja que la app haga el resto.

## Archivos que encontrarás
- `main.py`: la lógica completa del CRM (carga de datos, menú, estadísticas...).
- `data/`: repositorio de los CSV y del informe que se genera automáticamente.
- `__pycache__/`: archivos temporales de Python; se pueden borrar sin problema.

## Ideas para seguir mejorando
1. Crear pruebas unitarias que verifiquen la carga de datos y los cálculos clave.
2. Separar la lógica de negocio en módulos más pequeños para facilitar su reutilización (por ejemplo, en una API o una interfaz web).
3. Añadir altas de eventos y ventas desde el propio menú para gestionar todo el ciclo de vida.
