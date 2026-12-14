"""HeyEddi `.heyeddi/` path helpers: engineering docs live under `.heyeddi/docs/`."""
from __future__ import annotations

from pathlib import Path


def heyeddi_dir(root: Path) -> Path:
    return root / ".heyeddi"


def skill_docs_dir(root: Path) -> Path:
    return heyeddi_dir(root) / "docs"


def engineering_docs_dir(root: Path) -> Path:
    return skill_docs_dir(root) / "engineering"


def audits_dir(root: Path) -> Path:
    return heyeddi_dir(root) / "audits"


def product_md(root: Path) -> Path | None:
    for rel in (".heyeddi/product.md", ".heyeddi/PRODUCT.md", "PRODUCT.md"):
        p = root / rel
        if p.is_file():
            return p
    return None


def architecture_findings(root: Path) -> list[dict]:
    """The architecture note is whatever `map.architecture` in stack.json points to: no template is written for it.

    A missing entry is advice (a new project has nothing to describe yet); an entry that points at nothing or at an empty file is an error."""
    import _skill_settings as settings

    stack, _err = settings._read(settings.find_stack(root))  # noqa: SLF001: the shared reader every skill uses
    row = (stack.get("map") or {}).get("architecture")
    if not isinstance(row, dict) or not row.get("path"):
        return [{
            "principle": "Documentation", "severity": "warn", "file": ".heyeddi/stack.json",
            "message": "No map.architecture: write how the parts fit from the real code, then add "
                       '{"map": {"architecture": {"path": "...", "about": "..."}}} to stack.json',
        }]
    target = root / row["path"]
    if not target.is_file() or target.stat().st_size == 0:
        return [{
            "principle": "Documentation", "severity": "error", "file": row["path"],
            "message": "map.architecture points at a missing or empty file: write it from the real code or remove the entry",
        }]
    return []
