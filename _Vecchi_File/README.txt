╔═══════════════════════════════════════════════════════════════════════╗
║              PROGRAMMA DI CATALOGAZIONE DOCUMENTI                     ║
║                    Guida all'Uso                                      ║
╚═══════════════════════════════════════════════════════════════════════╝

================================================================================
REQUISITI
================================================================================

Il programma richiede Python 3.x (già installato su Windows, macOS e Linux).
Tutte le librerie utilizzate (tkinter, sqlite3) sono incluse in Python.

================================================================================
INSTALLAZIONE
================================================================================

1. Salva il file "catalog_documenti.py" in una cartella a tua scelta
2. Il programma è pronto all'uso!

================================================================================
COME AVVIARE IL PROGRAMMA
================================================================================

WINDOWS:
--------
- Doppio click su "catalog_documenti.py"
  oppure
- Apri il Prompt dei comandi, vai nella cartella e digita:
  python catalog_documenti.py

MACOS/LINUX:
-----------
- Apri il Terminale
- Vai nella cartella del programma: cd /percorso/cartella
- Esegui: python3 catalog_documenti.py

================================================================================
UTILIZZO DEL PROGRAMMA
================================================================================

Il programma è organizzato in 3 TAB (schede):

┌─────────────────────────────────────────────────────────────────────┐
│ 1. TAB DOCUMENTI                                                    │
└─────────────────────────────────────────────────────────────────────┘

Qui puoi gestire i tuoi documenti.

AGGIUNGERE UN DOCUMENTO:
------------------------
1. Inserisci il titolo del documento (obbligatorio)
2. Inserisci una descrizione (opzionale)
3. Clicca "Sfoglia..." per selezionare il file sul tuo computer
4. Seleziona una categoria dal menu a tendina (opzionale)
5. Clicca "Aggiungi Documento"

MODIFICARE UN DOCUMENTO:
-----------------------
1. Clicca sul documento nella lista in basso
2. Modifica i campi desiderati
3. Clicca "Modifica Selezionato"

ELIMINARE UN DOCUMENTO:
----------------------
1. Seleziona il documento dalla lista
2. Clicca "Elimina Selezionato"
3. Conferma l'eliminazione
   ⚠️ Il file originale NON sarà eliminato dal computer,
      viene solo rimosso dal catalogo

APRIRE UN DOCUMENTO:
-------------------
- Doppio click sul documento nella lista
  oppure
- Seleziona il documento e clicca "Apri File Selezionato"
  Il file si aprirà con il programma predefinito del sistema

┌─────────────────────────────────────────────────────────────────────┐
│ 2. TAB CATEGORIE                                                    │
└─────────────────────────────────────────────────────────────────────┘

Qui puoi creare e gestire le categorie per organizzare i documenti.

ESEMPI DI CATEGORIE:
-------------------
- Lavoro
- Personale
- Fatture
- Contratti
- Progetti
- Ricevute
- Documenti Fiscali
- Foto
- Manuali
- ecc.

AGGIUNGERE UNA CATEGORIA:
------------------------
1. Inserisci il nome della categoria (obbligatorio e univoco)
2. Inserisci una descrizione (opzionale)
3. Clicca "Aggiungi Categoria"

MODIFICARE UNA CATEGORIA:
------------------------
1. Clicca sulla categoria nella lista
2. Modifica i campi
3. Clicca "Modifica Selezionata"

ELIMINARE UNA CATEGORIA:
-----------------------
1. Seleziona la categoria
2. Clicca "Elimina Selezionata"
3. Conferma l'eliminazione
   ⚠️ I documenti associati NON saranno eliminati,
      ma rimarranno senza categoria

┌─────────────────────────────────────────────────────────────────────┐
│ 3. TAB RICERCA                                                      │
└─────────────────────────────────────────────────────────────────────┘

Qui puoi cercare velocemente i tuoi documenti.

CERCARE DOCUMENTI:
-----------------
1. Inserisci uno o più criteri di ricerca:
   - Titolo (cerca nel titolo del documento)
   - Descrizione (cerca nella descrizione)
   - Categoria (seleziona una categoria specifica)

2. Clicca "Cerca"

3. I risultati appariranno nella lista in basso

SUGGERIMENTI PER LA RICERCA:
---------------------------
- Puoi combinare più criteri (es: titolo + categoria)
- La ricerca per titolo e descrizione è parziale
  (es: cercando "fatt" troverà "fattura", "fatturazione", ecc.)
- Clicca "Mostra Tutti" per vedere tutti i documenti
- Clicca "Pulisci" per azzerare i criteri di ricerca

APRIRE UN DOCUMENTO DAI RISULTATI:
---------------------------------
- Doppio click sul documento
  oppure
- Seleziona e clicca "Apri File Selezionato"

================================================================================
DATABASE
================================================================================

Il programma crea automaticamente un file chiamato "catalogo_documenti.db"
nella stessa cartella del programma. Questo file contiene tutte le
informazioni sui documenti e le categorie.

⚠️ IMPORTANTE:
- NON eliminare il file .db se vuoi conservare i tuoi dati
- Per fare un backup, copia semplicemente il file .db
- Per ripristinare un backup, sostituisci il file .db con quello salvato

================================================================================
CARATTERISTICHE PRINCIPALI
================================================================================

✓ Interfaccia intuitiva con tab organizzati
✓ Gestione completa di categorie personalizzate
✓ Collegamento ai file senza duplicarli
✓ Ricerca avanzata con filtri multipli
✓ Apertura rapida dei file con doppio click
✓ Database locale (nessuna connessione internet necessaria)
✓ Tutti i tuoi dati rimangono sul tuo computer
✓ Nessun limite al numero di documenti o categorie

================================================================================
RISOLUZIONE PROBLEMI
================================================================================

PROBLEMA: Il programma non si avvia
SOLUZIONE: Verifica di avere Python installato. Apri il terminale e digita:
           python --version  (Windows)
           python3 --version  (Mac/Linux)

PROBLEMA: "File non trovato" quando apro un documento
SOLUZIONE: Il file è stato spostato o eliminato. Modifica il documento
           e seleziona la nuova posizione del file.

PROBLEMA: Non riesco ad aggiungere una categoria
SOLUZIONE: Verifica che il nome non sia già usato. Ogni categoria
           deve avere un nome univoco.

PROBLEMA: Il database non si crea
SOLUZIONE: Verifica di avere i permessi di scrittura nella cartella
           dove si trova il programma.

================================================================================
SUGGERIMENTI D'USO
================================================================================

1. Crea prima le categorie, poi aggiungi i documenti
2. Usa nomi di categorie brevi ma chiari
3. Nelle descrizioni, includi parole chiave per facilitare la ricerca
4. Fai backup periodici del file .db
5. Non spostare i file originali senza aggiornare i percorsi nel catalogo

================================================================================
SUPPORTO
================================================================================

Per domande o segnalazioni, contatta l'amministratore di sistema.

Buon lavoro con il tuo Catalogo Documenti!

================================================================================
