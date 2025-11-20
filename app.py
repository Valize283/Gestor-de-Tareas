import json
from pathlib import Path

from flask import Flask, render_template, request, redirect, url_for

app = Flask(__name__)

# Archivo donde persistiremos las tareas
DATA_FILE = Path(__file__).with_name("tareas.json")


def cargar_tareas():
    """Lee el archivo JSON y devuelve la lista de tareas almacenadas."""
    if not DATA_FILE.exists():
        return []
    try:
        with DATA_FILE.open("r", encoding="utf-8") as fh:
            data = json.load(fh)
            if isinstance(data, list):
                tareas_validas = []
                for item in data:
                    if not isinstance(item, dict):
                        continue
                    texto = str(item.get("texto", "")).strip()
                    if not texto:
                        continue
                    tareas_validas.append(
                        {
                            "id": int(item.get("id", 0)),
                            "texto": texto,
                            "completada": bool(item.get("completada") or item.get("hecho")),
                        }
                    )
                return tareas_validas
    except json.JSONDecodeError:
        pass
    return []


def guardar_tareas():
    """Guarda el estado actual de las tareas en el archivo JSON."""
    with DATA_FILE.open("w", encoding="utf-8") as fh:
        json.dump(tareas, fh, ensure_ascii=False, indent=2)


def cargar_datos():
    """Inicializa la lista global de tareas y el siguiente ID desde el archivo."""
    global tareas, siguiente_id
    tareas = cargar_tareas()
    siguiente_id = max((t["id"] for t in tareas), default=0) + 1


# Lista global de tareas: cada tarea es un dict {"id": int, "texto": str, "completada": bool}
tareas: list[dict] = []
siguiente_id: int = 1

cargar_datos()


def agregar_tarea(texto: str):
    """Crea una nueva tarea con id incremental y la agrega a la lista global."""
    global siguiente_id
    texto = texto.strip()

    if not texto:
        return None

    nueva_tarea = {
        "id": siguiente_id,
        "texto": texto,
        "completada": False,
    }
    tareas.append(nueva_tarea)
    siguiente_id += 1
    guardar_tareas()
    return nueva_tarea


def completar_tarea(id_tarea: int):
    """Marca como completada la tarea con el id especificado."""
    for tarea in tareas:
        if tarea["id"] == id_tarea:
            tarea["completada"] = True
            guardar_tareas()
            return True
    return False

#ruta principal para mostrar tareas
@app.route('/', methods=['GET'])
def index():
    """Página principal: muestra la lista de tareas y el formulario para añadir nuevas."""
    return render_template('index.html', tareas=tareas)



#LA RUTA PARA AGREGAR UNA TAREA
@app.route('/agregar', methods=['POST'])
def agregar():
    """Procesa el formulario de nueva tarea y redirige a la página principal."""
    texto = request.form.get('texto', '')
    if not agregar_tarea(texto):
        return "No se puede agregar una tarea vacía", 400
    return redirect(url_for('index'))



#LA RUTA PARA MARCAR COMO COMPLETADA UNA TAREA
@app.route('/completar/<int:id_tarea>', methods=['POST'])
def completar(id_tarea):
    """Marca como completada la tarea con el id dado y vuelve a la página principal."""
    completar_tarea(id_tarea)
    return redirect(url_for('index'))


if __name__ == '__main__':
    app.run(debug=True)
