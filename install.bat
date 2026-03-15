@echo off
chcp 65001 >nul
setlocal EnableDelayedExpansion

echo ========================================
echo   Curso Automatizador - Instalación
echo ========================================
echo.

REM Buscar Python en el PATH
set "PYTHON_EXE="
python --version >nul 2>&1
if not errorlevel 1 (
    set "PYTHON_EXE=python"
    goto :have_python
)

REM Buscar en rutas habituales (por si está instalado pero no en PATH)
for %%v in (312 311 310 39) do (
    if exist "%LOCALAPPDATA%\Programs\Python\Python%%v\python.exe" (
        set "PYTHON_EXE=%LOCALAPPDATA%\Programs\Python\Python%%v\python.exe"
        set "PATH=%LOCALAPPDATA%\Programs\Python\Python%%v;%LOCALAPPDATA%\Programs\Python\Python%%v\Scripts;%PATH%"
        goto :have_python
    )
)
for %%v in (312 311 310 39) do (
    if exist "%ProgramFiles%\Python%%v\python.exe" (
        set "PYTHON_EXE=%ProgramFiles%\Python%%v\python.exe"
        set "PATH=%ProgramFiles%\Python%%v;%ProgramFiles%\Python%%v\Scripts;%PATH%"
        goto :have_python
    )
)

REM Python no encontrado: instalar con winget
echo Python no detectado. Instalando Python...
echo.
winget install Python.Python.3.12 --accept-package-agreements --accept-source-agreements --silent >nul 2>&1
if not errorlevel 1 (
    echo [OK] Python instalado con winget.
    timeout /t 3 >nul
    set "PATH=%LOCALAPPDATA%\Programs\Python\Python312;%LOCALAPPDATA%\Programs\Python\Python312\Scripts;%PATH%"
    if exist "%LOCALAPPDATA%\Programs\Python\Python312\python.exe" (
        set "PYTHON_EXE=%LOCALAPPDATA%\Programs\Python\Python312\python.exe"
        goto :have_python
    )
)

REM Si winget falló: descargar e instalar Python directamente
echo Instalando Python desde python.org...
set "PY_URL=https://www.python.org/ftp/python/3.12.7/python-3.12.7-amd64.exe"
set "PY_INST=%TEMP%\python_installer.exe"

powershell -NoProfile -ExecutionPolicy Bypass -Command ^
    "try { [Net.ServicePointManager]::SecurityProtocol = [Net.SecurityProtocolType]::Tls12; Invoke-WebRequest -Uri '%PY_URL%' -OutFile '%PY_INST%' -UseBasicParsing } catch { exit 1 }"
if errorlevel 1 (
    echo [ERROR] No se pudo descargar Python.
    echo Prueba instalando Python manualmente: https://www.python.org/downloads/
    pause
    exit /b 1
)

echo Ejecutando instalador de Python (sin ventanas, sin permisos de admin)...
start /wait "" "%PY_INST%" /quiet InstallAllUsers=0 PrependPath=1
del "%PY_INST%" 2>nul

set "PATH=%LOCALAPPDATA%\Programs\Python\Python312;%LOCALAPPDATA%\Programs\Python\Python312\Scripts;%PATH%"
if exist "%LOCALAPPDATA%\Programs\Python\Python312\python.exe" (
    set "PYTHON_EXE=%LOCALAPPDATA%\Programs\Python\Python312\python.exe"
    echo [OK] Python instalado correctamente.
    goto :have_python
)

echo [ERROR] La instalación de Python no se completó correctamente.
pause
exit /b 1

:have_python
echo.
if "!PYTHON_EXE!"=="" set "PYTHON_EXE=python"
echo [OK] Python: !PYTHON_EXE!
"%PYTHON_EXE%" --version
echo.

REM Crear entorno virtual
if not exist "venv" (
    echo Creando entorno virtual...
    "%PYTHON_EXE%" -m venv venv
    if errorlevel 1 (
        echo [ERROR] No se pudo crear el entorno virtual.
        pause
        exit /b 1
    )
    echo [OK] Entorno virtual creado.
) else (
    echo Entorno virtual ya existe.
)
echo.

REM Instalar dependencias
echo Instalando dependencias del proyecto...
call venv\Scripts\activate.bat
pip install --upgrade pip -q
pip install -r requirements.txt

if errorlevel 1 (
    echo [ERROR] Fallo al instalar dependencias.
    pause
    exit /b 1
)

echo.
echo ========================================
echo   Instalación completada correctamente
echo ========================================
echo.
echo Ejecuta: run.bat
echo Generar .exe: build.bat
echo.
pause
