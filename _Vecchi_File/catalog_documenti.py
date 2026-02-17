#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Programma di Catalogazione Documenti
Gestisce documenti con categorie e funzionalità di ricerca
"""

import tkinter as tk
from tkinter import ttk, messagebox, filedialog
import sqlite3
import os
import subprocess
import platform
from datetime import datetime


class CatalogDocumenti:
    def __init__(self, root):
        self.root = root
        self.root.title("Catalogo Documenti")
        self.root.geometry("1000x700")

        # Inizializza database
        self.init_database()

        # Crea interfaccia
        self.create_widgets()

        # Carica dati iniziali
        self.refresh_categories()
        self.refresh_documents()

    def init_database(self):
        """Inizializza il database SQLite"""
        self.conn = sqlite3.connect('catalogo_documenti.db')
        self.cursor = self.conn.cursor()

        # Tabella categorie
        self.cursor.execute('''
            CREATE TABLE IF NOT EXISTS categorie (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                nome TEXT NOT NULL UNIQUE,
                descrizione TEXT,
                data_creazione TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        ''')

        # Tabella documenti
        self.cursor.execute('''
            CREATE TABLE IF NOT EXISTS documenti (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                titolo TEXT NOT NULL,
                descrizione TEXT,
                percorso_file TEXT NOT NULL,
                categoria_id INTEGER,
                data_aggiunta TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (categoria_id) REFERENCES categorie(id)
            )
        ''')

        self.conn.commit()

    def create_widgets(self):
        """Crea l'interfaccia grafica"""
        # Notebook (tabs)
        self.notebook = ttk.Notebook(self.root)
        self.notebook.pack(fill='both', expand=True, padx=10, pady=10)

        # Tab Documenti
        self.tab_documenti = ttk.Frame(self.notebook)
        self.notebook.add(self.tab_documenti, text='Documenti')
        self.create_documents_tab()

        # Tab Categorie
        self.tab_categorie = ttk.Frame(self.notebook)
        self.notebook.add(self.tab_categorie, text='Categorie')
        self.create_categories_tab()

        # Tab Ricerca
        self.tab_ricerca = ttk.Frame(self.notebook)
        self.notebook.add(self.tab_ricerca, text='Ricerca')
        self.create_search_tab()

    def create_documents_tab(self):
        """Crea il tab per gestire i documenti"""
        # Frame superiore per i form
        form_frame = ttk.LabelFrame(self.tab_documenti, text="Aggiungi/Modifica Documento", padding=10)
        form_frame.pack(fill='x', padx=10, pady=10)

        # Titolo
        ttk.Label(form_frame, text="Titolo:").grid(row=0, column=0, sticky='w', pady=5)
        self.doc_titolo = ttk.Entry(form_frame, width=40)
        self.doc_titolo.grid(row=0, column=1, sticky='ew', pady=5, padx=5)

        # Descrizione
        ttk.Label(form_frame, text="Descrizione:").grid(row=1, column=0, sticky='nw', pady=5)
        self.doc_descrizione = tk.Text(form_frame, width=40, height=3)
        self.doc_descrizione.grid(row=1, column=1, sticky='ew', pady=5, padx=5)

        # Percorso file
        ttk.Label(form_frame, text="File:").grid(row=2, column=0, sticky='w', pady=5)
        file_frame = ttk.Frame(form_frame)
        file_frame.grid(row=2, column=1, sticky='ew', pady=5, padx=5)
        self.doc_percorso = ttk.Entry(file_frame)
        self.doc_percorso.pack(side='left', fill='x', expand=True)
        ttk.Button(file_frame, text="Sfoglia...", command=self.browse_file).pack(side='left', padx=(5, 0))

        # Categoria
        ttk.Label(form_frame, text="Categoria:").grid(row=3, column=0, sticky='w', pady=5)
        self.doc_categoria = ttk.Combobox(form_frame, width=37, state='readonly')
        self.doc_categoria.grid(row=3, column=1, sticky='ew', pady=5, padx=5)

        # Bottoni azione
        button_frame = ttk.Frame(form_frame)
        button_frame.grid(row=4, column=0, columnspan=2, pady=10)
        ttk.Button(button_frame, text="Aggiungi Documento", command=self.add_document).pack(side='left', padx=5)
        ttk.Button(button_frame, text="Modifica Selezionato", command=self.update_document).pack(side='left', padx=5)
        ttk.Button(button_frame, text="Elimina Selezionato", command=self.delete_document).pack(side='left', padx=5)
        ttk.Button(button_frame, text="Pulisci Form", command=self.clear_document_form).pack(side='left', padx=5)

        form_frame.columnconfigure(1, weight=1)

        # Frame inferiore per la lista
        list_frame = ttk.LabelFrame(self.tab_documenti, text="Elenco Documenti", padding=10)
        list_frame.pack(fill='both', expand=True, padx=10, pady=10)

        # Treeview per documenti
        columns = ('ID', 'Titolo', 'Descrizione', 'Categoria', 'File', 'Data')
        self.doc_tree = ttk.Treeview(list_frame, columns=columns, show='headings', height=15)

        self.doc_tree.heading('ID', text='ID')
        self.doc_tree.heading('Titolo', text='Titolo')
        self.doc_tree.heading('Descrizione', text='Descrizione')
        self.doc_tree.heading('Categoria', text='Categoria')
        self.doc_tree.heading('File', text='Percorso File')
        self.doc_tree.heading('Data', text='Data Aggiunta')

        self.doc_tree.column('ID', width=50)
        self.doc_tree.column('Titolo', width=150)
        self.doc_tree.column('Descrizione', width=200)
        self.doc_tree.column('Categoria', width=120)
        self.doc_tree.column('File', width=250)
        self.doc_tree.column('Data', width=150)

        # Scrollbar
        scrollbar = ttk.Scrollbar(list_frame, orient='vertical', command=self.doc_tree.yview)
        self.doc_tree.configure(yscrollcommand=scrollbar.set)

        self.doc_tree.pack(side='left', fill='both', expand=True)
        scrollbar.pack(side='right', fill='y')

        # Bind eventi
        self.doc_tree.bind('<Double-Button-1>', self.open_document)
        self.doc_tree.bind('<ButtonRelease-1>', self.on_document_select)

        # Bottone per aprire file
        ttk.Button(self.tab_documenti, text="Apri File Selezionato",
                  command=self.open_document).pack(pady=5)

    def create_categories_tab(self):
        """Crea il tab per gestire le categorie"""
        # Frame superiore per i form
        form_frame = ttk.LabelFrame(self.tab_categorie, text="Aggiungi/Modifica Categoria", padding=10)
        form_frame.pack(fill='x', padx=10, pady=10)

        # Nome categoria
        ttk.Label(form_frame, text="Nome:").grid(row=0, column=0, sticky='w', pady=5)
        self.cat_nome = ttk.Entry(form_frame, width=40)
        self.cat_nome.grid(row=0, column=1, sticky='ew', pady=5, padx=5)

        # Descrizione categoria
        ttk.Label(form_frame, text="Descrizione:").grid(row=1, column=0, sticky='nw', pady=5)
        self.cat_descrizione = tk.Text(form_frame, width=40, height=3)
        self.cat_descrizione.grid(row=1, column=1, sticky='ew', pady=5, padx=5)

        # Bottoni azione
        button_frame = ttk.Frame(form_frame)
        button_frame.grid(row=2, column=0, columnspan=2, pady=10)
        ttk.Button(button_frame, text="Aggiungi Categoria", command=self.add_category).pack(side='left', padx=5)
        ttk.Button(button_frame, text="Modifica Selezionata", command=self.update_category).pack(side='left', padx=5)
        ttk.Button(button_frame, text="Elimina Selezionata", command=self.delete_category).pack(side='left', padx=5)
        ttk.Button(button_frame, text="Pulisci Form", command=self.clear_category_form).pack(side='left', padx=5)

        form_frame.columnconfigure(1, weight=1)

        # Frame inferiore per la lista
        list_frame = ttk.LabelFrame(self.tab_categorie, text="Elenco Categorie", padding=10)
        list_frame.pack(fill='both', expand=True, padx=10, pady=10)

        # Treeview per categorie
        columns = ('ID', 'Nome', 'Descrizione', 'Data')
        self.cat_tree = ttk.Treeview(list_frame, columns=columns, show='headings', height=20)

        self.cat_tree.heading('ID', text='ID')
        self.cat_tree.heading('Nome', text='Nome')
        self.cat_tree.heading('Descrizione', text='Descrizione')
        self.cat_tree.heading('Data', text='Data Creazione')

        self.cat_tree.column('ID', width=50)
        self.cat_tree.column('Nome', width=200)
        self.cat_tree.column('Descrizione', width=400)
        self.cat_tree.column('Data', width=150)

        # Scrollbar
        scrollbar = ttk.Scrollbar(list_frame, orient='vertical', command=self.cat_tree.yview)
        self.cat_tree.configure(yscrollcommand=scrollbar.set)

        self.cat_tree.pack(side='left', fill='both', expand=True)
        scrollbar.pack(side='right', fill='y')

        # Bind evento selezione
        self.cat_tree.bind('<ButtonRelease-1>', self.on_category_select)

    def create_search_tab(self):
        """Crea il tab per la ricerca"""
        # Frame di ricerca
        search_frame = ttk.LabelFrame(self.tab_ricerca, text="Criteri di Ricerca", padding=10)
        search_frame.pack(fill='x', padx=10, pady=10)

        # Ricerca per titolo
        ttk.Label(search_frame, text="Titolo:").grid(row=0, column=0, sticky='w', pady=5)
        self.search_titolo = ttk.Entry(search_frame, width=40)
        self.search_titolo.grid(row=0, column=1, sticky='ew', pady=5, padx=5)

        # Ricerca per descrizione
        ttk.Label(search_frame, text="Descrizione:").grid(row=1, column=0, sticky='w', pady=5)
        self.search_descrizione = ttk.Entry(search_frame, width=40)
        self.search_descrizione.grid(row=1, column=1, sticky='ew', pady=5, padx=5)

        # Ricerca per categoria
        ttk.Label(search_frame, text="Categoria:").grid(row=2, column=0, sticky='w', pady=5)
        self.search_categoria = ttk.Combobox(search_frame, width=37, state='readonly')
        self.search_categoria.grid(row=2, column=1, sticky='ew', pady=5, padx=5)

        # Bottoni ricerca
        button_frame = ttk.Frame(search_frame)
        button_frame.grid(row=3, column=0, columnspan=2, pady=10)
        ttk.Button(button_frame, text="Cerca", command=self.search_documents).pack(side='left', padx=5)
        ttk.Button(button_frame, text="Mostra Tutti", command=self.show_all_documents).pack(side='left', padx=5)
        ttk.Button(button_frame, text="Pulisci", command=self.clear_search).pack(side='left', padx=5)

        search_frame.columnconfigure(1, weight=1)

        # Frame risultati
        results_frame = ttk.LabelFrame(self.tab_ricerca, text="Risultati", padding=10)
        results_frame.pack(fill='both', expand=True, padx=10, pady=10)

        # Treeview per risultati
        columns = ('ID', 'Titolo', 'Descrizione', 'Categoria', 'File', 'Data')
        self.search_tree = ttk.Treeview(results_frame, columns=columns, show='headings', height=20)

        self.search_tree.heading('ID', text='ID')
        self.search_tree.heading('Titolo', text='Titolo')
        self.search_tree.heading('Descrizione', text='Descrizione')
        self.search_tree.heading('Categoria', text='Categoria')
        self.search_tree.heading('File', text='Percorso File')
        self.search_tree.heading('Data', text='Data Aggiunta')

        self.search_tree.column('ID', width=50)
        self.search_tree.column('Titolo', width=150)
        self.search_tree.column('Descrizione', width=200)
        self.search_tree.column('Categoria', width=120)
        self.search_tree.column('File', width=250)
        self.search_tree.column('Data', width=150)

        # Scrollbar
        scrollbar = ttk.Scrollbar(results_frame, orient='vertical', command=self.search_tree.yview)
        self.search_tree.configure(yscrollcommand=scrollbar.set)

        self.search_tree.pack(side='left', fill='both', expand=True)
        scrollbar.pack(side='right', fill='y')

        # Bind evento doppio click
        self.search_tree.bind('<Double-Button-1>', self.open_document_from_search)

        # Bottone per aprire file
        ttk.Button(self.tab_ricerca, text="Apri File Selezionato",
                  command=self.open_document_from_search).pack(pady=5)

    # Funzioni per Categorie

    def add_category(self):
        """Aggiunge una nuova categoria"""
        nome = self.cat_nome.get().strip()
        descrizione = self.cat_descrizione.get("1.0", "end-1c").strip()

        if not nome:
            messagebox.showwarning("Attenzione", "Inserisci il nome della categoria!")
            return

        try:
            self.cursor.execute(
                "INSERT INTO categorie (nome, descrizione) VALUES (?, ?)",
                (nome, descrizione)
            )
            self.conn.commit()
            messagebox.showinfo("Successo", "Categoria aggiunta con successo!")
            self.clear_category_form()
            self.refresh_categories()
        except sqlite3.IntegrityError:
            messagebox.showerror("Errore", "Esiste già una categoria con questo nome!")
        except Exception as e:
            messagebox.showerror("Errore", f"Errore durante l'aggiunta: {str(e)}")

    def update_category(self):
        """Modifica la categoria selezionata"""
        selected = self.cat_tree.selection()
        if not selected:
            messagebox.showwarning("Attenzione", "Seleziona una categoria da modificare!")
            return

        item = self.cat_tree.item(selected[0])
        cat_id = item['values'][0]

        nome = self.cat_nome.get().strip()
        descrizione = self.cat_descrizione.get("1.0", "end-1c").strip()

        if not nome:
            messagebox.showwarning("Attenzione", "Inserisci il nome della categoria!")
            return

        try:
            self.cursor.execute(
                "UPDATE categorie SET nome = ?, descrizione = ? WHERE id = ?",
                (nome, descrizione, cat_id)
            )
            self.conn.commit()
            messagebox.showinfo("Successo", "Categoria modificata con successo!")
            self.clear_category_form()
            self.refresh_categories()
        except sqlite3.IntegrityError:
            messagebox.showerror("Errore", "Esiste già una categoria con questo nome!")
        except Exception as e:
            messagebox.showerror("Errore", f"Errore durante la modifica: {str(e)}")

    def delete_category(self):
        """Elimina la categoria selezionata"""
        selected = self.cat_tree.selection()
        if not selected:
            messagebox.showwarning("Attenzione", "Seleziona una categoria da eliminare!")
            return

        item = self.cat_tree.item(selected[0])
        cat_id = item['values'][0]
        cat_nome = item['values'][1]

        # Verifica se ci sono documenti associati
        self.cursor.execute("SELECT COUNT(*) FROM documenti WHERE categoria_id = ?", (cat_id,))
        count = self.cursor.fetchone()[0]

        if count > 0:
            if not messagebox.askyesno("Conferma",
                f"Ci sono {count} documenti associati a questa categoria.\n"
                "Eliminando la categoria, i documenti non avranno più categoria.\n"
                "Vuoi continuare?"):
                return
        else:
            if not messagebox.askyesno("Conferma",
                f"Sei sicuro di voler eliminare la categoria '{cat_nome}'?"):
                return

        try:
            # Rimuovi associazione dai documenti
            self.cursor.execute("UPDATE documenti SET categoria_id = NULL WHERE categoria_id = ?", (cat_id,))
            # Elimina categoria
            self.cursor.execute("DELETE FROM categorie WHERE id = ?", (cat_id,))
            self.conn.commit()
            messagebox.showinfo("Successo", "Categoria eliminata con successo!")
            self.clear_category_form()
            self.refresh_categories()
        except Exception as e:
            messagebox.showerror("Errore", f"Errore durante l'eliminazione: {str(e)}")

    def on_category_select(self, event):
        """Gestisce la selezione di una categoria"""
        selected = self.cat_tree.selection()
        if selected:
            item = self.cat_tree.item(selected[0])
            values = item['values']

            self.cat_nome.delete(0, 'end')
            self.cat_nome.insert(0, values[1])

            self.cat_descrizione.delete("1.0", "end")
            self.cat_descrizione.insert("1.0", values[2] if values[2] else "")

    def clear_category_form(self):
        """Pulisce il form delle categorie"""
        self.cat_nome.delete(0, 'end')
        self.cat_descrizione.delete("1.0", "end")
        self.cat_tree.selection_remove(self.cat_tree.selection())

    def refresh_categories(self):
        """Aggiorna la lista delle categorie"""
        # Pulisci treeview
        for item in self.cat_tree.get_children():
            self.cat_tree.delete(item)

        # Carica categorie
        self.cursor.execute("SELECT id, nome, descrizione, data_creazione FROM categorie ORDER BY nome")
        categories = self.cursor.fetchall()

        for cat in categories:
            self.cat_tree.insert('', 'end', values=cat)

        # Aggiorna combobox categorie
        cat_names = [''] + [cat[1] for cat in categories]
        self.doc_categoria['values'] = cat_names
        self.search_categoria['values'] = cat_names

    # Funzioni per Documenti

    def browse_file(self):
        """Apre dialog per selezionare file"""
        filename = filedialog.askopenfilename(
            title="Seleziona Documento",
            filetypes=[
                ("Tutti i file", "*.*"),
                ("PDF", "*.pdf"),
                ("Word", "*.doc *.docx"),
                ("Excel", "*.xls *.xlsx"),
                ("Immagini", "*.png *.jpg *.jpeg *.gif"),
                ("Testo", "*.txt")
            ]
        )
        if filename:
            self.doc_percorso.delete(0, 'end')
            self.doc_percorso.insert(0, filename)

    def add_document(self):
        """Aggiunge un nuovo documento"""
        titolo = self.doc_titolo.get().strip()
        descrizione = self.doc_descrizione.get("1.0", "end-1c").strip()
        percorso = self.doc_percorso.get().strip()
        categoria_nome = self.doc_categoria.get()

        if not titolo:
            messagebox.showwarning("Attenzione", "Inserisci il titolo del documento!")
            return

        if not percorso:
            messagebox.showwarning("Attenzione", "Seleziona un file!")
            return

        if not os.path.exists(percorso):
            messagebox.showerror("Errore", "Il file selezionato non esiste!")
            return

        # Ottieni ID categoria
        categoria_id = None
        if categoria_nome:
            self.cursor.execute("SELECT id FROM categorie WHERE nome = ?", (categoria_nome,))
            result = self.cursor.fetchone()
            if result:
                categoria_id = result[0]

        try:
            self.cursor.execute(
                "INSERT INTO documenti (titolo, descrizione, percorso_file, categoria_id) VALUES (?, ?, ?, ?)",
                (titolo, descrizione, percorso, categoria_id)
            )
            self.conn.commit()
            messagebox.showinfo("Successo", "Documento aggiunto con successo!")
            self.clear_document_form()
            self.refresh_documents()
        except Exception as e:
            messagebox.showerror("Errore", f"Errore durante l'aggiunta: {str(e)}")

    def update_document(self):
        """Modifica il documento selezionato"""
        selected = self.doc_tree.selection()
        if not selected:
            messagebox.showwarning("Attenzione", "Seleziona un documento da modificare!")
            return

        item = self.doc_tree.item(selected[0])
        doc_id = item['values'][0]

        titolo = self.doc_titolo.get().strip()
        descrizione = self.doc_descrizione.get("1.0", "end-1c").strip()
        percorso = self.doc_percorso.get().strip()
        categoria_nome = self.doc_categoria.get()

        if not titolo:
            messagebox.showwarning("Attenzione", "Inserisci il titolo del documento!")
            return

        if not percorso:
            messagebox.showwarning("Attenzione", "Seleziona un file!")
            return

        # Ottieni ID categoria
        categoria_id = None
        if categoria_nome:
            self.cursor.execute("SELECT id FROM categorie WHERE nome = ?", (categoria_nome,))
            result = self.cursor.fetchone()
            if result:
                categoria_id = result[0]

        try:
            self.cursor.execute(
                "UPDATE documenti SET titolo = ?, descrizione = ?, percorso_file = ?, categoria_id = ? WHERE id = ?",
                (titolo, descrizione, percorso, categoria_id, doc_id)
            )
            self.conn.commit()
            messagebox.showinfo("Successo", "Documento modificato con successo!")
            self.clear_document_form()
            self.refresh_documents()
        except Exception as e:
            messagebox.showerror("Errore", f"Errore durante la modifica: {str(e)}")

    def delete_document(self):
        """Elimina il documento selezionato"""
        selected = self.doc_tree.selection()
        if not selected:
            messagebox.showwarning("Attenzione", "Seleziona un documento da eliminare!")
            return

        item = self.doc_tree.item(selected[0])
        doc_id = item['values'][0]
        doc_titolo = item['values'][1]

        if not messagebox.askyesno("Conferma",
            f"Sei sicuro di voler eliminare il documento '{doc_titolo}'?\n"
            "Nota: il file non sarà eliminato dal disco."):
            return

        try:
            self.cursor.execute("DELETE FROM documenti WHERE id = ?", (doc_id,))
            self.conn.commit()
            messagebox.showinfo("Successo", "Documento eliminato dal catalogo!")
            self.clear_document_form()
            self.refresh_documents()
        except Exception as e:
            messagebox.showerror("Errore", f"Errore durante l'eliminazione: {str(e)}")

    def on_document_select(self, event):
        """Gestisce la selezione di un documento"""
        selected = self.doc_tree.selection()
        if selected:
            item = self.doc_tree.item(selected[0])
            values = item['values']

            self.doc_titolo.delete(0, 'end')
            self.doc_titolo.insert(0, values[1])

            self.doc_descrizione.delete("1.0", "end")
            self.doc_descrizione.insert("1.0", values[2] if values[2] else "")

            self.doc_percorso.delete(0, 'end')
            self.doc_percorso.insert(0, values[4])

            self.doc_categoria.set(values[3] if values[3] else "")

    def clear_document_form(self):
        """Pulisce il form dei documenti"""
        self.doc_titolo.delete(0, 'end')
        self.doc_descrizione.delete("1.0", "end")
        self.doc_percorso.delete(0, 'end')
        self.doc_categoria.set('')
        self.doc_tree.selection_remove(self.doc_tree.selection())

    def refresh_documents(self):
        """Aggiorna la lista dei documenti"""
        # Pulisci treeview
        for item in self.doc_tree.get_children():
            self.doc_tree.delete(item)

        # Carica documenti
        self.cursor.execute('''
            SELECT d.id, d.titolo, d.descrizione, c.nome, d.percorso_file, d.data_aggiunta
            FROM documenti d
            LEFT JOIN categorie c ON d.categoria_id = c.id
            ORDER BY d.data_aggiunta DESC
        ''')
        documents = self.cursor.fetchall()

        for doc in documents:
            self.doc_tree.insert('', 'end', values=doc)

    def open_document(self, event=None):
        """Apre il file del documento selezionato"""
        selected = self.doc_tree.selection()
        if not selected:
            messagebox.showwarning("Attenzione", "Seleziona un documento da aprire!")
            return

        item = self.doc_tree.item(selected[0])
        percorso = item['values'][4]

        self._open_file(percorso)

    def _open_file(self, percorso):
        """Apre un file con l'applicazione predefinita"""
        if not os.path.exists(percorso):
            messagebox.showerror("Errore", f"File non trovato:\n{percorso}")
            return

        try:
            if platform.system() == 'Windows':
                os.startfile(percorso)
            elif platform.system() == 'Darwin':  # macOS
                subprocess.run(['open', percorso])
            else:  # Linux
                subprocess.run(['xdg-open', percorso])
        except Exception as e:
            messagebox.showerror("Errore", f"Impossibile aprire il file:\n{str(e)}")

    # Funzioni per Ricerca

    def search_documents(self):
        """Cerca documenti in base ai criteri"""
        titolo = self.search_titolo.get().strip()
        descrizione = self.search_descrizione.get().strip()
        categoria_nome = self.search_categoria.get()

        # Costruisci query
        query = '''
            SELECT d.id, d.titolo, d.descrizione, c.nome, d.percorso_file, d.data_aggiunta
            FROM documenti d
            LEFT JOIN categorie c ON d.categoria_id = c.id
            WHERE 1=1
        '''
        params = []

        if titolo:
            query += " AND d.titolo LIKE ?"
            params.append(f"%{titolo}%")

        if descrizione:
            query += " AND d.descrizione LIKE ?"
            params.append(f"%{descrizione}%")

        if categoria_nome:
            query += " AND c.nome = ?"
            params.append(categoria_nome)

        query += " ORDER BY d.data_aggiunta DESC"

        # Pulisci risultati
        for item in self.search_tree.get_children():
            self.search_tree.delete(item)

        # Esegui ricerca
        self.cursor.execute(query, params)
        results = self.cursor.fetchall()

        # Mostra risultati
        for doc in results:
            self.search_tree.insert('', 'end', values=doc)

        messagebox.showinfo("Ricerca", f"Trovati {len(results)} documenti")

    def show_all_documents(self):
        """Mostra tutti i documenti"""
        # Pulisci risultati
        for item in self.search_tree.get_children():
            self.search_tree.delete(item)

        # Carica tutti i documenti
        self.cursor.execute('''
            SELECT d.id, d.titolo, d.descrizione, c.nome, d.percorso_file, d.data_aggiunta
            FROM documenti d
            LEFT JOIN categorie c ON d.categoria_id = c.id
            ORDER BY d.data_aggiunta DESC
        ''')
        documents = self.cursor.fetchall()

        for doc in documents:
            self.search_tree.insert('', 'end', values=doc)

    def clear_search(self):
        """Pulisce i criteri di ricerca"""
        self.search_titolo.delete(0, 'end')
        self.search_descrizione.delete(0, 'end')
        self.search_categoria.set('')

        for item in self.search_tree.get_children():
            self.search_tree.delete(item)

    def open_document_from_search(self, event=None):
        """Apre il file selezionato dai risultati di ricerca"""
        selected = self.search_tree.selection()
        if not selected:
            messagebox.showwarning("Attenzione", "Seleziona un documento da aprire!")
            return

        item = self.search_tree.item(selected[0])
        percorso = item['values'][4]

        self._open_file(percorso)

    def __del__(self):
        """Chiude la connessione al database"""
        if hasattr(self, 'conn'):
            self.conn.close()


def main():
    root = tk.Tk()
    app = CatalogDocumenti(root)
    root.mainloop()


if __name__ == "__main__":
    main()
