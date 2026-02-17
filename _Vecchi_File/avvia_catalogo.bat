@echo off
REM ========================================================
REM Script di avvio per il Catalogo Documenti (Windows)
REM ========================================================

echo.
echo ╔═══════════════════════════════════════════════╗
echo ║    Avvio Catalogo Documenti...                ║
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

REM Avvia il programma
python catalog_documenti.py

REM Se il programma termina con errore, mostra messaggio
if errorlevel 1 (
    echo.
    echo [ERRORE] Il programma ha riscontrato un problema.
    echo.
    pause
)
