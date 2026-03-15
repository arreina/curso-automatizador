"""
Importar y exportar secuencias de clics.
El formato de exportación es un archivo .json que incluye las imágenes
de plantilla codificadas en base64, por lo que es completamente autocontenido
y se puede llevar a otro ordenador sin archivos adicionales.
"""
import base64
import json
import os

EXPORT_VERSION = 1


def export_sequence(sequence: list, dest_path: str):
    """
    Serializa la secuencia a un archivo JSON portátil.
    Los pasos de tipo 'image' incluyen la imagen codificada en base64.
    """
    steps = []
    for step in sequence:
        s = {k: v for k, v in step.items()}          # copia superficial
        if step["type"] == "image":
            path = step.get("image_path", "")
            if path and os.path.exists(path):
                with open(path, "rb") as f:
                    s["image_data"]     = base64.b64encode(f.read()).decode("ascii")
                    s["image_filename"] = os.path.basename(path)
            s.pop("image_path", None)                 # no exportar rutas locales
        steps.append(s)

    payload = {"version": EXPORT_VERSION, "steps": steps}
    with open(dest_path, "w", encoding="utf-8") as f:
        json.dump(payload, f, indent=2, ensure_ascii=False)


def import_sequence(src_path: str, asset_dir: str) -> list:
    """
    Carga una secuencia desde un archivo JSON exportado.
    Las imágenes en base64 se extraen a `asset_dir` y se actualiza image_path.

    Devuelve la lista de pasos o lanza una excepción si el archivo no es válido.
    """
    with open(src_path, "r", encoding="utf-8") as f:
        payload = json.load(f)

    if not isinstance(payload, dict) or "steps" not in payload:
        raise ValueError("El archivo no tiene el formato esperado.")

    steps = []
    for i, step in enumerate(payload["steps"]):
        s = {k: v for k, v in step.items()}

        if step["type"] == "image" and "image_data" in step:
            # Restaurar la imagen desde base64
            filename = step.get("image_filename") or f"imported_step_{i:02d}.png"
            save_path = os.path.join(asset_dir, filename)
            img_bytes = base64.b64decode(step["image_data"])
            with open(save_path, "wb") as f:
                f.write(img_bytes)
            s["image_path"] = save_path
            s.pop("image_data",     None)
            s.pop("image_filename", None)

        steps.append(s)

    return steps
