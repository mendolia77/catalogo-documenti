#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Catalogo Documenti - Versione Modern UI
Interfaccia stile Windows Explorer con design moderno
"""

import tkinter as tk
from tkinter import ttk, messagebox, filedialog
import sqlite3
import os
import subprocess
import shutil
import platform

from datetime import datetime


class ModernCatalog:
    def __init__(self, root):
        self.root = root
        self.root.title("📁 Catalogo Documenti - Modern UI")
        self.root.geometry("1400x800")

        # Colori moderni
        self.colors = {
            'bg_dark': '#1e1e1e',
            'bg_medium': '#2d2d2d',
            'bg_light': '#3c3c3c',
            'fg_text': '#ffffff',
            'accent_blue': '#0078d4',
            'accent_hover': '#106ebe',
            'sidebar_bg': '#252526',
            'success': '#107c10',
            'warning': '#ff8c00',
            'error': '#e81123'
        }

        # Icone Unicode
        self.icons = {
            'folder': '📁',
            'folder_open': '📂',
            'document': '📄',
            'pdf': '📕',
            'word': '📘',
            'excel': '📗',
            'image': '🖼️',
            'file': '📎',
            'search': '🔍',
            'add': '➕',
            'edit': '✏️',
            'delete': '🗑️',
            'refresh': '🔄',
            'home': '🏠',
            'star': '⭐'
        }

        # Variabili
        self.selected_category = None
        self.current_filter = None

        # Inizializza database
        self.init_database()

        # Configura stile
        self.setup_style()

        # Crea interfaccia
        self.create_ui()

        # Carica dati
        self.refresh_categories_panel()
        self.refresh_documents_view()

    def init_database(self):
        """Inizializza il database SQLite"""
        self.conn = sqlite3.connect('catalogo_documenti.db')
        self.cursor = self.conn.cursor()

        self.cursor.execute('''
            CREATE TABLE IF NOT EXISTS categorie (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                nome TEXT NOT NULL UNIQUE,
                descrizione TEXT,
                icona TEXT DEFAULT '📁',
                colore TEXT DEFAULT '#0078d4',
                data_creazione TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        ''')

        # Controllo e migrazione colonne categorie mancanti (per compatibilità con vecchio DB)
        self.cursor.execute("PRAGMA table_info(categorie)")
        columns = [info[1] for info in self.cursor.fetchall()]
        
        if 'icona' not in columns:
            self.cursor.execute("ALTER TABLE categorie ADD COLUMN icona TEXT DEFAULT '📁'")
        if 'colore' not in columns:
            self.cursor.execute("ALTER TABLE categorie ADD COLUMN colore TEXT DEFAULT '#0078d4'")
        if 'path' not in columns:
            self.cursor.execute("ALTER TABLE categorie ADD COLUMN path TEXT")

        self.cursor.execute('''
            CREATE TABLE IF NOT EXISTS documenti (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                titolo TEXT NOT NULL,
                descrizione TEXT,
                percorso_file TEXT NOT NULL,
                categoria_id INTEGER,
                preferito INTEGER DEFAULT 0,
                data_aggiunta TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                data_modifica TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (categoria_id) REFERENCES categorie(id)
            )
        ''')

        # Controllo e migrazione colonne documenti mancanti
        self.cursor.execute("PRAGMA table_info(documenti)")
        doc_columns = [info[1] for info in self.cursor.fetchall()]
        
        if 'preferito' not in doc_columns:
            self.cursor.execute("ALTER TABLE documenti ADD COLUMN preferito INTEGER DEFAULT 0")
        if 'data_modifica' not in doc_columns:
            self.cursor.execute("ALTER TABLE documenti ADD COLUMN data_modifica TIMESTAMP DEFAULT CURRENT_TIMESTAMP")


        self.conn.commit()

    def setup_style(self):
        """Configura lo stile moderno"""
        style = ttk.Style()
        style.theme_use('clam')

        # Configura colori
        self.root.configure(bg=self.colors['bg_dark'])

        # Stile per i frame
        style.configure('Sidebar.TFrame', background=self.colors['sidebar_bg'])
        style.configure('Main.TFrame', background=self.colors['bg_dark'])
        style.configure('Card.TFrame', background=self.colors['bg_medium'],
                       relief='flat', borderwidth=0)

        # Stile per le label
        style.configure('Title.TLabel', background=self.colors['bg_dark'],
                       foreground=self.colors['fg_text'], font=('Segoe UI', 16, 'bold'))
        style.configure('Subtitle.TLabel', background=self.colors['bg_medium'],
                       foreground=self.colors['fg_text'], font=('Segoe UI', 11))
        style.configure('Sidebar.TLabel', background=self.colors['sidebar_bg'],
                       foreground=self.colors['fg_text'], font=('Segoe UI', 10))

        # Stile per i bottoni
        style.configure('Accent.TButton',
                       background=self.colors['accent_blue'],
                       foreground='white',
                       font=('Segoe UI', 10),
                       borderwidth=0,
                       focuscolor='none')

        # Stile per Treeview
        style.configure('Modern.Treeview',
                       background=self.colors['bg_medium'],
                       foreground=self.colors['fg_text'],
                       fieldbackground=self.colors['bg_medium'],
                       borderwidth=0,
                       font=('Segoe UI', 10))
        style.configure('Modern.Treeview.Heading',
                       background=self.colors['bg_light'],
                       foreground=self.colors['fg_text'],
                       font=('Segoe UI', 10, 'bold'),
                       borderwidth=0)
        style.map('Modern.Treeview',
                 background=[('selected', self.colors['accent_blue'])])

    def create_ui(self):
        """Crea l'interfaccia principale stile Explorer"""

        # Container principale
        main_container = tk.Frame(self.root, bg=self.colors['bg_dark'])
        main_container.pack(fill='both', expand=True)

        # BARRA SUPERIORE
        self.create_top_bar(main_container)

        # CONTENUTO PRINCIPALE (diviso in 3 pannelli)
        content_frame = tk.Frame(main_container, bg=self.colors['bg_dark'])
        content_frame.pack(fill='both', expand=True, padx=5, pady=5)

        # PANNELLO SINISTRO - Categorie (stile cartelle)
        self.create_sidebar(content_frame)

        # PANNELLO CENTRALE - Lista documenti
        self.create_documents_panel(content_frame)

        # PANNELLO DESTRO - Dettagli e azioni
        self.create_details_panel(content_frame)

        # BARRA INFERIORE - Status bar
        self.create_status_bar(main_container)

    def create_top_bar(self, parent):
        """Crea la barra superiore con ricerca"""
        top_bar = tk.Frame(parent, bg=self.colors['bg_medium'], height=60)
        top_bar.pack(fill='x', padx=5, pady=(5, 0))
        top_bar.pack_propagate(False)

        # Titolo
        title_frame = tk.Frame(top_bar, bg=self.colors['bg_medium'])
        title_frame.pack(side='left', padx=20, pady=10)

        title = tk.Label(title_frame, text="📁 Catalogo Documenti",
                        bg=self.colors['bg_medium'], fg=self.colors['fg_text'],
                        font=('Segoe UI', 18, 'bold'))
        title.pack()

        # Barra di ricerca
        search_frame = tk.Frame(top_bar, bg=self.colors['bg_medium'])
        search_frame.pack(side='left', fill='x', expand=True, padx=20, pady=10)

        search_icon = tk.Label(search_frame, text=self.icons['search'],
                              bg=self.colors['bg_medium'], fg=self.colors['fg_text'],
                              font=('Segoe UI', 14))
        search_icon.pack(side='left', padx=(0, 5))

        self.search_entry = tk.Entry(search_frame, bg=self.colors['bg_light'],
                                     fg=self.colors['fg_text'], font=('Segoe UI', 11),
                                     relief='flat', insertbackground='white')
        self.search_entry.pack(side='left', fill='x', expand=True, ipady=5)
        self.search_entry.insert(0, "Cerca documenti...")
        self.search_entry.bind('<FocusIn>', self.on_search_focus_in)
        self.search_entry.bind('<FocusOut>', self.on_search_focus_out)
        self.search_entry.bind('<Return>', lambda e: self.quick_search())

        search_btn = tk.Button(search_frame, text="Cerca", bg=self.colors['accent_blue'],
                              fg='white', font=('Segoe UI', 10, 'bold'),
                              relief='flat', cursor='hand2', command=self.quick_search)
        search_btn.pack(side='left', padx=(10, 0), ipadx=15, ipady=5)

    def create_sidebar(self, parent):
        """Crea il pannello laterale con le categorie (stile cartelle)"""
        sidebar = tk.Frame(parent, bg=self.colors['sidebar_bg'], width=250)
        sidebar.pack(side='left', fill='y', padx=(0, 5))
        sidebar.pack_propagate(False)

        # Header sidebar
        header = tk.Frame(sidebar, bg=self.colors['sidebar_bg'])
        header.pack(fill='x', padx=10, pady=10)

        tk.Label(header, text="CARTELLE", bg=self.colors['sidebar_bg'],
                fg=self.colors['fg_text'], font=('Segoe UI', 11, 'bold')).pack(side='left', anchor='w')

        # Tasto rapido +
        tk.Button(header, text=self.icons['add'], bg=self.colors['sidebar_bg'], fg=self.colors['fg_text'],
                  font=('Segoe UI', 12), relief='flat', bd=0, cursor='hand2',
                  command=self.add_category_dialog).pack(side='right')

        # Bottone "Tutti i documenti"
        all_docs_btn = tk.Frame(sidebar, bg=self.colors['sidebar_bg'], cursor='hand2')
        all_docs_btn.pack(fill='x', padx=5, pady=5)
        all_docs_btn.bind('<Button-1>', lambda e: self.show_all_documents())

        icon_label = tk.Label(all_docs_btn, text=self.icons['home'],
                             bg=self.colors['sidebar_bg'], fg=self.colors['fg_text'],
                             font=('Segoe UI', 14))
        icon_label.pack(side='left', padx=(10, 5))
        icon_label.bind('<Button-1>', lambda e: self.show_all_documents())

        text_label = tk.Label(all_docs_btn, text="Tutti i documenti",
                             bg=self.colors['sidebar_bg'], fg=self.colors['fg_text'],
                             font=('Segoe UI', 10))
        text_label.pack(side='left')
        text_label.bind('<Button-1>', lambda e: self.show_all_documents())

        # Separatore
        tk.Frame(sidebar, bg=self.colors['bg_light'], height=1).pack(fill='x', pady=10)

        # Container per le categorie (scrollabile)
        canvas = tk.Canvas(sidebar, bg=self.colors['sidebar_bg'],
                          highlightthickness=0, bd=0)
        scrollbar = ttk.Scrollbar(sidebar, orient="vertical", command=canvas.yview)
        self.categories_frame = tk.Frame(canvas, bg=self.colors['sidebar_bg'])

        self.categories_frame.bind(
            "<Configure>",
            lambda e: canvas.configure(scrollregion=canvas.bbox("all"))
        )

        canvas.create_window((0, 0), window=self.categories_frame, anchor="nw")
        canvas.configure(yscrollcommand=scrollbar.set)

        canvas.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")

        # Bottoni azioni categorie
        actions_frame = tk.Frame(sidebar, bg=self.colors['sidebar_bg'])
        actions_frame.pack(fill='x', side='bottom', padx=10, pady=10)

        add_cat_btn = tk.Button(actions_frame, text=f"{self.icons['add']} Nuova Cartella",
                                bg=self.colors['accent_blue'], fg='white',
                                font=('Segoe UI', 9, 'bold'), relief='flat',
                                cursor='hand2', command=self.add_category_dialog)
        add_cat_btn.pack(fill='x', pady=2)

        edit_cat_btn = tk.Button(actions_frame, text=f"{self.icons['edit']} Modifica",
                                bg=self.colors['bg_light'], fg='white',
                                font=('Segoe UI', 9), relief='flat',
                                cursor='hand2', command=self.edit_category_dialog)
        edit_cat_btn.pack(fill='x', pady=2)

        del_cat_btn = tk.Button(actions_frame, text=f"{self.icons['delete']} Elimina",
                               bg=self.colors['error'], fg='white',
                               font=('Segoe UI', 9), relief='flat',
                               cursor='hand2', command=self.delete_category)
        del_cat_btn.pack(fill='x', pady=2)

    def create_documents_panel(self, parent):
        """Crea il pannello centrale con i documenti"""
        center_panel = tk.Frame(parent, bg=self.colors['bg_dark'])
        center_panel.pack(side='left', fill='both', expand=True, padx=5)

        # Header
        header = tk.Frame(center_panel, bg=self.colors['bg_medium'], height=45)
        header.pack(fill='x', pady=(0, 5))
        header.pack_propagate(False)

        self.docs_title = tk.Label(header, text="📄 Tutti i Documenti",
                                   bg=self.colors['bg_medium'], fg=self.colors['fg_text'],
                                   font=('Segoe UI', 13, 'bold'))
        self.docs_title.pack(side='left', padx=15, pady=10)

        self.docs_count = tk.Label(header, text="0 documenti",
                                   bg=self.colors['bg_medium'], fg='#888888',
                                   font=('Segoe UI', 9))
        self.docs_count.pack(side='left', pady=10)

        # Bottone refresh
        refresh_btn = tk.Button(header, text=self.icons['refresh'],
                               bg=self.colors['bg_medium'], fg=self.colors['fg_text'],
                               font=('Segoe UI', 12), relief='flat', bd=0,
                               cursor='hand2', command=self.refresh_documents_view)
        refresh_btn.pack(side='right', padx=10)

        # Treeview documenti
        tree_frame = tk.Frame(center_panel, bg=self.colors['bg_dark'])
        tree_frame.pack(fill='both', expand=True)

        columns = ('icon', 'titolo', 'descrizione', 'categoria', 'data')
        self.docs_tree = ttk.Treeview(tree_frame, columns=columns,
                                      show='tree headings', style='Modern.Treeview',
                                      selectmode='browse')

        self.docs_tree.heading('#0', text='', anchor='w')
        self.docs_tree.heading('icon', text='', anchor='w')
        self.docs_tree.heading('titolo', text='Nome Documento', anchor='w')
        self.docs_tree.heading('descrizione', text='Descrizione', anchor='w')
        self.docs_tree.heading('categoria', text='Cartella', anchor='w')
        self.docs_tree.heading('data', text='Data Aggiunta', anchor='w')

        self.docs_tree.column('#0', width=0, stretch=False)
        self.docs_tree.column('icon', width=50, stretch=False)
        self.docs_tree.column('titolo', width=250)
        self.docs_tree.column('descrizione', width=300)
        self.docs_tree.column('categoria', width=150)
        self.docs_tree.column('data', width=150)

        # Scrollbar
        scrollbar = ttk.Scrollbar(tree_frame, orient='vertical',
                                 command=self.docs_tree.yview)
        self.docs_tree.configure(yscrollcommand=scrollbar.set)

        self.docs_tree.pack(side='left', fill='both', expand=True)
        scrollbar.pack(side='right', fill='y')

        # Eventi
        self.docs_tree.bind('<Double-Button-1>', lambda e: self.open_selected_document())
        self.docs_tree.bind('<ButtonRelease-1>', lambda e: self.on_document_select())
        self.docs_tree.bind('<Button-3>', self.show_context_menu)  # Right click menu

    def show_context_menu(self, event):
        """Mostra menu contestuale su click destro"""
        item = self.docs_tree.identify_row(event.y)
        if item:
            self.docs_tree.selection_set(item)
            self.on_document_select()
            
            menu = tk.Menu(self.root, tearoff=0, bg=self.colors['bg_light'], fg=self.colors['bg_dark'])
            menu.add_command(label="Apri", command=self.open_selected_document)
            menu.add_command(label="Apri percorso file", command=self.open_file_location)
            menu.add_separator()
            menu.add_command(label="Modifica", command=self.edit_document_dialog)
            menu.add_command(label="Elimina", command=self.delete_document)
            
            menu.post(event.x_root, event.y_root)

    def open_file_location(self):
        """Apre la cartella contenente il file selezionato"""
        selected = self.docs_tree.selection()
        if not selected:
            return

        item = self.docs_tree.item(selected[0])
        doc_id = item['tags'][0]

        self.cursor.execute("SELECT percorso_file FROM documenti WHERE id = ?", (doc_id,))
        result = self.cursor.fetchone()
        
        if result and result[0]:
            file_path = os.path.abspath(result[0])
            if os.path.exists(file_path):
                if platform.system() == 'Windows':
                    subprocess.Popen(f'explorer /select,"{file_path}"')
                elif platform.system() == 'Darwin':
                    subprocess.run(['open', '-R', file_path])
                else:
                    subprocess.run(['xdg-open', os.path.dirname(file_path)])
            else:
                messagebox.showerror("Errore", "Il file non esiste più nel percorso specificato.")

    def create_details_panel(self, parent):
        """Crea il pannello destro con dettagli e azioni"""
        details_panel = tk.Frame(parent, bg=self.colors['bg_medium'], width=300)
        details_panel.pack(side='right', fill='y', padx=(5, 0))
        details_panel.pack_propagate(False)

        # Header
        header = tk.Frame(details_panel, bg=self.colors['bg_medium'])
        header.pack(fill='x', padx=15, pady=15)

        tk.Label(header, text="AZIONI RAPIDE", bg=self.colors['bg_medium'],
                fg=self.colors['fg_text'], font=('Segoe UI', 11, 'bold')).pack(anchor='w')

        # Bottoni azione
        actions_container = tk.Frame(details_panel, bg=self.colors['bg_medium'])
        actions_container.pack(fill='x', padx=15, pady=10)

        # Nuova Cartella
        new_folder_btn = tk.Button(actions_container,
                           text=f"{self.icons['folder']} Nuova Cartella",
                           bg=self.colors['accent_blue'], fg='white',
                           font=('Segoe UI', 10, 'bold'), relief='flat',
                           cursor='hand2', command=self.add_category_dialog)
        new_folder_btn.pack(fill='x', pady=5, ipady=10)

        # Aggiungi documento
        add_btn = tk.Button(actions_container,
                           text=f"{self.icons['add']} Aggiungi Documento",
                           bg=self.colors['success'], fg='white',
                           font=('Segoe UI', 10, 'bold'), relief='flat',
                           cursor='hand2', command=self.add_document_dialog)
        add_btn.pack(fill='x', pady=5, ipady=10)

        # Apri documento
        open_btn = tk.Button(actions_container,
                            text=f"{self.icons['document']} Apri Documento",
                            bg=self.colors['accent_blue'], fg='white',
                            font=('Segoe UI', 10, 'bold'), relief='flat',
                            cursor='hand2', command=self.open_selected_document)
        open_btn.pack(fill='x', pady=5, ipady=10)

        # Modifica
        edit_btn = tk.Button(actions_container,
                            text=f"{self.icons['edit']} Modifica",
                            bg=self.colors['bg_light'], fg='white',
                            font=('Segoe UI', 10), relief='flat',
                            cursor='hand2', command=self.edit_document_dialog)
        edit_btn.pack(fill='x', pady=5, ipady=8)

        # Elimina
        delete_btn = tk.Button(actions_container,
                              text=f"{self.icons['delete']} Elimina",
                              bg=self.colors['error'], fg='white',
                              font=('Segoe UI', 10), relief='flat',
                              cursor='hand2', command=self.delete_document)
        delete_btn.pack(fill='x', pady=5, ipady=8)

        # Separatore
        tk.Frame(details_panel, bg=self.colors['bg_light'], height=1).pack(fill='x', pady=20)

        # Dettagli documento selezionato
        details_header = tk.Frame(details_panel, bg=self.colors['bg_medium'])
        details_header.pack(fill='x', padx=15, pady=(10, 5))

        tk.Label(details_header, text="DETTAGLI", bg=self.colors['bg_medium'],
                fg=self.colors['fg_text'], font=('Segoe UI', 11, 'bold')).pack(anchor='w')

        # Container per i dettagli
        self.details_container = tk.Frame(details_panel, bg=self.colors['bg_medium'])
        self.details_container.pack(fill='both', expand=True, padx=15, pady=10)

        self.details_text = tk.Text(self.details_container, bg=self.colors['bg_light'],
                                    fg=self.colors['fg_text'], font=('Segoe UI', 9),
                                    relief='flat', wrap='word', state='disabled')
        self.details_text.pack(fill='both', expand=True)

    def create_status_bar(self, parent):
        """Crea la barra di stato"""
        status_bar = tk.Frame(parent, bg=self.colors['bg_light'], height=30)
        status_bar.pack(fill='x', side='bottom', padx=5, pady=5)
        status_bar.pack_propagate(False)

        self.status_label = tk.Label(status_bar, text="Pronto",
                                     bg=self.colors['bg_light'], fg=self.colors['fg_text'],
                                     font=('Segoe UI', 9))
        self.status_label.pack(side='left', padx=10)

        # Info database
        self.db_info_label = tk.Label(status_bar, text="",
                                      bg=self.colors['bg_light'], fg='#888888',
                                      font=('Segoe UI', 8))
        self.db_info_label.pack(side='right', padx=10)

        self.update_status()

    # Funzioni per eventi UI

    def on_search_focus_in(self, event):
        if self.search_entry.get() == "Cerca documenti...":
            self.search_entry.delete(0, 'end')
            self.search_entry.config(fg=self.colors['fg_text'])

    def on_search_focus_out(self, event):
        if self.search_entry.get() == "":
            self.search_entry.insert(0, "Cerca documenti...")
            self.search_entry.config(fg='#888888')

    def quick_search(self):
        """Ricerca rapida documenti"""
        query = self.search_entry.get().strip()
        if not query or query == "Cerca documenti...":
            self.refresh_documents_view()
            return

        # Pulisci tree
        for item in self.docs_tree.get_children():
            self.docs_tree.delete(item)

        # Cerca
        self.cursor.execute('''
            SELECT d.id, d.titolo, d.descrizione, c.nome, c.icona,
                   d.percorso_file, d.data_aggiunta, d.preferito
            FROM documenti d
            LEFT JOIN categorie c ON d.categoria_id = c.id
            WHERE d.titolo LIKE ? 
               OR d.descrizione LIKE ? 
               OR c.nome LIKE ? 
               OR d.percorso_file LIKE ?
               OR d.data_aggiunta LIKE ?
            ORDER BY d.data_aggiunta DESC
        ''', (f'%{query}%', f'%{query}%', f'%{query}%', f'%{query}%', f'%{query}%'))

        results = self.cursor.fetchall()

        for doc in results:
            icon = self.get_file_icon(doc[5])
            if doc[7]:  # Preferito
                icon = self.icons['star']

            cat_name = doc[3] if doc[3] else "Nessuna"
            date_str = doc[6].split()[0] if doc[6] else ""
            
            # Pulisci descrizione per la visualizzazione
            desc = doc[2].replace('\n', ' ') if doc[2] else ""
            if len(desc) > 50:
                desc = desc[:47] + "..."

            self.docs_tree.insert('', 'end', values=(icon, doc[1], desc, cat_name, date_str),
                                 tags=(doc[0],))

        self.docs_count.config(text=f"{len(results)} documenti trovati")
        self.update_status(f"Trovati {len(results)} documenti per '{query}'")

    def show_all_documents(self):
        """Mostra tutti i documenti"""
        self.selected_category = None
        self.current_filter = None
        self.docs_title.config(text=f"{self.icons['home']} Tutti i Documenti")
        self.refresh_documents_view()
        self.update_status("Visualizzazione tutti i documenti")

    def on_category_click(self, cat_id, cat_name, cat_icon):
        """Gestisce click su una categoria"""
        self.selected_category = cat_id
        self.current_filter = cat_name
        self.docs_title.config(text=f"{cat_icon} {cat_name}")
        self.refresh_documents_view()
        self.update_status(f"Filtro attivo: {cat_name}")

    def on_document_select(self):
        """Gestisce selezione documento"""
        selected = self.docs_tree.selection()
        if not selected:
            return

        item = self.docs_tree.item(selected[0])
        doc_id = item['tags'][0]

        # Carica dettagli
        self.cursor.execute('''
            SELECT d.titolo, d.descrizione, d.percorso_file, c.nome,
                   d.data_aggiunta, d.data_modifica
            FROM documenti d
            LEFT JOIN categorie c ON d.categoria_id = c.id
            WHERE d.id = ?
        ''', (doc_id,))

        doc = self.cursor.fetchone()
        if doc:
            details = f"""
📄 NOME
{doc[0]}

📝 DESCRIZIONE
{doc[1] if doc[1] else 'Nessuna descrizione'}

📁 CARTELLA
{doc[3] if doc[3] else 'Nessuna cartella'}

📂 PERCORSO
{doc[2]}

📅 AGGIUNTO IL
{doc[4].split()[0] if doc[4] else 'N/D'}

✏️ MODIFICATO IL
{doc[5].split()[0] if doc[5] else 'N/D'}
            """

            self.details_text.config(state='normal')
            self.details_text.delete('1.0', 'end')
            self.details_text.insert('1.0', details.strip())
            self.details_text.config(state='disabled')

    # Funzioni per gestione categorie

    def refresh_categories_panel(self):
        """Aggiorna il pannello delle categorie"""
        # Pulisci
        for widget in self.categories_frame.winfo_children():
            widget.destroy()

        # Carica categorie
        self.cursor.execute('''
            SELECT c.id, c.nome, c.icona, c.colore, COUNT(d.id) as doc_count
            FROM categorie c
            LEFT JOIN documenti d ON d.categoria_id = c.id
            GROUP BY c.id
            ORDER BY c.nome
        ''')

        categories = self.cursor.fetchall()

        for cat in categories:
            cat_id, nome, icona, colore, doc_count = cat

            # Frame categoria
            cat_frame = tk.Frame(self.categories_frame, bg=self.colors['sidebar_bg'],
                                cursor='hand2')
            cat_frame.pack(fill='x', padx=5, pady=2)
            cat_frame.bind('<Button-1>',
                          lambda e, cid=cat_id, cn=nome, ci=icona:
                          self.on_category_click(cid, cn, ci))

            # Icona
            icon_label = tk.Label(cat_frame, text=icona if icona else self.icons['folder'],
                                 bg=self.colors['sidebar_bg'], fg=colore if colore else self.colors['fg_text'],
                                 font=('Segoe UI', 14))
            icon_label.pack(side='left', padx=(10, 5))
            icon_label.bind('<Button-1>',
                           lambda e, cid=cat_id, cn=nome, ci=icona:
                           self.on_category_click(cid, cn, ci))

            # Nome e conteggio
            text_frame = tk.Frame(cat_frame, bg=self.colors['sidebar_bg'])
            text_frame.pack(side='left', fill='x', expand=True)
            text_frame.bind('<Button-1>',
                           lambda e, cid=cat_id, cn=nome, ci=icona:
                           self.on_category_click(cid, cn, ci))

            name_label = tk.Label(text_frame, text=nome,
                                 bg=self.colors['sidebar_bg'], fg=self.colors['fg_text'],
                                 font=('Segoe UI', 10), anchor='w')
            name_label.pack(fill='x')
            name_label.bind('<Button-1>',
                           lambda e, cid=cat_id, cn=nome, ci=icona:
                           self.on_category_click(cid, cn, ci))

            count_label = tk.Label(text_frame, text=f"{doc_count} documenti",
                                  bg=self.colors['sidebar_bg'], fg='#888888',
                                  font=('Segoe UI', 8), anchor='w')
            count_label.pack(fill='x')
            count_label.bind('<Button-1>',
                            lambda e, cid=cat_id, cn=nome, ci=icona:
                            self.on_category_click(cid, cn, ci))

    def add_category_dialog(self):
        """Dialog per aggiungere cartella"""
        dialog = tk.Toplevel(self.root)
        dialog.title("Nuova Cartella")
        dialog.geometry("450x450")
        dialog.configure(bg=self.colors['bg_medium'])
        dialog.transient(self.root)
        dialog.grab_set()

        # Nome
        tk.Label(dialog, text="Nome Cartella:", bg=self.colors['bg_medium'],
                fg=self.colors['fg_text'], font=('Segoe UI', 10)).pack(padx=20, pady=(20, 5), anchor='w')
        nome_entry = tk.Entry(dialog, bg=self.colors['bg_light'], fg=self.colors['fg_text'],
                             font=('Segoe UI', 11), relief='flat')
        nome_entry.pack(padx=20, fill='x', ipady=5)
        nome_entry.focus()

        # Descrizione
        tk.Label(dialog, text="Descrizione:", bg=self.colors['bg_medium'],
                fg=self.colors['fg_text'], font=('Segoe UI', 10)).pack(padx=20, pady=(15, 5), anchor='w')
        desc_text = tk.Text(dialog, bg=self.colors['bg_light'], fg=self.colors['fg_text'],
                           font=('Segoe UI', 10), relief='flat', height=3)
        desc_text.pack(padx=20, fill='x')

        # Checkbox per creare cartella fisica
        create_folder_var = tk.BooleanVar(value=True)
        chk_frame = tk.Frame(dialog, bg=self.colors['bg_medium'])
        chk_frame.pack(padx=20, pady=(15, 5), fill='x')
        
        tk.Checkbutton(chk_frame, text="Crea cartella fisica per archivio", variable=create_folder_var,
                       bg=self.colors['bg_medium'], fg=self.colors['fg_text'],
                       selectcolor=self.colors['bg_dark'], activebackground=self.colors['bg_medium'],
                       activeforeground=self.colors['fg_text'], font=('Segoe UI', 10)).pack(side='left')

        # Info path
        path_label = tk.Label(dialog, text="Percorso: Archivio/...", 
                             bg=self.colors['bg_medium'], fg='#888888',
                             font=('Segoe UI', 8, 'italic'))
        path_label.pack(padx=20, anchor='w')

        def update_path_preview(event=None):
             if create_folder_var.get():
                 name = nome_entry.get().strip()
                 safe_name = "".join([c for c in name if c.isalnum() or c in (' ', '-', '_')]).strip()
                 path_label.config(text=f"Percorso: Archivio/{safe_name}")
             else:
                 path_label.config(text="")
        
        nome_entry.bind('<KeyRelease>', update_path_preview)
        create_folder_var.trace('w', lambda *args: update_path_preview())

        # Bottoni
        btn_frame = tk.Frame(dialog, bg=self.colors['bg_medium'])
        btn_frame.pack(pady=20, side='bottom')

        def save(event=None):
            nome = nome_entry.get().strip()
            desc = desc_text.get("1.0", "end-1c").strip()
            create_folder = create_folder_var.get()
            folder_path = None

            if not nome:
                messagebox.showwarning("Attenzione", "Inserisci il nome della cartella!")
                return

            if create_folder:
                # Default path: Archivio/NomeCartella
                # Use 'Archivio' directory in the parent folder of 'Programma'
                base_path = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "Archivio")
                
                if not os.path.exists(base_path):
                    try:
                        os.makedirs(base_path)
                    except OSError as e:
                        messagebox.showerror("Errore", f"Impossibile creare cartella Archivio: {e}")
                        return
                
                # Sanitize folder name
                safe_name = "".join([c for c in nome if c.isalnum() or c in (' ', '-', '_')]).strip()
                if not safe_name:
                    safe_name = "Nuova_Cartella"
                    
                folder_path = os.path.join(base_path, safe_name)
                
                if not os.path.exists(folder_path):
                    try:
                        os.makedirs(folder_path)
                    except OSError as e:
                        messagebox.showerror("Errore", f"Impossibile creare la cartella: {e}")
                        return
            
            try:
                self.cursor.execute(
                    "INSERT INTO categorie (nome, descrizione, path) VALUES (?, ?, ?)",
                    (nome, desc, folder_path)
                )
                self.conn.commit()
                self.refresh_categories_panel()
                self.refresh_documents_view()
                self.update_status(f"Cartella '{nome}' creata")
                dialog.destroy()
            except sqlite3.IntegrityError:
                messagebox.showerror("Errore", "Esiste già una cartella con questo nome!")

        # Bind tasto Invio
        dialog.bind('<Return>', save)

        tk.Button(btn_frame, text="Salva", bg=self.colors['success'], fg='white',
                 font=('Segoe UI', 10, 'bold'), relief='flat', cursor='hand2',
                 command=save).pack(side='left', padx=5, ipadx=20, ipady=5)

        tk.Button(btn_frame, text="Annulla", bg=self.colors['bg_light'], fg='white',
                 font=('Segoe UI', 10), relief='flat', cursor='hand2',
                 command=dialog.destroy).pack(side='left', padx=5, ipadx=20, ipady=5)

    def edit_category_dialog(self):
        """Dialog per modificare cartella"""
        if not self.selected_category:
            messagebox.showwarning("Attenzione", "Seleziona una cartella da modificare!")
            return

        # Carica dati categoria
        self.cursor.execute("SELECT nome, descrizione FROM categorie WHERE id = ?",
                           (self.selected_category,))
        cat_data = self.cursor.fetchone()
        if not cat_data:
            return

        dialog = tk.Toplevel(self.root)
        dialog.title("Modifica Cartella")
        dialog.geometry("400x350")
        dialog.configure(bg=self.colors['bg_medium'])
        dialog.transient(self.root)
        dialog.grab_set()

        # Nome
        tk.Label(dialog, text="Nome Cartella:", bg=self.colors['bg_medium'],
                fg=self.colors['fg_text'], font=('Segoe UI', 10)).pack(padx=20, pady=(20, 5), anchor='w')
        nome_entry = tk.Entry(dialog, bg=self.colors['bg_light'], fg=self.colors['fg_text'],
                             font=('Segoe UI', 11), relief='flat')
        nome_entry.pack(padx=20, fill='x', ipady=5)
        nome_entry.insert(0, cat_data[0])
        nome_entry.focus()

        # Descrizione
        tk.Label(dialog, text="Descrizione:", bg=self.colors['bg_medium'],
                fg=self.colors['fg_text'], font=('Segoe UI', 10)).pack(padx=20, pady=(15, 5), anchor='w')
        desc_text = tk.Text(dialog, bg=self.colors['bg_light'], fg=self.colors['fg_text'],
                           font=('Segoe UI', 10), relief='flat', height=3)
        desc_text.pack(padx=20, fill='x')
        desc_text.insert("1.0", cat_data[1] if cat_data[1] else "")

        # Bottoni
        btn_frame = tk.Frame(dialog, bg=self.colors['bg_medium'])
        btn_frame.pack(pady=20, side='bottom')

        def save(event=None):
            nome = nome_entry.get().strip()
            desc = desc_text.get("1.0", "end-1c").strip()

            if not nome:
                messagebox.showwarning("Attenzione", "Inserisci il nome della cartella!")
                return

            try:
                self.cursor.execute(
                    "UPDATE categorie SET nome = ?, descrizione = ? WHERE id = ?",
                    (nome, desc, self.selected_category)
                )
                self.conn.commit()
                self.refresh_categories_panel()
                self.refresh_documents_view()
                self.update_status(f"Cartella '{nome}' modificata")
                dialog.destroy()
            except sqlite3.IntegrityError:
                messagebox.showerror("Errore", "Esiste già una cartella con questo nome!")

        # Bind tasto Invio
        dialog.bind('<Return>', save)

        tk.Button(btn_frame, text="Salva", bg=self.colors['success'], fg='white',
                 font=('Segoe UI', 10, 'bold'), relief='flat', cursor='hand2',
                 command=save).pack(side='left', padx=5, ipadx=20, ipady=5)

        tk.Button(btn_frame, text="Annulla", bg=self.colors['bg_light'], fg='white',
                 font=('Segoe UI', 10), relief='flat', cursor='hand2',
                 command=dialog.destroy).pack(side='left', padx=5, ipadx=20, ipady=5)

    def delete_category(self):
        """Elimina cartella selezionata"""
        if not self.selected_category:
            messagebox.showwarning("Attenzione", "Seleziona una cartella da eliminare!")
            return

        self.cursor.execute("SELECT nome FROM categorie WHERE id = ?",
                           (self.selected_category,))
        cat_name = self.cursor.fetchone()[0]

        if not messagebox.askyesno("Conferma",
            f"Eliminare la cartella '{cat_name}'?\n\n"
            "I documenti associati non saranno eliminati (rimarranno nel database ma senza cartella)."):
            return

        try:
            self.cursor.execute("UPDATE documenti SET categoria_id = NULL WHERE categoria_id = ?",
                               (self.selected_category,))
            self.cursor.execute("DELETE FROM categorie WHERE id = ?",
                               (self.selected_category,))
            self.conn.commit()

            self.selected_category = None
            self.refresh_categories_panel()
            self.refresh_documents_view()
            self.update_status(f"Cartella '{cat_name}' eliminata")
        except Exception as e:
            messagebox.showerror("Errore", f"Errore durante l'eliminazione: {str(e)}")

    # Funzioni per gestione documenti

    def refresh_documents_view(self):
        """Aggiorna la vista documenti"""
        # Pulisci tree
        for item in self.docs_tree.get_children():
            self.docs_tree.delete(item)

        # Query base
        if self.selected_category:
            self.cursor.execute('''
                SELECT d.id, d.titolo, d.descrizione, c.nome, c.icona,
                       d.percorso_file, d.data_aggiunta, d.preferito
                FROM documenti d
                LEFT JOIN categorie c ON d.categoria_id = c.id
                WHERE d.categoria_id = ?
                ORDER BY d.preferito DESC, d.data_aggiunta DESC
            ''', (self.selected_category,))
        else:
            self.cursor.execute('''
                SELECT d.id, d.titolo, d.descrizione, c.nome, c.icona,
                       d.percorso_file, d.data_aggiunta, d.preferito
                FROM documenti d
                LEFT JOIN categorie c ON d.categoria_id = c.id
                ORDER BY d.preferito DESC, d.data_aggiunta DESC
            ''')

        documents = self.cursor.fetchall()

        for doc in documents:
            icon = self.get_file_icon(doc[5])
            if doc[7]:  # Preferito
                icon = self.icons['star']

            cat_name = doc[3] if doc[3] else "Nessuna"
            date_str = doc[6].split()[0] if doc[6] else ""
            
            # Pulisci descrizione per la visualizzazione
            desc = doc[2].replace('\n', ' ') if doc[2] else ""
            if len(desc) > 50:
                desc = desc[:47] + "..."

            self.docs_tree.insert('', 'end', values=(icon, doc[1], desc, cat_name, date_str),
                                 tags=(doc[0],))

        self.docs_count.config(text=f"{len(documents)} documenti")
        self.update_status()

    def get_file_icon(self, filepath):
        """Restituisce l'icona appropriata per il tipo di file"""
        if not filepath:
            return self.icons['file']

        ext = os.path.splitext(filepath)[1].lower()

        if ext in ['.pdf']:
            return self.icons['pdf']
        elif ext in ['.doc', '.docx']:
            return self.icons['word']
        elif ext in ['.xls', '.xlsx']:
            return self.icons['excel']
        elif ext in ['.png', '.jpg', '.jpeg', '.gif', '.bmp']:
            return self.icons['image']
        else:
            return self.icons['document']

    def add_document_dialog(self):
        """Dialog per aggiungere documento"""
        dialog = tk.Toplevel(self.root)
        dialog.title("Nuovo Documento")
        dialog.geometry("550x550")
        dialog.configure(bg=self.colors['bg_medium'])
        dialog.transient(self.root)
        dialog.grab_set()

        # Titolo
        tk.Label(dialog, text="Titolo Documento:", bg=self.colors['bg_medium'],
                fg=self.colors['fg_text'], font=('Segoe UI', 10)).pack(padx=20, pady=(20, 5), anchor='w')
        titolo_entry = tk.Entry(dialog, bg=self.colors['bg_light'], fg=self.colors['fg_text'],
                               font=('Segoe UI', 11), relief='flat')
        titolo_entry.pack(padx=20, fill='x', ipady=5)
        titolo_entry.focus()

        # Descrizione
        tk.Label(dialog, text="Descrizione:", bg=self.colors['bg_medium'],
                fg=self.colors['fg_text'], font=('Segoe UI', 10)).pack(padx=20, pady=(15, 5), anchor='w')
        desc_text = tk.Text(dialog, bg=self.colors['bg_light'], fg=self.colors['fg_text'],
                           font=('Segoe UI', 10), relief='flat', height=3)
        desc_text.pack(padx=20, fill='x')

        # File
        tk.Label(dialog, text="File:", bg=self.colors['bg_medium'],
                fg=self.colors['fg_text'], font=('Segoe UI', 10)).pack(padx=20, pady=(15, 5), anchor='w')

        file_frame = tk.Frame(dialog, bg=self.colors['bg_medium'])
        file_frame.pack(padx=20, fill='x')

        file_entry = tk.Entry(file_frame, bg=self.colors['bg_light'], fg=self.colors['fg_text'],
                             font=('Segoe UI', 10), relief='flat')
        file_entry.pack(side='left', fill='x', expand=True, ipady=5)

        def browse():
            filename = filedialog.askopenfilename(title="Seleziona Documento")
            if filename:
                file_entry.delete(0, 'end')
                file_entry.insert(0, filename)
                # Auto-fill title if empty
                if not titolo_entry.get().strip():
                     titolo_entry.insert(0, os.path.splitext(os.path.basename(filename))[0])

        tk.Button(file_frame, text="Sfoglia...", bg=self.colors['accent_blue'], fg='white',
                 font=('Segoe UI', 9), relief='flat', cursor='hand2',
                 command=browse).pack(side='left', padx=(10, 0), ipadx=10, ipady=5)

        # Cartella
        tk.Label(dialog, text="Cartella:", bg=self.colors['bg_medium'],
                fg=self.colors['fg_text'], font=('Segoe UI', 10)).pack(padx=20, pady=(15, 5), anchor='w')

        self.cursor.execute("SELECT id, nome FROM categorie ORDER BY nome")
        categories = self.cursor.fetchall()
        cat_names = ['Nessuna'] + [cat[1] for cat in categories]

        cat_var = tk.StringVar(value=cat_names[0])
        cat_combo = ttk.Combobox(dialog, textvariable=cat_var, values=cat_names,
                                state='readonly', font=('Segoe UI', 10))
        cat_combo.pack(padx=20, fill='x', ipady=3)

        # Checkbox per copiare file
        copy_file_var = tk.BooleanVar(value=False)
        copy_chk = tk.Checkbutton(dialog, text="Copia file nella cartella di archivio", 
                                 variable=copy_file_var, state='disabled',
                                 bg=self.colors['bg_medium'], fg=self.colors['fg_text'],
                                 selectcolor=self.colors['bg_dark'], activebackground=self.colors['bg_medium'],
                                 activeforeground=self.colors['fg_text'], font=('Segoe UI', 10))
        copy_chk.pack(padx=20, pady=(15, 5), anchor='w')

        def on_cat_change(event):
            cat_nome = cat_var.get()
            if cat_nome != 'Nessuna':
                self.cursor.execute("SELECT path FROM categorie WHERE nome = ?", (cat_nome,))
                res = self.cursor.fetchone()
                if res and res[0] and os.path.exists(res[0]):
                    copy_chk.config(state='normal')
                    copy_file_var.set(True)
                    return
            copy_chk.config(state='disabled')
            copy_file_var.set(False)

        cat_combo.bind('<<ComboboxSelected>>', on_cat_change)

        # Bottoni
        btn_frame = tk.Frame(dialog, bg=self.colors['bg_medium'])
        btn_frame.pack(pady=20)

        def save():
            titolo = titolo_entry.get().strip()
            desc = desc_text.get("1.0", "end-1c").strip()
            file_path = file_entry.get().strip()
            cat_nome = cat_var.get()

            if not titolo:
                messagebox.showwarning("Attenzione", "Inserisci il titolo!")
                return

            if not file_path:
                messagebox.showwarning("Attenzione", "Seleziona un file!")
                return

            if not os.path.exists(file_path):
                messagebox.showerror("Errore", "Il file selezionato non esiste!")
                return

            # Ottieni ID categoria
            cat_id = None
            dest_folder = None
            
            if cat_nome != 'Nessuna':
                self.cursor.execute("SELECT id, path FROM categorie WHERE nome = ?", (cat_nome,))
                result = self.cursor.fetchone()
                if result:
                    cat_id = result[0]
                    dest_folder = result[1]

            final_path = file_path

            # Copia file se richiesto
            if copy_file_var.get() and dest_folder and os.path.exists(dest_folder):
                 try:
                    filename = os.path.basename(file_path)
                    dest_path = os.path.join(dest_folder, filename)
                    
                    # Handle duplicate names
                    base, ext = os.path.splitext(filename)
                    counter = 1
                    while os.path.exists(dest_path):
                        dest_path = os.path.join(dest_folder, f"{base}_{counter}{ext}")
                        counter += 1
                        
                    shutil.copy2(file_path, dest_path)
                    final_path = dest_path
                 except Exception as e:
                    messagebox.showerror("Errore", f"Impossibile copiare il file: {e}")
                    return

            try:
                self.cursor.execute(
                    "INSERT INTO documenti (titolo, descrizione, percorso_file, categoria_id) VALUES (?, ?, ?, ?)",
                    (titolo, desc, final_path, cat_id)
                )
                self.conn.commit()
                self.refresh_documents_view()
                self.refresh_categories_panel()
                self.update_status(f"Documento '{titolo}' aggiunto")
                dialog.destroy()
            except Exception as e:
                messagebox.showerror("Errore", f"Errore durante l'aggiunta: {str(e)}")

        tk.Button(btn_frame, text="Aggiungi", bg=self.colors['success'], fg='white',
                 font=('Segoe UI', 10, 'bold'), relief='flat', cursor='hand2',
                 command=save).pack(side='left', padx=5, ipadx=20, ipady=5)

        tk.Button(btn_frame, text="Annulla", bg=self.colors['bg_light'], fg='white',
                 font=('Segoe UI', 10), relief='flat', cursor='hand2',
                 command=dialog.destroy).pack(side='left', padx=5, ipadx=20, ipady=5)

    def edit_document_dialog(self):
        """Dialog per modificare documento"""
        selected = self.docs_tree.selection()
        if not selected:
            messagebox.showwarning("Attenzione", "Seleziona un documento da modificare!")
            return

        item = self.docs_tree.item(selected[0])
        doc_id = item['tags'][0]

        # Carica dati documento
        self.cursor.execute('''
            SELECT titolo, descrizione, percorso_file, categoria_id
            FROM documenti WHERE id = ?
        ''', (doc_id,))
        doc_data = self.cursor.fetchone()
        if not doc_data:
            return

        dialog = tk.Toplevel(self.root)
        dialog.title("Modifica Documento")
        dialog.geometry("550x550")
        dialog.configure(bg=self.colors['bg_medium'])
        dialog.transient(self.root)
        dialog.grab_set()

        # Titolo
        tk.Label(dialog, text="Titolo Documento:", bg=self.colors['bg_medium'],
                fg=self.colors['fg_text'], font=('Segoe UI', 10)).pack(padx=20, pady=(20, 5), anchor='w')
        titolo_entry = tk.Entry(dialog, bg=self.colors['bg_light'], fg=self.colors['fg_text'],
                               font=('Segoe UI', 11), relief='flat')
        titolo_entry.pack(padx=20, fill='x', ipady=5)
        titolo_entry.insert(0, doc_data[0])

        # Descrizione
        tk.Label(dialog, text="Descrizione:", bg=self.colors['bg_medium'],
                fg=self.colors['fg_text'], font=('Segoe UI', 10)).pack(padx=20, pady=(15, 5), anchor='w')
        desc_text = tk.Text(dialog, bg=self.colors['bg_light'], fg=self.colors['fg_text'],
                           font=('Segoe UI', 10), relief='flat', height=3)
        desc_text.pack(padx=20, fill='x')
        desc_text.insert("1.0", doc_data[1] if doc_data[1] else "")

        # File
        tk.Label(dialog, text="File:", bg=self.colors['bg_medium'],
                fg=self.colors['fg_text'], font=('Segoe UI', 10)).pack(padx=20, pady=(15, 5), anchor='w')

        file_frame = tk.Frame(dialog, bg=self.colors['bg_medium'])
        file_frame.pack(padx=20, fill='x')

        file_entry = tk.Entry(file_frame, bg=self.colors['bg_light'], fg=self.colors['fg_text'],
                             font=('Segoe UI', 10), relief='flat')
        file_entry.pack(side='left', fill='x', expand=True, ipady=5)
        file_entry.insert(0, doc_data[2])

        def browse():
            filename = filedialog.askopenfilename(title="Seleziona Documento")
            if filename:
                file_entry.delete(0, 'end')
                file_entry.insert(0, filename)

        tk.Button(file_frame, text="Sfoglia...", bg=self.colors['accent_blue'], fg='white',
                 font=('Segoe UI', 9), relief='flat', cursor='hand2',
                 command=browse).pack(side='left', padx=(10, 0), ipadx=10, ipady=5)

        # Cartella
        tk.Label(dialog, text="Cartella:", bg=self.colors['bg_medium'],
                fg=self.colors['fg_text'], font=('Segoe UI', 10)).pack(padx=20, pady=(15, 5), anchor='w')

        self.cursor.execute("SELECT id, nome FROM categorie ORDER BY nome")
        categories = self.cursor.fetchall()
        cat_names = ['Nessuna'] + [cat[1] for cat in categories]
        
        # Find current category name
        current_cat_name = 'Nessuna'
        if doc_data[3]:
            for cat in categories:
                if cat[0] == doc_data[3]:
                    current_cat_name = cat[1]
                    break

        cat_var = tk.StringVar(value=current_cat_name)
        cat_combo = ttk.Combobox(dialog, textvariable=cat_var, values=cat_names,
                                state='readonly', font=('Segoe UI', 10))
        cat_combo.pack(padx=20, fill='x', ipady=3)

        # Bottoni
        btn_frame = tk.Frame(dialog, bg=self.colors['bg_medium'])
        btn_frame.pack(pady=20)

        def save():
            titolo = titolo_entry.get().strip()
            desc = desc_text.get("1.0", "end-1c").strip()
            file_path = file_entry.get().strip()
            cat_nome = cat_var.get()

            if not titolo:
                messagebox.showwarning("Attenzione", "Inserisci il titolo!")
                return

            if not file_path:
                messagebox.showwarning("Attenzione", "Seleziona un file!")
                return
            
            # Ottieni ID categoria
            cat_id = None
            if cat_nome != 'Nessuna':
                self.cursor.execute("SELECT id FROM categorie WHERE nome = ?", (cat_nome,))
                result = self.cursor.fetchone()
                if result:
                    cat_id = result[0]

            try:
                self.cursor.execute(
                    "UPDATE documenti SET titolo = ?, descrizione = ?, percorso_file = ?, categoria_id = ? WHERE id = ?",
                    (titolo, desc, file_path, cat_id, doc_id)
                )
                self.conn.commit()
                self.refresh_documents_view()
                self.update_status(f"Documento '{titolo}' modificato")
                dialog.destroy()
            except Exception as e:
                messagebox.showerror("Errore", f"Errore durante la modifica: {str(e)}")

        tk.Button(btn_frame, text="Salva Modifiche", bg=self.colors['success'], fg='white',
                 font=('Segoe UI', 10, 'bold'), relief='flat', cursor='hand2',
                 command=save).pack(side='left', padx=5, ipadx=20, ipady=5)

        tk.Button(btn_frame, text="Annulla", bg=self.colors['bg_light'], fg='white',
                 font=('Segoe UI', 10), relief='flat', cursor='hand2',
                 command=dialog.destroy).pack(side='left', padx=5, ipadx=20, ipady=5)

    def delete_document(self):
        """Elimina documento selezionato"""
        selected = self.docs_tree.selection()
        if not selected:
            messagebox.showwarning("Attenzione", "Seleziona un documento da eliminare!")
            return

        item = self.docs_tree.item(selected[0])
        doc_id = item['tags'][0]
        doc_title = item['values'][1]

        if not messagebox.askyesno("Conferma",
            f"Eliminare il documento '{doc_title}'?\n\n"
            "Il file non sarà eliminato dal disco."):
            return

        try:
            self.cursor.execute("DELETE FROM documenti WHERE id = ?", (doc_id,))
            self.conn.commit()
            self.refresh_documents_view()
            self.refresh_categories_panel()
            self.update_status(f"Documento '{doc_title}' eliminato")

            # Pulisci dettagli
            self.details_text.config(state='normal')
            self.details_text.delete('1.0', 'end')
            self.details_text.config(state='disabled')
        except Exception as e:
            messagebox.showerror("Errore", f"Errore durante l'eliminazione: {str(e)}")

    def open_selected_document(self):
        """Apre il documento selezionato"""
        selected = self.docs_tree.selection()
        if not selected:
            messagebox.showwarning("Attenzione", "Seleziona un documento da aprire!")
            return

        item = self.docs_tree.item(selected[0])
        doc_id = item['tags'][0]

        self.cursor.execute("SELECT percorso_file FROM documenti WHERE id = ?", (doc_id,))
        result = self.cursor.fetchone()

        if result:
            self.open_file(result[0])

    def open_file(self, filepath):
        """Apre un file con l'applicazione predefinita"""
        if not os.path.exists(filepath):
            messagebox.showerror("Errore", f"File non trovato:\n{filepath}")
            return

        try:
            if platform.system() == 'Windows':
                os.startfile(filepath)
            elif platform.system() == 'Darwin':
                subprocess.run(['open', filepath])
            else:
                subprocess.run(['xdg-open', filepath])

            self.update_status(f"Apertura file: {os.path.basename(filepath)}")
        except Exception as e:
            messagebox.showerror("Errore", f"Impossibile aprire il file:\n{str(e)}")

    def update_status(self, message="Pronto"):
        """Aggiorna la barra di stato"""
        self.status_label.config(text=message)

        # Conta documenti e categorie
        self.cursor.execute("SELECT COUNT(*) FROM documenti")
        doc_count = self.cursor.fetchone()[0]

        self.cursor.execute("SELECT COUNT(*) FROM categorie")
        cat_count = self.cursor.fetchone()[0]

        self.db_info_label.config(
            text=f"Database: {doc_count} documenti | {cat_count} categorie"
        )

    def __del__(self):
        """Chiude la connessione al database"""
        if hasattr(self, 'conn'):
            self.conn.close()


def main():
    root = tk.Tk()
    app = ModernCatalog(root)
    root.mainloop()


if __name__ == "__main__":
    main()
