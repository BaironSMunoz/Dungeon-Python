import json
import os

SAVE_FILE = "partida_guardada.json"

def guardar_partida(datos):
    """
    Recibe un diccionario con los datos del jugador y los guarda en un archivo.
    """
    try:
        with open(SAVE_FILE, 'w') as f:
            json.dump(datos, f)
        print("Partida guardada correctamente.")
        return True
    except Exception as e:
        print(f"Error al guardar: {e}")
        return False

def cargar_partida():
    """
    Intenta cargar el archivo. Si existe, retorna los datos.
    Si no, retorna None.
    """
    if not os.path.exists(SAVE_FILE):
        return None
    
    try:
        with open(SAVE_FILE, 'r') as f:
            data = json.load(f)
        print("Partida cargada.")
        return data
    except Exception as e:
        print(f"Error al cargar (Archivo corrupto): {e}")
        return None