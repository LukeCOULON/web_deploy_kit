"""Suggestions locales pour le mode simple, sans lancer le projet."""

import socket
from dataclasses import dataclass
from pathlib import Path

from web_deploy.core.server_detector import detect_server


@dataclass(frozen=True)
class SuggestedConfig:
    server_file: str | None
    framework: str
    server_module: str | None
    server_args: tuple[str, ...]
    port: int
    public_port: int
    use_venv: bool
    notes: tuple[str, ...]


def _available_port(preferred, excluded=()):
    candidates = [preferred, 5555, 8000, 8080, 8888, 9000]
    candidates.extend(range(10000, 10100))
    for port in candidates:
        if port in excluded or port is None:
            continue
        with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as listener:
            try:
                listener.bind(("0.0.0.0", int(port)))
            except OSError:
                continue
        return int(port)
    raise RuntimeError("Aucun port disponible trouvé entre 10000 et 10099.")


def scan_project(project_root, selected_file=None):
    root = Path(project_root).resolve()
    detection = detect_server(root, selected_file)
    server_port = _available_port(detection.port or 5555)
    public_port = _available_port(8000, {server_port})
    use_venv = any((root / name).exists() for name in (
        ".venv", "requirements.txt", "pyproject.toml", "setup.py"
    ))
    notes = []
    if detection.server_file:
        notes.append(f"{detection.framework.capitalize()} détecté dans {detection.server_file}")
    else:
        notes.append("Fichier de démarrage à sélectionner manuellement")
    notes.append(f"Ports proposés : serveur {server_port}, accès public {public_port}")
    notes.append("Environnement virtuel conseillé" if use_venv else "Aucune dépendance déclarée détectée")
    return SuggestedConfig(
        server_file=detection.server_file,
        framework=detection.framework,
        server_module=detection.server_module,
        server_args=detection.server_args,
        port=server_port,
        public_port=public_port,
        use_venv=use_venv,
        notes=tuple(notes),
    )
