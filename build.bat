@echo off
chcp 65001 >nul
setlocal EnableDelayedExpansion

echo ============================================
echo   Curso Automatizador - Generar ejecutable
echo ============================================
echo.

REM Buscar Python
set "PYTHON_EXE=python"
python --version >nul 2>&1
if errorlevel 1 (
    for %%v in (312 311 310 39) do (
        if exist "%LOCALAPPDATA%\Programs\Python\Python%%v\python.exe" (
            set "PYTHON_EXE=%LOCALAPPDATA%\Programs\Python\Python%%v\python.exe"
            set "PATH=%LOCALAPPDATA%\Programs\Python\Python%%v;%LOCALAPPDATA%\Programs\Python\Python%%v\Scripts;%PATH%"
            goto :found_python
        )
    )
    echo [ERROR] Python no encontrado. Ejecuta install.bat primero.
    pause & exit /b 1
)
:found_python

REM Activar entorno virtual
if exist "venv\Scripts\activate.bat" (
    call venv\Scripts\activate.bat
) else (
    echo Entorno virtual no encontrado. Ejecuta install.bat primero.
    pause & exit /b 1
)

REM Limpiar builds anteriores para evitar residuos
echo Limpiando builds anteriores...
if exist "build" rmdir /s /q "build"
if exist "dist"  rmdir /s /q "dist"

echo.
echo Generando ejecutable (puede tardar 1-3 minutos)...
pyinstaller curso_automatizador.spec

echo.
if exist "dist\CursoAutomatizador.exe" (
    for %%F in ("dist\CursoAutomatizador.exe") do set SIZE_KB=%%~zF
    set /a SIZE_MB=!SIZE_KB! / 1048576
    echo ============================================
    echo   LISTO
echo ============================================
    echo.
    echo Ejecutable: dist\CursoAutomatizador.exe
    echo.
    echo Para usarlo desde un pendrive:
    echo   1. Copia dist\CursoAutomatizador.exe al pendrive.
    echo   2. Ejecutalo directamente desde cualquier PC con Windows.
    echo      No requiere instalar Python ni ninguna otra cosa.
    echo   3. La configuracion y las imagenes se guardan junto al .exe.
    echo.
) else (
    echo [ERROR] No se generó el ejecutable.
    echo Revisa los mensajes de error de pyinstaller arriba.
    pause
    exit /b 1
)
pause
