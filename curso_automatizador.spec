# -*- mode: python ; coding: utf-8 -*-
# Genera un único .exe portátil que no necesita instalación.
# Uso: pyinstaller curso_automatizador.spec

a = Analysis(
    ['main.py'],
    pathex=[],
    binaries=[],
    datas=[],
    hiddenimports=[
        # PIL / Pillow
        'PIL._tkinter_finder',
        'PIL.Image',
        'PIL.ImageTk',
        # pyautogui y sus dependencias
        'pyscreeze',
        'mouseinfo',
        'pygetwindow',
        'pyrect',
        'pyperclip',
        # opencv (el hook de PyInstaller ya lo incluye, esto es por si acaso)
        'cv2',
        # nuestros módulos
        'automation',
        'button_finder',
        'config_manager',
        'sequence_io',
    ],
    hookspath=[],
    hooksconfig={},
    runtime_hooks=[],
    excludes=[
        'keyboard',
        'easyocr',
        'torch',
        'torchvision',
        'matplotlib',
        'scipy',
        'pandas',
        'IPython',
        'jupyter',
    ],
    noarchive=False,
)

pyz = PYZ(a.pure, a.zipped_data)

exe = EXE(
    pyz,
    a.scripts,
    a.binaries,
    a.zipfiles,
    a.datas,
    [],
    name='CursoAutomatizador',
    debug=False,
    bootloader_ignore_signals=False,
    strip=False,
    upx=True,
    upx_exclude=['cv2'],        # cv2 se comprime mal con UPX
    runtime_tmpdir=None,
    console=False,              # sin ventana de consola negra al arrancar
    disable_windowed_traceback=False,
    target_arch=None,
    icon=None,
)
