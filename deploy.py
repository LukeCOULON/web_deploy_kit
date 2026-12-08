#!/usr/bin/env python3
"""Accueil du kit Web Deployer."""

import subprocess
import sys
import tkinter as tk
from pathlib import Path
from tkinter import messagebox, ttk

from web_deploy.ui.config_ui import ConfigUI
from web_deploy.ui.theme import INK, MUTED, SURFACE, apply_theme
from web_deploy.ui.update_dialog import show_update_dialog


def choose_version():
    root = tk.Tk()
    root.title("Web Deployer — Accueil")
    root.geometry("780x540")
    root.minsize(680, 480)
    apply_theme(root)

    main = ttk.Frame(root, padding=32)
    main.pack(fill="both", expand=True)
    ttk.Label(main, text="Web Deployer", style="Title.TLabel").pack(anchor="w")
    ttk.Label(
        main,
        text="Choisissez comment préparer et lancer votre application Python.",
        style="Muted.TLabel",
    ).pack(anchor="w", pady=(5, 28))

    cards = ttk.Frame(main)
    cards.pack(fill="both", expand=True)
    cards.columnconfigure(0, weight=1, uniform="card")
    cards.columnconfigure(1, weight=1, uniform="card")
    cards.rowconfigure(0, weight=1)

    def launch_simple():
        script = Path(__file__).parent / "web_deploy" / "simple_version" / "deploy.py"
        try:
            subprocess.Popen([sys.executable, str(script)], cwd=Path.cwd())
        except OSError as exc:
            messagebox.showerror("Version simple", str(exc), parent=root)
            return
        root.destroy()

    def launch_advanced():
        root.destroy()
        ConfigUI().run()

    def add_card(column, title, description, details, action, command):
        card = tk.Frame(cards, background=SURFACE, highlightbackground="#dbe4f0", highlightthickness=1)
        card.grid(row=0, column=column, sticky="nsew", padx=(0, 10) if column == 0 else (10, 0))
        tk.Label(card, text=title, background=SURFACE, foreground=INK, font=("TkDefaultFont", 18, "bold"), anchor="w").pack(fill="x", padx=24, pady=(28, 8))
        tk.Label(card, text=description, background=SURFACE, foreground=MUTED, font=("TkDefaultFont", 10), wraplength=280, justify="left", anchor="nw").pack(fill="x", padx=24)
        tk.Label(card, text=details, background=SURFACE, foreground=INK, font=("TkDefaultFont", 10), wraplength=280, justify="left", anchor="nw").pack(fill="x", padx=24, pady=(22, 16))
        ttk.Button(card, text=action, command=command, style="Accent.TButton").pack(side="bottom", fill="x", padx=24, pady=24)

    add_card(0, "Version simple", "Le kit analyse le projet et propose les réglages adaptés à ce PC.", "Détection du serveur\nChoix de ports disponibles\nRéglages essentiels", "Ouvrir la version simple", launch_simple)
    add_card(1, "Version avancée", "Configurez les options réseau et les contrôles d'accès.", "Caddy et HTTPS\nTunnel Cloudflare\nSanté et diagnostics", "Ouvrir la version avancée", launch_advanced)

    ttk.Label(main, text=f"Projet  {Path.cwd()}", style="Muted.TLabel").pack(anchor="w", pady=(20, 0))
    ttk.Button(main, text="Vérifier les mises à jour", command=lambda: show_update_dialog(root, Path.cwd())).pack(anchor="e", pady=(8, 0))
    root.mainloop()


if __name__ == "__main__":
    choose_version()
