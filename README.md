# Curso Automatizador

Aplicación portable para automatizar cursos de formación online. Hace clic automáticamente en "Siguiente", reproduce vídeos, etc., hasta completar el curso.

## Requisitos

- Windows
- Ninguna instalación previa (el .exe incluye todo)

## Primera ejecución

1. **Generar el ejecutable** (solo una vez, en un PC con Python instalado):
   - Ejecuta `build.bat`
   - O manualmente: `pip install -r requirements.txt` y luego `pyinstaller curso_automatizador.spec`

2. Copia `dist\CursoAutomatizador.exe` donde quieras (pendrive, carpeta de usuario, etc.).

3. Ejecuta `CursoAutomatizador.exe`. No requiere permisos de administrador.

## Uso

1. Abre el curso en tu navegador e inicia sesión como siempre.
2. Lanza **Curso Automatizador**.
3. **Calibración (primera vez por plataforma)**:
   - Haz clic en "Definir botón Siguiente".
   - Una ventana mostrará una cuenta atrás de 5 segundos. Mueve el ratón sobre el botón "Siguiente" / "Continuar" del curso y espera.
   - Si el curso tiene botón Play para vídeos, repite con "Definir botón Play".
4. **Opciones**:
   - *Espera entre clics*: segundos de pausa entre acciones (3–5 suele ir bien).
   - *¿Hay que hacer clic en Play?*: marca si los vídeos no arrancan solos.
   - *Duración video (seg)*: si los vídeos son siempre similares, pon la duración para que espere antes de pasar al siguiente. 0 = solo avanzar tras cada clic.
5. Haz clic en **"Iniciar automatización"**.
6. Deja la ventana del curso visible (puede estar en segundo plano) y la app irá haciendo clics.
7. Para **detener** en cualquier momento: haz clic en "Detener" en la app.
8. **Emergencia**: mueve el ratón a cualquier esquina de la pantalla para detener PyAutoGUI inmediatamente.

## Configuración guardada

Se crea un archivo `curso_automatizador_config.json` junto al .exe con tus posiciones y opciones. Puedes tener varias copias del .exe (una por plataforma) en carpetas distintas, cada una con su propia configuración.

## Notas

- La app funciona con cualquier plataforma de cursos porque tú defines dónde hacer clic.
- Si cambias de resolución de pantalla o de navegador, puede que tengas que recalibrar.
- Compatible con plataformas propietarias de empresa; no hace falta saber qué LMS usan.
