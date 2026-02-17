#!/bin/bash
# ========================================================
# Script di avvio per Catalogo Documenti MODERN UI
# ========================================================

echo ""
echo "╔═══════════════════════════════════════════════╗"
echo "║    Catalogo Documenti - Modern UI             ║"
echo "║    Interfaccia grafica stile Windows          ║"
echo "╚═══════════════════════════════════════════════╝"
echo ""

# Controlla se Python 3 è installato
if ! command -v python3 &> /dev/null; then
    echo "[ERRORE] Python 3 non trovato!"
    echo ""
    echo "Installa Python 3:"
    echo "  - Ubuntu/Debian: sudo apt-get install python3 python3-tk"
    echo "  - macOS: brew install python3"
    echo "  - Fedora: sudo dnf install python3 python3-tkinter"
    echo ""
    read -p "Premi INVIO per chiudere..."
    exit 1
fi

# Controlla se tkinter è disponibile
python3 -c "import tkinter" 2>/dev/null
if [ $? -ne 0 ]; then
    echo "[ATTENZIONE] La libreria tkinter non è installata!"
    echo ""
    echo "Installa tkinter:"
    echo "  - Ubuntu/Debian: sudo apt-get install python3-tk"
    echo "  - Fedora: sudo dnf install python3-tkinter"
    echo "  - macOS: (già incluso)"
    echo ""
    read -p "Premi INVIO per tentare comunque l'avvio..."
fi

# Avvia il programma MODERN
python3 catalog_documenti_modern.py

# Se il programma termina con errore, mostra messaggio
if [ $? -ne 0 ]; then
    echo ""
    echo "[ERRORE] Il programma ha riscontrato un problema."
    echo ""
    read -p "Premi INVIO per chiudere..."
fi
