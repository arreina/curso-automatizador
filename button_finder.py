"""
Búsqueda de botones por imagen (template matching con OpenCV).
No requiere OCR ni conexión a internet.
"""
import os
import pyautogui


def region_tuple(region: dict | None):
    """Convierte {"x1","y1","x2","y2"} al formato (left,top,width,height) de pyautogui."""
    if not region:
        return None
    return (
        region["x1"],
        region["y1"],
        region["x2"] - region["x1"],
        region["y2"] - region["y1"],
    )


def find_on_screen(image_path: str, region: dict | None = None, confidence: float = 0.75):
    """
    Busca `image_path` en pantalla (o dentro de `region`) usando template matching.
    Devuelve (center_x, center_y) o None si no la encuentra.
    Requiere opencv-python para el parámetro confidence.
    """
    if not image_path or not os.path.exists(image_path):
        return None
    try:
        box = pyautogui.locateOnScreen(
            image_path,
            region=region_tuple(region),
            confidence=confidence,
            grayscale=True,
        )
        if box:
            center = pyautogui.center(box)
            return int(center.x), int(center.y)
    except Exception:
        pass
    return None


def capture_template(save_path: str, mouse_x: int, mouse_y: int, size: int = 90):
    """
    Guarda una captura de `size`×`size` px centrada en (mouse_x, mouse_y).
    Úsalo para guardar la imagen de un botón como plantilla.
    """
    half = size // 2
    img = pyautogui.screenshot(region=(mouse_x - half, mouse_y - half, size, size))
    img.save(save_path)
