"""
Curso Automatizador — Interfaz principal.
Secuencia configurable de clics (posición o imagen) que se repite en bucle.
"""
import os
import tkinter as tk
from tkinter import ttk, messagebox, filedialog

from config_manager import load_config, save_config, get_asset_path, _base_dir
from automation import AutomationEngine
from button_finder import capture_template
from sequence_io import export_sequence, import_sequence

try:
    import winsound
    HAS_WINSOUND = True
except ImportError:
    HAS_WINSOUND = False


# ── Cuenta atrás ─────────────────────────────────────────────────────────────

class CountdownCapture:
    """Ventana flotante con cuenta atrás. Al llegar a 0 llama a on_capture(x, y)."""

    def __init__(self, parent, title, instruction, on_capture, seconds=5):
        self.on_capture = on_capture
        self.countdown  = seconds

        self.win = tk.Toplevel(parent)
        self.win.title(title)
        self.win.attributes("-topmost", True)
        self.win.geometry("340x150")
        self.win.resizable(False, False)

        ttk.Label(self.win, text=instruction, font=("Segoe UI", 10),
                  justify=tk.CENTER, wraplength=310).pack(pady=14)
        self.lbl = ttk.Label(self.win, text=str(seconds), font=("Segoe UI", 30, "bold"))
        self.lbl.pack()
        self.win.after(1000, self._tick)

    def _tick(self):
        self.countdown -= 1
        self.lbl.config(text=str(self.countdown))
        if self.countdown <= 0:
            try:
                import pyautogui
                pos = pyautogui.position()
                mx, my = pos.x, pos.y
            except Exception:
                mx, my = 0, 0
            self.win.destroy()
            self.on_capture(mx, my)
        else:
            self.win.after(1000, self._tick)


# ── Diálogo para editar un paso ──────────────────────────────────────────────

class StepEditDialog:
    """Popup para cambiar el nombre y el tiempo de espera de un paso."""

    def __init__(self, parent, step: dict):
        self.result = None
        win = tk.Toplevel(parent)
        win.title("Editar paso")
        win.attributes("-topmost", True)
        win.geometry("300x160")
        win.resizable(False, False)
        win.grab_set()

        ttk.Label(win, text="Nombre del paso:").pack(padx=16, pady=(14, 2), anchor=tk.W)
        self.entry_label = ttk.Entry(win, width=35)
        self.entry_label.insert(0, step.get("label", ""))
        self.entry_label.pack(padx=16)

        ttk.Label(win, text="Espera tras el clic (segundos):").pack(padx=16, pady=(10, 2), anchor=tk.W)
        self.entry_wait = ttk.Entry(win, width=10)
        self.entry_wait.insert(0, str(step.get("wait", 2)))
        self.entry_wait.pack(padx=16, anchor=tk.W)

        btns = ttk.Frame(win)
        btns.pack(pady=14)
        ttk.Button(btns, text="Guardar",  command=self._save).pack(side=tk.LEFT, padx=6)
        ttk.Button(btns, text="Cancelar", command=win.destroy).pack(side=tk.LEFT)

        self._win = win
        win.wait_window()

    def _save(self):
        try:
            wait = float(self.entry_wait.get())
        except ValueError:
            wait = 2.0
        self.result = {
            "label": self.entry_label.get().strip() or "Paso",
            "wait":  wait,
        }
        self._win.destroy()


# ── Aplicación principal ─────────────────────────────────────────────────────

class MainApp:

    def __init__(self):
        self.root   = tk.Tk()
        self.root.title("Curso Automatizador")
        self.root.minsize(540, 540)
        self.config = load_config()
        self.engine = None
        self._build_ui()

    # ── Construcción de la interfaz ──────────────────────────────────────────

    def _build_ui(self):
        root = self.root
        PAD  = {"padx": 14, "pady": 5}

        ttk.Label(root, text="Curso Automatizador",
                  font=("Segoe UI", 15, "bold")).pack(pady=(14, 8))

        # ── Barra de importar / exportar ──────────────────────────────────────
        iof = ttk.LabelFrame(root, text="Secuencia", padding=8)
        iof.pack(fill=tk.X, **PAD)

        io_row = ttk.Frame(iof)
        io_row.pack(fill=tk.X)
        ttk.Button(io_row, text="⬆ Exportar…", command=self._export).pack(side=tk.LEFT, padx=(0, 6))
        ttk.Button(io_row, text="⬇ Importar…", command=self._import).pack(side=tk.LEFT)
        ttk.Label(io_row, text="El archivo exportado incluye las imágenes y es portátil.",
                  foreground="gray", font=("Segoe UI", 8)).pack(side=tk.LEFT, padx=12)

        # ── Tabla de pasos ────────────────────────────────────────────────────
        sf = ttk.LabelFrame(root, text="Pasos de la secuencia", padding=10)
        sf.pack(fill=tk.BOTH, expand=True, **PAD)

        cols = ("#", "Nombre", "Tipo", "Detalles", "Espera(s)")
        self.tree = ttk.Treeview(sf, columns=cols, show="headings", height=10,
                                  selectmode="browse")
        for col, w, anchor in [
            ("#",        35,  tk.CENTER),
            ("Nombre",   160, tk.W),
            ("Tipo",     80,  tk.CENTER),
            ("Detalles", 160, tk.W),
            ("Espera(s)",65,  tk.CENTER),
        ]:
            self.tree.heading(col, text=col)
            self.tree.column(col, width=w, anchor=anchor)

        self.tree.pack(fill=tk.BOTH, expand=True, side=tk.LEFT)
        sb = ttk.Scrollbar(sf, orient=tk.VERTICAL, command=self.tree.yview)
        sb.pack(side=tk.LEFT, fill=tk.Y)
        self.tree.configure(yscrollcommand=sb.set)
        self.tree.bind("<Double-1>", lambda _: self._edit_step())

        # ── Botones de gestión de pasos ───────────────────────────────────────
        bf = ttk.Frame(root)
        bf.pack(fill=tk.X, padx=14, pady=(0, 4))

        ttk.Button(bf, text="+ Posición", command=self._add_position).pack(side=tk.LEFT, padx=(0, 4))
        ttk.Button(bf, text="+ Imagen",   command=self._add_image).pack(side=tk.LEFT, padx=(0, 4))
        ttk.Separator(bf, orient=tk.VERTICAL).pack(side=tk.LEFT, fill=tk.Y, padx=6)
        ttk.Button(bf, text="Editar",     command=self._edit_step).pack(side=tk.LEFT, padx=(0, 4))
        ttk.Button(bf, text="▲", command=lambda: self._move(-1), width=3).pack(side=tk.LEFT, padx=(0, 2))
        ttk.Button(bf, text="▼", command=lambda: self._move(1),  width=3).pack(side=tk.LEFT, padx=(0, 4))
        ttk.Button(bf, text="✕ Eliminar", command=self._delete_step).pack(side=tk.LEFT)
        ttk.Button(bf, text="Limpiar todo", command=self._clear_all).pack(side=tk.RIGHT)

        # ── Opciones ──────────────────────────────────────────────────────────
        of = ttk.LabelFrame(root, text="Opciones", padding=10)
        of.pack(fill=tk.X, **PAD)

        row_w = ttk.Frame(of)
        row_w.pack(fill=tk.X)
        ttk.Label(row_w, text="Espera por defecto (seg):", width=24).pack(side=tk.LEFT)
        self.spin_wait = ttk.Spinbox(row_w, from_=0, to=300, width=7)
        self.spin_wait.pack(side=tk.LEFT)
        self.spin_wait.delete(0, tk.END)
        self.spin_wait.insert(0, str(self.config.get("default_wait", 2)))
        ttk.Label(row_w, text="  (usada cuando el paso no tiene espera propia)",
                  foreground="gray", font=("Segoe UI", 8)).pack(side=tk.LEFT)

        # ── Log ───────────────────────────────────────────────────────────────
        ttk.Label(root, text="Registro:", font=("Segoe UI", 9, "bold")).pack(anchor=tk.W, padx=14)
        self.log = tk.Text(root, height=6, wrap=tk.WORD, font=("Consolas", 9), state=tk.DISABLED)
        self.log.pack(fill=tk.BOTH, expand=False, padx=14, pady=(0, 4))

        # ── Controles ─────────────────────────────────────────────────────────
        ctrl = ttk.Frame(root)
        ctrl.pack(fill=tk.X, padx=14, pady=(4, 12))
        self.btn_start = ttk.Button(ctrl, text="▶  Iniciar", width=16, command=self._start)
        self.btn_start.pack(side=tk.LEFT, padx=(0, 6))
        self.btn_stop = ttk.Button(ctrl, text="■  Detener", width=14,
                                   command=self._stop, state=tk.DISABLED)
        self.btn_stop.pack(side=tk.LEFT)
        ttk.Label(ctrl, text="Emergencia: ratón a esquina sup. izq.",
                  foreground="gray", font=("Segoe UI", 8)).pack(side=tk.RIGHT)

        self._refresh_tree()

    # ── Exportar / Importar ───────────────────────────────────────────────────

    def _export(self):
        seq = self._sequence()
        if not seq:
            messagebox.showwarning("Sin pasos", "La secuencia está vacía, no hay nada que exportar.")
            return
        path = filedialog.asksaveasfilename(
            title="Exportar secuencia",
            defaultextension=".json",
            filetypes=[("Archivo de secuencia", "*.json"), ("Todos", "*.*")],
            initialfile="secuencia_curso.json",
        )
        if not path:
            return
        try:
            export_sequence(seq, path)
            self._log(f"Secuencia exportada → {path}")
            messagebox.showinfo("Exportado", f"Secuencia guardada en:\n{path}")
        except Exception as e:
            messagebox.showerror("Error al exportar", str(e))

    def _import(self):
        path = filedialog.askopenfilename(
            title="Importar secuencia",
            filetypes=[("Archivo de secuencia", "*.json"), ("Todos", "*.*")],
        )
        if not path:
            return

        # Preguntar si reemplazar o añadir
        if self._sequence():
            choice = messagebox.askyesnocancel(
                "Importar secuencia",
                "Ya hay pasos en la secuencia.\n\n"
                "¿Reemplazar la secuencia actual?\n"
                "(«No» añade los pasos importados al final)"
            )
            if choice is None:        # Cancelar
                return
        else:
            choice = True             # Sin pasos previos → siempre reemplazar

        try:
            imported = import_sequence(path, _base_dir())
        except Exception as e:
            messagebox.showerror("Error al importar", str(e))
            return

        if choice:                    # Reemplazar
            self.config["click_sequence"] = imported
        else:                         # Añadir al final
            self._sequence().extend(imported)

        save_config(self.config)
        self._refresh_tree()
        self._log(f"{len(imported)} paso(s) importado(s) desde {os.path.basename(path)}.")

    # ── Gestión de la secuencia ───────────────────────────────────────────────

    def _sequence(self) -> list:
        return self.config.setdefault("click_sequence", [])

    def _next_label(self) -> str:
        return f"Paso {len(self._sequence()) + 1}"

    def _default_wait(self) -> float:
        try:
            return float(self.spin_wait.get())
        except ValueError:
            return 2.0

    def _add_position(self):
        label = self._next_label()
        wait  = self._default_wait()
        CountdownCapture(
            self.root,
            title="Capturar posición",
            instruction=f"Mueve el ratón al botón «{label}» y espera.",
            on_capture=lambda x, y: self._on_position_captured(x, y, label, wait),
        )

    def _on_position_captured(self, x, y, label, wait):
        self._sequence().append({"type": "position", "label": label, "x": x, "y": y, "wait": wait})
        save_config(self.config)
        self._refresh_tree()
        self._log(f"Añadido «{label}» → ({x}, {y}), espera {wait}s")

    def _add_image(self):
        label = self._next_label()
        wait  = self._default_wait()
        CountdownCapture(
            self.root,
            title="Capturar imagen de botón",
            instruction=f"Pon el ratón ENCIMA del botón «{label}» y espera.\nSe guardará una foto de esa zona.",
            on_capture=lambda x, y: self._on_image_captured(x, y, label, wait),
        )

    def _on_image_captured(self, x, y, label, wait):
        idx      = len(self._sequence())
        filename = f"step_{idx:02d}_template.png"
        path     = get_asset_path(filename)
        capture_template(path, x, y)
        self._sequence().append({"type": "image", "label": label, "image_path": path, "wait": wait})
        save_config(self.config)
        self._refresh_tree()
        self._log(f"Añadido «{label}» → imagen ({filename}), espera {wait}s")

    def _edit_step(self):
        sel = self.tree.selection()
        if not sel:
            return
        idx  = int(self.tree.item(sel[0], "values")[0]) - 1
        step = self._sequence()[idx]
        dlg  = StepEditDialog(self.root, step)
        if dlg.result:
            step.update(dlg.result)
            save_config(self.config)
            self._refresh_tree()
            self._log(f"Paso {idx+1} actualizado: '{step['label']}', espera {step['wait']}s")

    def _delete_step(self):
        sel = self.tree.selection()
        if not sel:
            return
        idx  = int(self.tree.item(sel[0], "values")[0]) - 1
        step = self._sequence().pop(idx)
        if step["type"] == "image":
            path = step.get("image_path", "")
            if path and os.path.exists(path):
                try:
                    os.remove(path)
                except OSError:
                    pass
        save_config(self.config)
        self._refresh_tree()
        self._log(f"Paso '{step['label']}' eliminado.")

    def _move(self, direction: int):
        sel = self.tree.selection()
        if not sel:
            return
        idx = int(self.tree.item(sel[0], "values")[0]) - 1
        seq = self._sequence()
        new = idx + direction
        if 0 <= new < len(seq):
            seq[idx], seq[new] = seq[new], seq[idx]
            save_config(self.config)
            self._refresh_tree()
            item = self.tree.get_children()[new]
            self.tree.selection_set(item)
            self.tree.see(item)

    def _clear_all(self):
        if not messagebox.askyesno("Limpiar secuencia", "¿Eliminar todos los pasos?"):
            return
        for step in self._sequence():
            if step["type"] == "image":
                path = step.get("image_path", "")
                if path and os.path.exists(path):
                    try:
                        os.remove(path)
                    except OSError:
                        pass
        self.config["click_sequence"] = []
        save_config(self.config)
        self._refresh_tree()
        self._log("Secuencia vaciada.")

    def _refresh_tree(self):
        for item in self.tree.get_children():
            self.tree.delete(item)
        for i, step in enumerate(self._sequence()):
            tipo     = "Posición" if step["type"] == "position" else "Imagen"
            detalles = (f"({step['x']}, {step['y']})" if step["type"] == "position"
                        else os.path.basename(step.get("image_path", "—")))
            self.tree.insert("", tk.END, values=(
                i + 1,
                step.get("label", f"Paso {i+1}"),
                tipo,
                detalles,
                step.get("wait", "—"),
            ))

    # ── Log ──────────────────────────────────────────────────────────────────

    def _log(self, msg):
        self.log.config(state=tk.NORMAL)
        self.log.insert(tk.END, msg + "\n")
        self.log.see(tk.END)
        self.log.config(state=tk.DISABLED)

    # ── Control de automatización ─────────────────────────────────────────────

    def _save_global_options(self):
        try:
            self.config["default_wait"] = float(self.spin_wait.get())
        except ValueError:
            self.config["default_wait"] = 2.0
        save_config(self.config)

    def _start(self):
        self._save_global_options()
        if not self._sequence():
            messagebox.showwarning("Sin pasos", "Añade al menos un paso antes de iniciar.")
            return
        self.log.config(state=tk.NORMAL)
        self.log.delete(1.0, tk.END)
        self.log.config(state=tk.DISABLED)
        self.btn_start.config(state=tk.DISABLED)
        self.btn_stop.config(state=tk.NORMAL)
        self.engine = AutomationEngine(
            self.config,
            on_progress=self._log,
            on_complete=self._on_engine_done,
        )
        self.engine.start()

    def _stop(self):
        if self.engine:
            self.engine.stop()

    def _on_engine_done(self):
        self.root.after(0, self._ui_on_done)

    def _ui_on_done(self):
        self.btn_start.config(state=tk.NORMAL)
        self.btn_stop.config(state=tk.DISABLED)
        self._log("✔ Automatización finalizada.")
        if HAS_WINSOUND:
            try:
                winsound.MessageBeep(winsound.MB_ICONEXCLAMATION)
            except Exception:
                pass
        messagebox.showinfo("Finalizado",
                            "La automatización ha terminado.\nRevisa si el curso está completado.")

    # ── Arranque ──────────────────────────────────────────────────────────────

    def run(self):
        self.root.mainloop()
        if self.engine and self.engine.is_running:
            self.engine.stop()


if __name__ == "__main__":
    app = MainApp()
    app.run()
