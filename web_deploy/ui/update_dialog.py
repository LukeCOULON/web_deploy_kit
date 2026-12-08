"""Fenêtre de vérification et d'installation des mises à jour."""

import threading
import tkinter as tk
from tkinter import messagebox, ttk

from web_deploy.core.updater import apply_update, check_for_update


def show_update_dialog(root, project_root, is_busy=lambda: False):
    window = tk.Toplevel(root)
    window.title("Mise à jour du kit")
    window.geometry("680x500")
    window.minsize(580, 400)
    window.transient(root)
    window.grab_set()

    body = ttk.Frame(window, padding=20)
    body.pack(fill="both", expand=True)
    ttk.Label(body, text="Mise à jour du kit", style="Section.TLabel").pack(anchor="w")
    ttk.Label(body, text="Source : github.com/LukeCOULON/web_deploy_kit", style="Muted.TLabel").pack(anchor="w", pady=(4, 12))
    status = tk.StringVar(value="Vérification du dépôt GitHub…")
    ttk.Label(body, textvariable=status, wraplength=620).pack(anchor="w", pady=(0, 10))

    list_frame = ttk.Frame(body)
    list_frame.pack(fill="both", expand=True)
    files = tk.Listbox(list_frame, borderwidth=0, highlightthickness=1, highlightbackground="#dbe4f0")
    scrollbar = ttk.Scrollbar(list_frame, orient="vertical", command=files.yview)
    files.configure(yscrollcommand=scrollbar.set)
    files.pack(side="left", fill="both", expand=True)
    scrollbar.pack(side="right", fill="y")

    actions = ttk.Frame(body)
    actions.pack(fill="x", pady=(14, 0))
    ttk.Button(actions, text="Fermer", command=window.destroy).pack(side="left")
    install_button = ttk.Button(actions, text="Installer la mise à jour", state="disabled", style="Accent.TButton")
    install_button.pack(side="right")
    plan = None

    def show_plan(result):
        nonlocal plan
        if not window.winfo_exists():
            return
        plan = result
        files.delete(0, "end")
        for name in result.changed:
            files.insert("end", name)
        if result.changed:
            status.set(f"Commit {result.commit[:12]} · {len(result.changed)} fichier(s) à remplacer ou ajouter.")
            install_button.configure(state="normal")
        else:
            status.set(f"Déjà à jour avec le commit {result.commit[:12]}.")

    def show_error(error):
        if window.winfo_exists():
            status.set(f"Échec : {error}")

    def check_worker():
        try:
            result = check_for_update(project_root)
        except Exception as exc:
            root.after(0, show_error, str(exc))
            return
        root.after(0, show_plan, result)

    def install():
        if plan is None or is_busy():
            messagebox.showwarning("Mise à jour", "Arrêtez les services du kit avant la mise à jour.", parent=window)
            return
        if not messagebox.askyesno(
            "Confirmer la mise à jour",
            f"Remplacer {len(plan.changed)} fichier(s) du kit par le commit {plan.commit[:12]} ?\n\n"
            "Les fichiers actuels seront sauvegardés. Redémarrez ensuite l'application.",
            parent=window,
        ):
            return
        install_button.configure(state="disabled")
        status.set("Installation en cours…")

        def install_worker():
            try:
                backup = apply_update(plan)
            except Exception as exc:
                root.after(0, show_error, str(exc))
                return
            root.after(0, lambda: status.set(f"Mise à jour installée. Sauvegarde : {backup}. Redémarrez l'application."))

        threading.Thread(target=install_worker, daemon=True).start()

    install_button.configure(command=install)
    threading.Thread(target=check_worker, daemon=True).start()
    return window
