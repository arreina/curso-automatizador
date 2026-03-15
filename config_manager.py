"""
Gestión de configuración persistente.
El archivo JSON se guarda junto al ejecutable/script.
"""
import json
import os
import sys

CONFIG_FILE = "curso_automatizador_config.json"

DEFAULT_CONFIG = {
    # Tiempo de espera por defecto después de cada clic (seg)
    "default_wait": 2,

    # Secuencia de clics. Cada paso es un dict:
    # {
    #   "label":      str,         nombre del paso
    #   "type":       "position" | "image",
    #   "x":          int,         (solo si type == "position")
    #   "y":          int,         (solo si type == "position")
    #   "image_path": str,         ruta local al PNG (solo si type == "image")
    #   "wait":       float        segundos de espera DESPUÉS de este clic
    # }
    "click_sequence": [],
}


def _base_dir() -> str:
    if getattr(sys, "frozen", False):
        return os.path.dirname(sys.executable)
    return os.path.dirname(os.path.abspath(__file__))


def get_config_path() -> str:
    return os.path.join(_base_dir(), CONFIG_FILE)


def get_asset_path(filename: str) -> str:
    """Ruta absoluta de un asset (imagen de plantilla) junto al exe."""
    return os.path.join(_base_dir(), filename)


def load_config() -> dict:
    cfg = {k: v for k, v in DEFAULT_CONFIG.items()}
    try:
        with open(get_config_path(), "r", encoding="utf-8") as f:
            cfg.update(json.load(f))
    except (FileNotFoundError, json.JSONDecodeError):
        pass
    return cfg


def save_config(config: dict):
    with open(get_config_path(), "w", encoding="utf-8") as f:
        json.dump(config, f, indent=2, ensure_ascii=False)
