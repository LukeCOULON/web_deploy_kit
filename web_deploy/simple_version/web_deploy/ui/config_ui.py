import json
import os
import shlex
import subprocess
import sys
import threading
import webbrowser
import tkinter as tk
from tkinter import ttk, filedialog, messagebox

from web_deploy.core.deployer import Deployer
from web_deploy.core.port_database import check_port, initialize_database
from web_deploy.core.auto_config import scan_project
from web_deploy.ui.theme import apply_theme
from web_deploy.ui.update_dialog import show_update_dialog

CONFIG_FILE = "web_deploy_config.json"


class ConfigUI:
    def __init__(self):
        self.root = tk.Tk()
        self.root.title("Web Deployer")
        self.root.geometry("820x680")
        self.root.minsize(700, 600)
        apply_theme(self.root)

        self.server_file = tk.StringVar()
        self.server_module = tk.StringVar(value="")
        self.server_args = tk.StringVar(value="")
        self.command_summary = tk.StringVar(value="Fichier serveur à détecter")
        self.scan_summary = tk.StringVar(value="Analyse du projet en cours…")
        self.host = tk.StringVar(value="127.0.0.1")
        self.port = tk.IntVar(value=5555)
        self.public_port = tk.IntVar(value=8000)
        self.proxy_enabled = tk.BooleanVar(value=True)
        self.use_venv = tk.BooleanVar(value=True)
        self.show_classic_logs = tk.BooleanVar(value=False)

        self.status = tk.StringVar(value="Prêt.")
        self.public_ip = tk.StringVar(value="IP publique : détection...")
        self.public_url = tk.StringVar(value="http://...:8080")
        self.deployer = None
        self._deployment_in_progress = False
        self._services_active = False
        self._closing = False
        self._public_ip_value = None
        self.root.protocol("WM_DELETE_WINDOW", self._on_close)
        initialize_database()
        self._show_config_after_tutorial()

    def _clear(self):
        for widget in self.root.winfo_children():
            widget.destroy()

    def _show_tutorial(self):
        self._clear()

        main = ttk.Frame(self.root, padding=18)
        main.pack(fill="both", expand=True)

        ttk.Label(
            main, text="WEB DEPLOYER — GUIDE",
            font=("TkDefaultFont", 18, "bold")
        ).pack(anchor="w")

        ttk.Label(
            main,
            text="Avant de déployer, prépare la redirection de port sur ton routeur.",
            wraplength=650
        ).pack(anchor="w", pady=(4, 14))

        guide = ttk.LabelFrame(main, text="Configuration du routeur", padding=14)
        guide.pack(fill="both", expand=True)

        local_ip = self._get_local_ip()

        lines = [
            ("1.", "Ouvre la page d'administration de ton routeur / ta box."),
            ("2.", "Cherche la rubrique NAT, Redirection de ports, Port Forwarding ou Serveur virtuel."),
            ("3.", "Crée une règle TCP qui redirige un port public vers le PC qui héberge ton projet."),
            ("4.", f"Adresse IP interne à utiliser : {local_ip}"),
            ("5.", "Avec le proxy, le port interne du routeur est le port public du proxy, par défaut 8000."),
            ("6.", "Port externe : choisis le port que les visiteurs utiliseront, par défaut 8000."),
            ("7.", "Enregistre la règle et, si possible, réserve cette adresse IP dans le DHCP du routeur."),
        ]

        for num, desc in lines:
            row = ttk.Frame(guide)
            row.pack(fill="x", pady=5)
            ttk.Label(row, text=num, width=4, font=("TkDefaultFont", 10, "bold")).pack(side="left", anchor="n")
            ttk.Label(row, text=desc, wraplength=590, justify="left").pack(side="left", fill="x", expand=True)

        example = ttk.LabelFrame(main, text="Exemple de règle", padding=12)
        example.pack(fill="x", pady=12)

        example_text = (
            f"IP interne : {local_ip}\n"
            "Protocole   : TCP\n"
            "Port externe: 8000\n"
            "Port interne: 8000 (avec proxy)"
        )
        ttk.Label(example, text=example_text, justify="left", font=("TkFixedFont", 10)).pack(anchor="w")

        warning = ttk.Label(
            main,
            text="Attention : ouvrir un port rend un service accessible depuis Internet. "
                 "N'expose que le service prévu et utilise HTTPS/authentification pour un vrai site public.",
            wraplength=650,
            justify="left"
        )
        warning.pack(fill="x", pady=(4, 12))

        ttk.Button(
            main,
            text="J'AI COMPRIS — CONTINUER",
            command=self._show_config
        ).pack(anchor="e")

    def _get_local_ip(self):
        import socket
        try:
            sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
            sock.connect(("192.0.2.1", 80))
            ip = sock.getsockname()[0]
            sock.close()
            return ip
        except OSError:
            return "IP locale non détectée"

    def _show_config(self):
        self._show_network_tutorial()

    def _show_network_tutorial(self):
        self._clear()

        # Mise en page fixe : le bouton d'action reste toujours visible.
        main = ttk.Frame(self.root, padding=(14, 12))
        main.pack(fill="both", expand=True)
        main.columnconfigure(0, weight=1)
        main.rowconfigure(2, weight=1)

        ttk.Label(
            main, text="WEB DEPLOYER — ACCÈS PUBLIC",
            font=("TkDefaultFont", 17, "bold")
        ).grid(row=0, column=0, sticky="w")

        ttk.Label(
            main,
            text="Vérifie le PC, le routeur et l'accès Internet avant de lancer le site.",
            wraplength=700, justify="left"
        ).grid(row=1, column=0, sticky="ew", pady=(4, 8))

        # Zone centrale défilante : son contenu ne peut plus pousser le bouton hors écran.
        content_frame = ttk.Frame(main)
        content_frame.grid(row=2, column=0, sticky="nsew")
        content_frame.columnconfigure(0, weight=1)
        content_frame.rowconfigure(0, weight=1)

        canvas = tk.Canvas(content_frame, highlightthickness=0)
        scrollbar = ttk.Scrollbar(content_frame, orient="vertical", command=canvas.yview)
        canvas.configure(yscrollcommand=scrollbar.set)
        canvas.grid(row=0, column=0, sticky="nsew")
        scrollbar.grid(row=0, column=1, sticky="ns")

        body = ttk.Frame(canvas, padding=(2, 2, 8, 8))
        window_id = canvas.create_window((0, 0), window=body, anchor="nw")
        body.columnconfigure(0, weight=1)

        def update_scroll(_event=None):
            canvas.configure(scrollregion=canvas.bbox("all"))

        def resize_body(event):
            canvas.itemconfigure(window_id, width=event.width)

        body.bind("<Configure>", update_scroll)
        canvas.bind("<Configure>", resize_body)

        local_ip = self._get_local_ip()
        public_port = self.public_port.get()

        firewall = ttk.LabelFrame(body, text="1 — Autoriser le port public sur le PC", padding=10)
        firewall.grid(row=0, column=0, sticky="ew", pady=(0, 8))
        ttk.Label(
            firewall,
            text=(
                "Windows (PowerShell administrateur) :\n"
                f"New-NetFirewallRule -DisplayName \"Web Deployer {public_port}\" -Direction Inbound -Protocol TCP -LocalPort {public_port} -Action Allow\n\n"
                "Linux / UFW :  sudo ufw allow PORT/tcp\n"
                "Linux / firewalld :  sudo firewall-cmd --permanent --add-port=PORT/tcp puis sudo firewall-cmd --reload"
            ),
            justify="left", wraplength=650, font=("TkFixedFont", 9)
        ).pack(anchor="w", fill="x")

        router = ttk.LabelFrame(body, text="2 — Configurer le routeur / la box", padding=10)
        router.grid(row=1, column=0, sticky="ew", pady=(0, 8))
        ttk.Label(
            router,
            text=(
                f"PC cible : {local_ip}\n"
                "Protocole : TCP\n"
                f"Port WAN/public : {public_port}\n"
                f"Port destination PC : {public_port}\n\n"
                "Dans NAT / Port Forwarding, redirige le port public vers cette IP. "
                "Réserve cette IP dans le DHCP si possible."
            ),
            justify="left", wraplength=650
        ).pack(anchor="w", fill="x")

        test = ttk.LabelFrame(body, text="3 — Tester depuis Internet", padding=10)
        test.grid(row=2, column=0, sticky="ew", pady=(0, 8))
        ttk.Label(
            test,
            text=(
                "Utilise l'adresse publique affichée par Web Deployer :\n"
                f"http://IP_PUBLIQUE:{public_port}\n\n"
                "Teste idéalement depuis un téléphone en 4G/5G. Si 127.0.0.1 fonctionne "
                "mais pas l'adresse publique, vérifie le pare-feu, le NAT, le port et le CGNAT. "
                "Un test depuis le même Wi-Fi peut aussi être trompeur si le routeur ne supporte pas le NAT loopback."
            ),
            justify="left", wraplength=650
        ).pack(anchor="w", fill="x")

        warning = ttk.Label(
            body,
            text="Conseil sécurité : n'ouvre que le port nécessaire et n'expose pas une application de test non sécurisée sur Internet.",
            wraplength=650, justify="left"
        )
        warning.grid(row=3, column=0, sticky="ew", pady=(0, 6))

        # Barre fixe hors zone défilante : toujours visible.
        action_bar = ttk.Frame(main, padding=(0, 8, 0, 0))
        action_bar.grid(row=3, column=0, sticky="ew")
        action_bar.columnconfigure(0, weight=1)
        ttk.Button(
            action_bar,
            text="J'AI COMPRIS — OUVRIR LA CONFIGURATION",
            command=self._show_config_after_tutorial
        ).grid(row=0, column=1, sticky="e")

    def _show_config_after_tutorial(self):
        self._clear()
        self._build()
        has_config = os.path.exists(CONFIG_FILE)
        self._load_config()
        self._scan_project(apply_suggestions=not has_config)
        threading.Thread(target=self._refresh_public_ip, daemon=True).start()

    def _scan_project(self, apply_suggestions=True):
        if self._services_active or self._deployment_in_progress:
            self.status.set("Arrêtez le serveur avant de relancer le scan.")
            return
        self.status.set("Analyse du projet en cours…")
        selected = self.server_file.get().strip() or None

        def worker():
            try:
                result = scan_project(os.getcwd(), selected)
            except Exception as exc:
                self.root.after(0, lambda error=str(exc): self.status.set(f"Scan impossible : {error}"))
                return

            def apply():
                self.scan_summary.set("\n".join(result.notes))
                if apply_suggestions:
                    if result.server_file:
                        self.server_file.set(result.server_file)
                    self.server_module.set(result.server_module or "")
                    self.server_args.set(shlex.join(result.server_args))
                    self.port.set(result.port)
                    self.public_port.set(result.public_port)
                    self.use_venv.set(result.use_venv)
                    self.host.set("127.0.0.1")
                command = f"python -m {result.server_module}" if result.server_module else "python fichier.py"
                self.command_summary.set(command)
                self.status.set("Analyse terminée. Vérifiez les réglages proposés.")
                self._update_public_url()

            self.root.after(0, apply)

        threading.Thread(target=worker, daemon=True).start()

    def _build(self):
        main = ttk.Frame(self.root, padding=22)
        main.pack(fill="both", expand=True)

        header = ttk.Frame(main)
        header.pack(fill="x", pady=(0, 15))
        ttk.Label(header, text="Version simple", style="Title.TLabel").pack(side="left")
        ttk.Label(header, textvariable=self.public_ip, style="Muted.TLabel").pack(side="right")

        menu = tk.Menu(self.root)
        project_menu = tk.Menu(menu, tearoff=False)
        project_menu.add_command(label="Enregistrer", command=self._save_config)
        project_menu.add_command(label="Mise à jour du kit", command=lambda: show_update_dialog(
            self.root, os.getcwd(), lambda: self._deployment_in_progress or self._services_active
        ))
        project_menu.add_command(label="Quitter", command=self._on_close)
        menu.add_cascade(label="Projet", menu=project_menu)
        tools_menu = tk.Menu(menu, tearoff=False)
        tools_menu.add_command(label="Relancer la détection", command=self._scan_project)
        tools_menu.add_command(label="Vérifier le port public", command=self._check_public_port)
        menu.add_cascade(label="Outils", menu=tools_menu)
        self.root.configure(menu=menu)

        notebook = ttk.Notebook(main)
        notebook.pack(fill="both", expand=True)
        overview = ttk.Frame(notebook, padding=18)
        settings = ttk.Frame(notebook, padding=18)
        logs = ttk.Frame(notebook, padding=18)
        notebook.add(overview, text="Vue d'ensemble")
        notebook.add(settings, text="Réglages")
        notebook.add(logs, text="Journal")

        ttk.Label(overview, text="Configuration proposée", style="Section.TLabel").pack(anchor="w")
        ttk.Label(overview, textvariable=self.scan_summary, wraplength=620, justify="left").pack(anchor="w", pady=(8, 14))
        ttk.Button(overview, text="Relancer le scan", command=self._scan_project).pack(anchor="w")
        ttk.Separator(overview).pack(fill="x", pady=20)
        ttk.Label(overview, text="Accès public", style="Section.TLabel").pack(anchor="w")
        public_link = ttk.Label(overview, textvariable=self.public_url, cursor="hand2", font=("TkDefaultFont", 12, "underline"))
        public_link.pack(anchor="w", pady=(8, 4))
        public_link.bind("<Button-1>", self._open_public_url)
        ttk.Label(overview, text="Vérifiez la configuration du routeur avant un accès depuis Internet.", style="Muted.TLabel").pack(anchor="w")
        ttk.Button(overview, text="Modifier les réglages", command=lambda: notebook.select(settings)).pack(anchor="w", pady=(22, 0))

        application = ttk.LabelFrame(settings, text="Application")
        application.pack(fill="x", pady=(0, 14))
        application.columnconfigure(1, weight=1)
        ttk.Label(application, text="Fichier serveur").grid(row=0, column=0, sticky="w", pady=5)
        ttk.Entry(application, textvariable=self.server_file).grid(row=0, column=1, sticky="ew", padx=10)
        ttk.Button(application, text="Parcourir", command=self._browse).grid(row=0, column=2)
        ttk.Label(application, text="Commande détectée").grid(row=1, column=0, sticky="w", pady=5)
        ttk.Label(application, textvariable=self.command_summary, style="Muted.TLabel", wraplength=430).grid(row=1, column=1, columnspan=2, sticky="w")
        ttk.Label(application, text="Module Python").grid(row=4, column=0, sticky="w", pady=5)
        ttk.Entry(application, textvariable=self.server_module).grid(row=4, column=1, columnspan=2, sticky="ew", padx=10)
        ttk.Label(application, text="Arguments").grid(row=5, column=0, sticky="w", pady=5)
        ttk.Entry(application, textvariable=self.server_args).grid(row=5, column=1, columnspan=2, sticky="ew", padx=10)
        ttk.Label(application, text="Adresse locale").grid(row=2, column=0, sticky="w", pady=5)
        ttk.Entry(application, textvariable=self.host, width=20).grid(row=2, column=1, sticky="w", padx=10)
        ttk.Label(application, text="Port du serveur").grid(row=3, column=0, sticky="w", pady=5)
        ttk.Spinbox(application, from_=1024, to=65535, textvariable=self.port, width=10).grid(row=3, column=1, sticky="w", padx=10)

        publication = ttk.LabelFrame(settings, text="Publication")
        publication.pack(fill="x")
        publication.columnconfigure(1, weight=1)
        ttk.Checkbutton(publication, text="Activer le proxy public", variable=self.proxy_enabled, command=self._update_public_url).grid(row=0, column=0, columnspan=2, sticky="w", pady=5)
        ttk.Label(publication, text="Port public").grid(row=1, column=0, sticky="w", pady=5)
        ttk.Spinbox(publication, from_=1024, to=65535, textvariable=self.public_port, width=10).grid(row=1, column=1, sticky="w", padx=10)
        self.public_port.trace_add("write", self._update_public_url)
        ttk.Checkbutton(publication, text="Créer ou utiliser un environnement virtuel", variable=self.use_venv).grid(row=2, column=0, columnspan=2, sticky="w", pady=5)
        ttk.Label(publication, text="Le serveur reste sur ce PC. L'accès externe dépend de votre réseau.", style="Muted.TLabel").grid(row=3, column=0, columnspan=2, sticky="w", pady=(6, 0))

        log_header = ttk.Frame(logs)
        log_header.pack(fill="x", pady=(0, 8))
        ttk.Label(log_header, text="Journal d'activité", style="Section.TLabel").pack(side="left")
        ttk.Checkbutton(log_header, text="Afficher tous les messages", variable=self.show_classic_logs, command=self._refresh_log_visibility).pack(side="right")
        self.log = tk.Text(logs, height=12, state="disabled", wrap="word", background="#14233a", foreground="#eaf0fb", insertbackground="white", relief="flat", padx=12, pady=10)
        self.log.tag_configure("info", foreground="#cbd7e9")
        self.log.tag_configure("success", foreground="#80e0a4")
        self.log.tag_configure("warning", foreground="#ffce73")
        self.log.tag_configure("error", foreground="#ff8e8e")
        self.log.pack(fill="both", expand=True)

        actions = ttk.Frame(main)
        actions.pack(fill="x", pady=(15, 8))
        ttk.Button(actions, text="Enregistrer", command=self._save_config).pack(side="left")
        ttk.Button(actions, text="Tester", command=self._test).pack(side="left", padx=7)
        self.deploy_button = ttk.Button(actions, text="Démarrer le serveur", command=self._deploy, style="Accent.TButton")
        self.deploy_button.pack(side="right")
        self.stop_button = ttk.Button(actions, text="Arrêter", command=self._stop_deployment, state="disabled")
        self.stop_button.pack(side="right", padx=8)
        ttk.Label(main, textvariable=self.status, style="Muted.TLabel").pack(anchor="w")

    def _check_public_port(self):
        try:
            port = int(self.public_port.get())
        except (ValueError, tk.TclError):
            messagebox.showerror("Port invalide", "Saisissez un port compris entre 1 et 65535.")
            return
        info = check_port(port)
        if not info:
            messagebox.showinfo(
                "Port non référencé",
                f"Le port {port} n'est pas présent dans la base locale.\n\n"
                "Cela ne garantit pas qu'il soit ouvert : vérifiez aussi le pare-feu et le routeur."
            )
            return
        if info["category"] == "browser_unsafe":
            messagebox.showwarning(
                "Port déconseillé",
                f"Le port {port} est connu comme port sensible/bloqué par certains navigateurs.\n\n"
                "Choisissez plutôt 5000, 5555, 8000, 8080, 8888 ou 9000."
            )
        elif info["category"] == "router_reserved":
            messagebox.showwarning(
                "Port réseau réservé",
                f"Le port {port} ({info['name']}) est souvent réservé par des équipements réseau.\n\n"
                "Le filtrage dépend du routeur. Préférez un port Web alternatif si possible."
            )
        else:
            messagebox.showinfo("Port conseillé", f"Le port {port} est référencé comme adapté à un service Web.")

    def _update_public_url(self, *_args):
        if not self.proxy_enabled.get():
            self.public_url.set("Accès local uniquement")
            return
        try:
            port = int(self.public_port.get())
            if not 1 <= port <= 65535:
                raise ValueError
        except (ValueError, tk.TclError):
            self.public_url.set("Port public invalide")
            return

        ip = self._public_ip_value or "IP_PUBLIQUE"
        self.public_url.set(f"http://{ip}:{port}")

    def _open_public_url(self, _event=None):
        url = self.public_url.get()
        if url.startswith("http://") and "IP_PUBLIQUE" not in url and "..." not in url:
            webbrowser.open(url)

    def _refresh_public_ip(self):
        try:
            from web_deploy.network.public_ip import get_public_ip
            ip = get_public_ip()
        except Exception:
            ip = None

        def apply():
            self._public_ip_value = ip
            self.public_ip.set(f"IP publique : {ip}" if ip else "IP publique : indisponible")
            self._update_public_url()

        self.root.after(0, apply)
        self.root.after(300000, self._refresh_public_ip)

    def _browse(self):
        path = filedialog.askopenfilename(
            title="Choisir le fichier Python du serveur",
            filetypes=[("Python", "*.py"), ("Tous les fichiers", "*.*")]
        )
        if path:
            self.server_file.set(os.path.relpath(path, os.getcwd()))
            self.server_module.set("")
            self.server_args.set("")
            self.command_summary.set("python fichier.py")

    def _config_dict(self):
        return {
            "server_file": self.server_file.get().strip(),
            "server_module": self.server_module.get().strip() or None,
            "server_args": shlex.split(self.server_args.get()),
            "host": self.host.get().strip(),
            "port": int(str(self.port.get()).strip()),
            "public_port": int(str(self.public_port.get()).strip()),
            "proxy_enabled": bool(self.proxy_enabled.get()),
            "use_venv": bool(self.use_venv.get()),
            "venv_name": ".venv",
            "project_root": os.getcwd()
        }

    def _save_config(self):
        try:
            cfg = self._config_dict()
            if not cfg["server_file"]:
                raise ValueError("Sélectionne d'abord le fichier Python du serveur.")
            saved = {}
            if os.path.exists(CONFIG_FILE):
                with open(CONFIG_FILE, encoding="utf-8") as f:
                    saved = json.load(f)
            saved.update(cfg)
            with open(CONFIG_FILE, "w", encoding="utf-8") as f:
                json.dump(saved, f, indent=4, ensure_ascii=False)
            self._log(f"[OK] Configuration enregistrée dans {CONFIG_FILE}")
            self.status.set("Configuration enregistrée.")
        except Exception as exc:
            messagebox.showerror("Configuration", str(exc))

    def _load_config(self):
        if not os.path.exists(CONFIG_FILE):
            return
        try:
            with open(CONFIG_FILE, encoding="utf-8") as f:
                cfg = json.load(f)
            self.server_file.set(cfg.get("server_file", ""))
            self.server_module.set(cfg.get("server_module", "") or "")
            args = cfg.get("server_args", [])
            self.server_args.set(shlex.join(args) if isinstance(args, list) else str(args))
            self.command_summary.set(f"python -m {self.server_module.get()}" if self.server_module.get() else "python fichier.py")
            self.host.set(cfg.get("host", "127.0.0.1"))
            self.port.set(cfg.get("port", 5555))
            self.public_port.set(cfg.get("public_port", 8000))
            self.proxy_enabled.set(cfg.get("proxy_enabled", True))
            self.use_venv.set(cfg.get("use_venv", True))
            self._update_public_url()
            self._log(f"[OK] Configuration chargée depuis {CONFIG_FILE}")
        except Exception as exc:
            self._log(f"[ERREUR] Impossible de charger la configuration : {exc}")

    def _make_deployer(self):
        return Deployer(self._config_dict(), self._log)

    def _test(self):
        try:
            deployer = self._make_deployer()
            result = deployer.validate()
            self._log("[OK] " + result)
            self.status.set("Test terminé.")
        except Exception as exc:
            self._log("[ERREUR] " + str(exc))
            messagebox.showerror("Test", str(exc))

    def _deploy(self):
        if self._deployment_in_progress or self._services_active:
            return
        self._save_config()
        try:
            self.deployer = self._make_deployer()
            self._deployment_in_progress = True
            self.deploy_button.configure(state="disabled")
            self.status.set("Déploiement en cours...")
            threading.Thread(target=self._deploy_worker, daemon=True).start()
        except Exception as exc:
            self._deployment_in_progress = False
            self.deploy_button.configure(state="normal")
            messagebox.showerror("Déploiement", str(exc))

    def _deploy_worker(self):
        succeeded = False
        cleanup_succeeded = True
        try:
            self.deployer.deploy()
            succeeded = True
        except Exception as exc:
            self._log("[ERREUR] " + str(exc))
            cleanup_succeeded = self.deployer.stop()
        self._deployment_in_progress = False
        self._services_active = succeeded or not cleanup_succeeded
        if self._closing:
            if succeeded:
                cleanup_succeeded = self.deployer.stop()
            if cleanup_succeeded:
                self.root.after(0, self.root.destroy)
            else:
                self.root.after(0, lambda: self.status.set("Arrêt incomplet. Vérifie le journal."))
            return
        self.root.after(0, lambda: self.status.set("Déploiement terminé." if succeeded else "Échec du déploiement."))
        self.root.after(0, self._update_deployment_buttons)

    def _update_deployment_buttons(self):
        self.deploy_button.configure(state="disabled" if self._services_active or self._deployment_in_progress else "normal")
        self.stop_button.configure(state="normal" if self._services_active else "disabled")

    def _stop_deployment(self):
        if not self._services_active or self._deployment_in_progress:
            return
        self.stop_button.configure(state="disabled")
        threading.Thread(target=self._stop_worker, daemon=True).start()

    def _stop_worker(self):
        stopped = self.deployer.stop()
        self._services_active = not stopped
        if self._closing and stopped:
            self.root.after(0, self.root.destroy)
            return
        self.root.after(0, lambda: self.status.set("Services arrêtés." if stopped else "Arrêt incomplet. Vérifie le journal."))
        self.root.after(0, self._update_deployment_buttons)

    def _on_close(self):
        if self._deployment_in_progress:
            self._closing = True
            return
        if self._services_active:
            self._closing = True
            self._stop_deployment()
            return
        self.root.destroy()

    def _refresh_log_visibility(self):
        """Recharge l'affichage du journal selon le filtre demandé.

        Les lignes sont conservées dans une mémoire interne afin de pouvoir
        afficher/masquer les logs classiques sans perdre les messages utiles.
        """
        if not hasattr(self, "_log_history"):
            return

        def write():
            self.log.configure(state="normal")
            self.log.delete("1.0", "end")
            for text, tag in self._log_history:
                if tag == "info" and not self.show_classic_logs.get():
                    continue
                self.log.insert("end", text + "\n", tag)
            self.log.see("end")
            self.log.configure(state="disabled")

        self.root.after(0, write)

    def _log(self, message):
        text = str(message)
        upper = text.upper()
        if "[ERREUR]" in upper:
            tag = "error"
        elif "[ATTENTION]" in upper or "[WARN]" in upper or "[SOLUTION]" in upper:
            tag = "warning"
        elif "[OK]" in upper or "[SUCCÈS]" in upper:
            tag = "success"
        else:
            tag = "info"

        if not hasattr(self, "_log_history"):
            self._log_history = []
        self._log_history.append((text, tag))
        # Évite une croissance infinie du journal en mémoire.
        if len(self._log_history) > 1000:
            del self._log_history[:-1000]

        def write():
            if tag == "info" and not self.show_classic_logs.get():
                return
            self.log.configure(state="normal")
            self.log.insert("end", text + "\n", tag)
            self.log.see("end")
            self.log.configure(state="disabled")
        self.root.after(0, write)

    def run(self):
        self.root.mainloop()
