╔═══════════════════════════════════════════════════════════════════════╗
║         CATALOGO DOCUMENTI - VERSIONE MODERN UI                       ║
║              Interfaccia Stile Windows Explorer                       ║
╚═══════════════════════════════════════════════════════════════════════╝

================================================================================
🎨 NOVITÀ DELLA VERSIONE MODERN
================================================================================

✨ INTERFACCIA COMPLETAMENTE RIDISEGNATA
  - Design moderno con colori scuri (tema dark)
  - Layout a 3 pannelli stile Windows Explorer
  - Icone colorate per ogni tipo di file
  - Animazioni e transizioni fluide

📁 PANNELLO LATERALE INTERATTIVO
  - Vista categorie con icone personalizzabili
  - Conteggio documenti per categoria
  - Click sulla cartella per filtrare documenti
  - Pulsante "Tutti i documenti" per rimuovere filtri

🔍 RICERCA VELOCE
  - Barra di ricerca sempre visibile in alto
  - Ricerca in tempo reale mentre digiti
  - Cerca per titolo e descrizione contemporaneamente

📄 PANNELLO DOCUMENTI MIGLIORATO
  - Icone specifiche per tipo file (PDF, Word, Excel, Immagini)
  - Vista lista moderna e ordinata
  - Doppio click per aprire documenti
  - Ordinamento intelligente (preferiti prima)

ℹ️ PANNELLO DETTAGLI
  - Visualizzazione automatica dei dettagli del documento selezionato
  - Pulsanti azione rapida sempre visibili
  - Design pulito e organizzato

📊 BARRA DI STATO
  - Informazioni in tempo reale su database
  - Messaggi di feedback per ogni operazione
  - Statistiche categorie e documenti

================================================================================
🚀 COME USARE LA VERSIONE MODERN
================================================================================

AVVIARE IL PROGRAMMA:
---------------------
Windows:
  → Doppio click su "avvia_catalogo_modern.bat"
  oppure
  → Doppio click su "catalog_documenti_modern.py"

Linux/macOS:
  → Terminale: ./avvia_catalogo_modern.sh
  oppure
  → Terminale: python3 catalog_documenti_modern.py

================================================================================
📖 GUIDA RAPIDA ALL'INTERFACCIA
================================================================================

┌─────────────────────────────────────────────────────────────────────┐
│ 1. BARRA SUPERIORE                                                  │
└─────────────────────────────────────────────────────────────────────┘

🔍 RICERCA VELOCE
  - Digita nella barra di ricerca in alto
  - Premi INVIO o clicca "Cerca"
  - La ricerca cerca sia nel titolo che nella descrizione

┌─────────────────────────────────────────────────────────────────────┐
│ 2. PANNELLO SINISTRO (Categorie)                                   │
└─────────────────────────────────────────────────────────────────────┘

📁 VISUALIZZARE DOCUMENTI PER CATEGORIA
  1. Clicca su una cartella/categoria nel pannello sinistro
  2. I documenti vengono filtrati automaticamente
  3. Il titolo in alto mostra la categoria attiva

🏠 VEDERE TUTTI I DOCUMENTI
  - Clicca su "🏠 Tutti i documenti" in alto nel pannello

➕ GESTIRE CATEGORIE
  - "➕ Nuova Categoria" → Crea una nuova categoria
  - "✏️ Modifica" → Modifica la categoria selezionata
  - "🗑️ Elimina" → Elimina categoria (i documenti NON vengono eliminati)

┌─────────────────────────────────────────────────────────────────────┐
│ 3. PANNELLO CENTRALE (Documenti)                                   │
└─────────────────────────────────────────────────────────────────────┘

📄 VISUALIZZARE DOCUMENTI
  - Lista con icone che identificano il tipo di file
  - Documenti preferiti mostrati con stella ⭐
  - Conteggio documenti visualizzato in alto

📂 APRIRE UN DOCUMENTO
  - Doppio click sul documento
  - Il file si apre con l'applicazione predefinita

🔄 AGGIORNARE LA LISTA
  - Clicca l'icona 🔄 in alto a destra

┌─────────────────────────────────────────────────────────────────────┐
│ 4. PANNELLO DESTRO (Azioni e Dettagli)                             │
└─────────────────────────────────────────────────────────────────────┘

🎯 AZIONI RAPIDE
  ➕ Aggiungi Documento → Apre dialog per nuovo documento
  📄 Apri Documento → Apre il documento selezionato
  ✏️ Modifica → Modifica dettagli documento
  🗑️ Elimina → Rimuove documento dal catalogo

📋 DETTAGLI DOCUMENTO
  Quando selezioni un documento, vedi automaticamente:
  - Nome completo
  - Descrizione
  - Categoria
  - Percorso file
  - Data aggiunta
  - Data ultima modifica

================================================================================
🎨 PERSONALIZZAZIONE E CARATTERISTICHE
================================================================================

ICONE INTELLIGENTI
------------------
Il programma riconosce automaticamente il tipo di file:
  📕 PDF → File .pdf
  📘 Word → File .doc, .docx
  📗 Excel → File .xls, .xlsx
  🖼️ Immagini → File .png, .jpg, .jpeg, .gif, .bmp
  📄 Altri → Tutti gli altri tipi di file
  ⭐ Preferiti → Documenti segnati come preferiti

TEMA COLORI
-----------
  - Tema scuro moderno (meno affaticamento visivo)
  - Blu accento per elementi interattivi
  - Verde per azioni positive (aggiungi, salva)
  - Rosso per azioni distruttive (elimina)
  - Colori contrastati per leggibilità

LAYOUT RESPONSIVO
-----------------
  - Pannelli ridimensionabili
  - Scrollbar automatiche quando necessario
  - Interfaccia ottimizzata per schermi grandi

================================================================================
💡 SUGGERIMENTI E TRUCCHI
================================================================================

⚡ WORKFLOW CONSIGLIATO
  1. Crea prima le categorie per organizzare i documenti
  2. Aggiungi documenti assegnandoli alle categorie
  3. Usa la ricerca per trovare rapidamente documenti
  4. Clicca sulle categorie per navigare velocemente

🎯 ORGANIZZAZIONE EFFICACE
  - Usa nomi di categoria chiari e brevi
  - Aggiungi descrizioni dettagliate ai documenti
  - Includi parole chiave nelle descrizioni per facilitare la ricerca

🔍 RICERCA AVANZATA
  - La ricerca è case-insensitive (maiuscole/minuscole indifferenti)
  - Cerca porzioni di parole (es: "fatt" trova "fattura")
  - Combina ricerca + filtro categoria per risultati precisi

💾 BACKUP
  - Il database è nel file "catalogo_documenti.db"
  - Fai backup periodici copiando questo file
  - Per ripristinare, sostituisci il file .db

================================================================================
🔄 DIFFERENZE TRA VERSIONE CLASSICA E MODERN
================================================================================

VERSIONE CLASSICA (catalog_documenti.py)
  ✓ Interfaccia a tab tradizionale
  ✓ Layout più semplice
  ✓ Tutte le funzioni in un'unica vista
  ✓ Ideale per chi preferisce interfacce tradizionali

VERSIONE MODERN (catalog_documenti_modern.py)
  ✓ Interfaccia stile Windows Explorer
  ✓ Design moderno con tema dark
  ✓ Icone colorate e animazioni
  ✓ Navigazione più intuitiva
  ✓ Ricerca veloce sempre visibile
  ✓ Pannelli dedicati per ogni funzione
  ✓ Ideale per uso quotidiano intensivo

📝 NOTA: Entrambe le versioni usano lo STESSO database!
Puoi usare entrambe le versioni alternandole senza perdere dati.

================================================================================
⚙️ REQUISITI TECNICI
================================================================================

SISTEMA OPERATIVO
  ✓ Windows 7 o superiore
  ✓ macOS 10.12 o superiore
  ✓ Linux (Ubuntu, Fedora, Debian, etc.)

SOFTWARE
  ✓ Python 3.x (incluso in Windows 10+, macOS, Linux)
  ✓ Tkinter (interfaccia grafica)
    - Pre-installato su Windows e macOS
    - Linux: sudo apt-get install python3-tk

HARDWARE
  ✓ Qualsiasi computer moderno
  ✓ Consigliato: schermo ≥ 1366x768 per sfruttare il layout

================================================================================
🐛 RISOLUZIONE PROBLEMI
================================================================================

PROBLEMA: Colori strani o interfaccia non si vede bene
SOLUZIONE: Assicurati di usare Python 3.7 o superiore

PROBLEMA: Icone non visualizzate correttamente
SOLUZIONE: Il font di sistema deve supportare Unicode/Emoji
           Su Windows 10+ funziona automaticamente

PROBLEMA: Il programma è troppo lento
SOLUZIONE: Potrebbe essere dovuto a molti documenti (>10.000)
           In questo caso, usa la ricerca e i filtri per categorie

PROBLEMA: Preferisco la versione classica
SOLUZIONE: Usa "catalog_documenti.py" invece di "_modern.py"
           Condividono lo stesso database!

================================================================================
📞 SUPPORTO
================================================================================

Per domande o problemi, consulta:
  - README.txt (guida versione classica)
  - NOTE_TECNICHE.txt (dettagli tecnici)

Buon lavoro con il tuo Catalogo Documenti Modern! 🎨📁

================================================================================
Versione: 2.0 Modern UI
Data: 2026
================================================================================
