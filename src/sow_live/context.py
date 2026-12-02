"""Gather pre-call context: whatever is in sol/, or what the SA types."""

from __future__ import annotations

import shutil
import subprocess
import sys
from pathlib import Path


TEXT_EXT = {".md", ".txt", ".csv", ".json", ".yaml", ".yml", ".eml", ".html", ".vtt", ".srt"}
MAX_CHARS_PER_FILE = 15_000
MAX_TOTAL = 60_000


def _read(path: Path) -> str | None:
    ext = path.suffix.lower()
    try:
        if ext in TEXT_EXT:
            return path.read_text(errors="ignore")
        if ext == ".docx":
            from docx import Document  # python-docx is already a framework dependency
            d = Document(str(path))
            parts = [p.text for p in d.paragraphs if p.text.strip()]
            for t in d.tables:
                for row in t.rows:
                    parts.append(" | ".join(c.text.strip() for c in row.cells))
            return "\n".join(parts)
        if ext == ".pdf" and shutil.which("pdftotext"):
            return subprocess.run(["pdftotext", "-layout", str(path), "-"], capture_output=True,
                                  text=True, timeout=60).stdout
    except Exception as e:  # unreadable file: note it, keep going
        return f"(could not read: {e})"
    return None


def from_sol(root: Path) -> tuple[str, list[str], list[str]]:
    """Returns (context text, files used, files skipped)."""
    used, skipped, chunks, total = [], [], [], 0
    if not root.exists():
        return "", used, skipped
    for p in sorted(root.rglob("*")):
        if not p.is_file() or p.name.startswith(".") or (p.parent == root and p.name == "README.md"):
            continue
        text = _read(p)
        rel = str(p.relative_to(root.parent))
        if not text or not text.strip():
            skipped.append(rel)
            continue
        text = text.strip()[:MAX_CHARS_PER_FILE]
        if total + len(text) > MAX_TOTAL:
            skipped.append(f"{rel} (context limit)")
            continue
        chunks.append(f"### {rel}\n{text}")
        used.append(rel)
        total += len(text)
    return "\n\n".join(chunks), used, skipped


def prompt_typed() -> str:
    print("\nNo usable notes in sol/. Type or paste what you know about the use case so far.")
    print("Finish with an empty line followed by Ctrl-D (or just Ctrl-D to start with no context).\n")
    try:
        return sys.stdin.read().strip()
    except KeyboardInterrupt:
        return ""


# ------------------------------------------------------------------ importing existing material into sol/
MAX_IMPORT_BYTES = 500 * 1024 * 1024
SKIP_NAMES = {".DS_Store", ".git", "node_modules", "__pycache__", ".venv"}


def parse_paths(raw: str) -> list[Path]:
    """Paths typed, pasted or dragged into the terminal.

    Handles quotes, backslash-escaped spaces (Finder drag-and-drop), ~ and several
    paths on one line. Returns only paths that exist."""
    import shlex

    raw = raw.strip()
    if not raw:
        return []
    candidates: list[str] = []
    whole = Path(raw.strip("'\"")).expanduser()
    if whole.exists():
        candidates = [str(whole)]
    else:
        try:
            candidates = shlex.split(raw)
        except ValueError:
            candidates = raw.split()
    out = []
    for c in candidates:
        p = Path(c).expanduser()
        if p.exists():
            out.append(p.resolve())
    return out


def _size(p: Path) -> int:
    if p.is_file():
        return p.stat().st_size
    return sum(f.stat().st_size for f in p.rglob("*") if f.is_file() and not (set(f.parts) & SKIP_NAMES))


def import_into_sol(paths: list[Path], sol: Path) -> tuple[list[str], list[str]]:
    """Copy files/folders into sol/. Returns (imported names, skipped with reason)."""
    imported, skipped = [], []
    sol.mkdir(parents=True, exist_ok=True)
    for p in paths:
        try:
            if sol.resolve() in (p, *p.parents) or p in sol.resolve().parents:
                skipped.append(f"{p.name} (is or contains this engagement's sol/)")
                continue
            size = _size(p)
            if size > MAX_IMPORT_BYTES:
                skipped.append(f"{p.name} ({size >> 20} MB, over the 500 MB limit; copy what you need by hand)")
                continue
            dest = sol / p.name
            n = 2
            while dest.exists():
                dest = sol / f"{p.stem}-{n}{p.suffix}"
                n += 1
            if p.is_dir():
                shutil.copytree(p, dest, ignore=shutil.ignore_patterns(*SKIP_NAMES))
            else:
                shutil.copy2(p, dest)
            imported.append(dest.name)
        except OSError as e:
            skipped.append(f"{p.name} ({e.strerror or e})")
    return imported, skipped
