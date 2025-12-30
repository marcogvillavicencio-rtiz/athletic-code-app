import json
import os
import datetime

# Nombre del archivo donde vive la base de datos local
ARCHIVO_DB = "user_profile_v1.json"

def cargar_perfil():
    """Carga el perfil del usuario. Retorna None si no existe o está dañado."""
    if not os.path.exists(ARCHIVO_DB):
        return None
    
    try:
        with open(ARCHIVO_DB, "r", encoding="utf-8") as f:
            return json.load(f)
    except (json.JSONDecodeError, IOError):
        # Si el archivo está corrupto, lo ignoramos (o podríamos resetearlo)
        return None

def guardar_perfil(datos):
    """Guarda el perfil de forma segura."""
    # Agregamos metadatos de sistema
    datos["meta"] = {
        "version": "1.0",
        "updated_at": str(datetime.datetime.now())
    }
    
    try:
        with open(ARCHIVO_DB, "w", encoding="utf-8") as f:
            json.dump(datos, f, indent=4, ensure_ascii=False)
        return True
    except Exception as e:
        print(f"Error al guardar: {e}")
        return False

def borrar_perfil():
    """Utilidad para reiniciar la app (útil para pruebas)."""
    if os.path.exists(ARCHIVO_DB):
        os.remove(ARCHIVO_DB)