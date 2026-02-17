@echo off
REM ========================================================
REM Script di avvio per il Catalogo Documenti MODERN UI
REM ========================================================

echo.
echo ╔═══════════════════════════════════════════════╗
echo ║    Catalogo Documenti - Modern UI             ║
echo ║    Interfaccia grafica stile Windows          ║
echo ╚═══════════════════════════════════════════════╝
echo.

REM Controlla se Python è installato
python --version >nul 2>&1
if errorlevel 1 (
    echo [ERRORE] Python non trovato!
    echo.
    echo Installa Python da: https://www.python.org/downloads/
    echo Assicurati di selezionare "Add Python to PATH" durante l'installazione.
    echo.
    pause
    exit /b 1
)

REM Avvia il programma MODERN
python catalog_documenti_modern.py

REM Se il programma termina con errore, mostra messaggio
if errorlevel 1 (
    echo.
    echo [ERRORE] Il programma ha riscontrato un problema.
    echo.
    pause
)
