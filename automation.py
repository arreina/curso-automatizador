"""
Motor de automatización basado en secuencia de clics.
Ejecuta los pasos en orden y repite hasta que el usuario detenga la app.
Cada paso puede ser:
  - "position": clic en coordenadas fijas.
  - "image":    busca la imagen en pantalla y hace clic donde la encuentre.
"""
import time
import threading

try:
    import pyautogui
    pyautogui.FAILSAFE = True
except ImportError:
    pyautogui = None

from button_finder import find_on_screen


class AutomationEngine:

    def __init__(self, config, on_progress=None, on_complete=None):
        self.config      = config
        self.on_progress = on_progress
        self.on_complete = on_complete
        self._running    = False
        self._thread     = None
        self._iteration  = 0

    def _log(self, msg):
        if self.on_progress:
            self.on_progress(msg)

    def _finish(self):
        self._running = False
        if self.on_complete:
            self.on_complete()

    def _click(self, x, y, label=""):
        try:
            pyautogui.moveTo(x, y, duration=0.2)
            pyautogui.click(x, y)
            self._log(f"    ✔ '{label}' → ({x}, {y})")
            return True
        except Exception as e:
            self._log(f"    ✘ Error en '{label}': {e}")
            return False

    def _wait(self, seconds):
        for _ in range(int(seconds)):
            if not self._running:
                return
            time.sleep(1)
        frac = seconds - int(seconds)
        if frac > 0.01 and self._running:
            time.sleep(frac)

    def _run(self):
        sequence = self.config.get("click_sequence", [])

        if not sequence:
            self._log("La secuencia está vacía. Añade al menos un paso.")
            self._finish()
            return

        self._log(f"Secuencia de {len(sequence)} paso(s). Iniciando...")

        while self._running:
            self._iteration += 1
            self._log(f"\n══ Repetición {self._iteration} ══")

            for idx, step in enumerate(sequence):
                if not self._running:
                    break

                label = step.get("label", f"Paso {idx + 1}")
                wait  = float(step.get("wait", self.config.get("default_wait", 2)))

                self._log(f"  [{idx + 1}/{len(sequence)}] {label}")

                if step["type"] == "position":
                    self._click(step["x"], step["y"], label)

                elif step["type"] == "image":
                    pos = find_on_screen(step.get("image_path", ""))
                    if pos:
                        self._click(pos[0], pos[1], label)
                    else:
                        self._log(f"    ⚠ No se encontró la imagen de '{label}' en pantalla.")

                if wait > 0:
                    self._log(f"    ⏱ Esperando {wait}s...")
                    self._wait(wait)

        self._log("\nAutomatización detenida.")
        self._finish()

    def start(self):
        if self._running:
            return
        if not pyautogui:
            self._log("Error: PyAutoGUI no está disponible.")
            return
        self._running   = True
        self._iteration = 0
        self._thread = threading.Thread(target=self._run, daemon=True)
        self._thread.start()

    def stop(self):
        self._running = False
        if self._thread:
            self._thread.join(timeout=3)
            self._thread = None

    @property
    def is_running(self):
        return self._running
