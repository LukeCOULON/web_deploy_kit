"""Mise à jour des fichiers du kit depuis un commit GitHub déterminé."""

import hashlib
import io
import json
import os
import tempfile
import zipfile
from dataclasses import dataclass
from datetime import datetime
from pathlib import Path, PurePosixPath
from urllib.request import Request, urlopen

REPOSITORY = "LukeCOULON/web_deploy_kit"
API_URL = f"https://api.github.com/repos/{REPOSITORY}/commits/main"
ARCHIVE_URL = f"https://codeload.github.com/{REPOSITORY}/zip/"
MAX_ARCHIVE_BYTES = 30 * 1024 * 1024
MAX_FILE_BYTES = 8 * 1024 * 1024
MANAGED_ROOT_FILES = {"deploy.py", "README.md"}


@dataclass(frozen=True)
class UpdatePlan:
    commit: str
    files: dict[str, bytes]
    changed: tuple[str, ...]
    project_root: Path
    local_hashes: dict[str, bytes | None]


def _read_url(url):
    request = Request(url, headers={
        "User-Agent": "Web-Deployer-Kit",
        "Accept": "application/vnd.github+json",
    })
    with urlopen(request, timeout=20) as response:
        content = response.read(MAX_ARCHIVE_BYTES + 1)
    if len(content) > MAX_ARCHIVE_BYTES:
        raise ValueError("L'archive GitHub dépasse la taille autorisée.")
    return content


def check_for_update(project_root):
    root = Path(project_root).resolve()
    if not (root / "web_deploy" / "__init__.py").is_file():
        raise ValueError("Le dossier web_deploy/ est introuvable à la racine du projet.")

    metadata = json.loads(_read_url(API_URL))
    commit = metadata["sha"]
    if len(commit) != 40 or any(char not in "0123456789abcdef" for char in commit):
        raise ValueError("Identifiant du commit GitHub invalide.")
    archive = _read_url(ARCHIVE_URL + commit)
    files = {}
    total_size = 0
    with zipfile.ZipFile(io.BytesIO(archive)) as source:
        for item in source.infolist():
            path = PurePosixPath(item.filename)
            parts = path.parts
            if item.is_dir() or len(parts) < 2:
                continue
            relative = PurePosixPath(*parts[1:])
            if ".." in relative.parts or relative.is_absolute():
                raise ValueError("Chemin dangereux dans l'archive GitHub.")
            if relative.as_posix() not in MANAGED_ROOT_FILES and relative.parts[0] != "web_deploy":
                continue
            if any(part in {"__pycache__", ".git", ".venv"} for part in relative.parts):
                continue
            if relative.suffix in {".pyc", ".pyo"} or relative.name == "web_deploy_config.json":
                continue
            if item.file_size > MAX_FILE_BYTES:
                raise ValueError(f"Fichier trop volumineux dans l'archive : {relative}")
            total_size += item.file_size
            if total_size > MAX_ARCHIVE_BYTES:
                raise ValueError("Le contenu de l'archive dépasse la taille autorisée.")
            if item.external_attr >> 16 & 0o170000 == 0o120000:
                raise ValueError(f"Lien symbolique refusé dans l'archive : {relative}")
            if relative.as_posix() in files:
                raise ValueError(f"Fichier en double dans l'archive : {relative}")
            files[relative.as_posix()] = source.read(item)

    if "deploy.py" not in files or "web_deploy/__init__.py" not in files:
        raise ValueError("L'archive GitHub ne contient pas les fichiers attendus du kit.")
    if "web_deploy/core/updater.py" not in files or "web_deploy/ui/update_dialog.py" not in files:
        raise ValueError(
            "La version publiée sur GitHub est antérieure au module de mise à jour. "
            "Publiez d'abord la nouvelle version du kit sur le dépôt."
        )
    local_hashes = {}
    changed = []
    for name, content in files.items():
        target = root / name
        if target.is_symlink() or not target.resolve().is_relative_to(root):
            raise ValueError(f"Chemin local non autorisé : {name}")
        local_hash = hashlib.sha256(target.read_bytes()).digest() if target.is_file() else None
        if local_hash != hashlib.sha256(content).digest():
            changed.append(name)
            local_hashes[name] = local_hash
    return UpdatePlan(commit, files, tuple(sorted(changed)), root, local_hashes)


def apply_update(plan):
    """Installe les fichiers modifiés et restaure les originaux si une écriture échoue."""
    if not plan.changed:
        return None
    root = plan.project_root.resolve()
    backup_dir = Path.home() / ".web_deploy_kit" / "backups"
    backup_dir.mkdir(parents=True, exist_ok=True, mode=0o700)
    if os.name != "nt":
        os.chmod(backup_dir, 0o700)
    stamp = datetime.now().strftime("%Y%m%d-%H%M%S-%f")
    backup = backup_dir / f"web-deployer-{stamp}.zip"
    originals = {}
    for name in plan.changed:
        target = root / name
        if target.is_symlink() or not target.resolve().is_relative_to(root):
            raise ValueError(f"Chemin local non autorisé : {name}")
        originals[name] = target.read_bytes() if target.exists() else None
        current_hash = hashlib.sha256(originals[name]).digest() if originals[name] is not None else None
        if current_hash != plan.local_hashes[name]:
            raise RuntimeError(f"Le fichier {name} a changé depuis la vérification. Relancez-la.")

    with zipfile.ZipFile(backup, "w", compression=zipfile.ZIP_DEFLATED) as archive:
        for name, content in originals.items():
            if content is not None:
                archive.writestr(name, content)
        archive.writestr("update-info.json", json.dumps({"commit": plan.commit, "created": [name for name, value in originals.items() if value is None]}))
    if os.name != "nt":
        os.chmod(backup, 0o600)

    written = []
    try:
        for name in plan.changed:
            target = root / name
            target.parent.mkdir(parents=True, exist_ok=True)
            with tempfile.NamedTemporaryFile(dir=target.parent, delete=False) as temporary:
                temporary.write(plan.files[name])
                temporary_name = temporary.name
            try:
                os.replace(temporary_name, target)
            finally:
                if os.path.exists(temporary_name):
                    os.unlink(temporary_name)
            written.append(name)
    except Exception:
        for name in reversed(written):
            target = root / name
            original = originals[name]
            if original is None:
                target.unlink(missing_ok=True)
            else:
                with tempfile.NamedTemporaryFile(dir=target.parent, delete=False) as temporary:
                    temporary.write(original)
                    temporary_name = temporary.name
                os.replace(temporary_name, target)
        raise
    return backup
