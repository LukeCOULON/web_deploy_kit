"""Couleurs et composants communs aux interfaces Tk."""

from tkinter import ttk

BACKGROUND = "#f4f7fb"
SURFACE = "#ffffff"
INK = "#17263d"
MUTED = "#607087"
ACCENT = "#2463d3"


def apply_theme(root):
    root.configure(background=BACKGROUND)
    style = ttk.Style(root)
    style.theme_use("clam")
    style.configure("TFrame", background=BACKGROUND)
    style.configure("Surface.TFrame", background=SURFACE)
    style.configure("TLabel", background=BACKGROUND, foreground=INK, font=("TkDefaultFont", 10))
    style.configure("Surface.TLabel", background=SURFACE, foreground=INK)
    style.configure("Muted.TLabel", foreground=MUTED)
    style.configure("Title.TLabel", font=("TkDefaultFont", 23, "bold"), foreground=INK)
    style.configure("Section.TLabel", font=("TkDefaultFont", 13, "bold"), foreground=INK)
    style.configure("TButton", padding=(13, 9), font=("TkDefaultFont", 10))
    style.configure("Accent.TButton", padding=(16, 10), background=ACCENT, foreground="white", font=("TkDefaultFont", 10, "bold"))
    style.map("Accent.TButton", background=[("active", "#1c51ae"), ("disabled", "#a9b8d2")])
    style.configure("TEntry", padding=(7, 5))
    style.configure("TSpinbox", padding=(5, 5))
    style.configure("TLabelframe", background=BACKGROUND, padding=12)
    style.configure("TLabelframe.Label", background=BACKGROUND, foreground=INK, font=("TkDefaultFont", 11, "bold"))
    style.configure("TCheckbutton", background=BACKGROUND, foreground=INK)
    style.configure("TNotebook", background=BACKGROUND, borderwidth=0)
    style.configure("TNotebook.Tab", padding=(16, 10), font=("TkDefaultFont", 10, "bold"))
    style.map("TNotebook.Tab", background=[("selected", SURFACE)], foreground=[("selected", ACCENT)])
    return style
