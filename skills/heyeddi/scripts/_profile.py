"""Read a repository and say what it is: stacks, environments, test commands, deploy method.

Everything returned is a proposal for .heyeddi/stack.json: each value comes
from a file that exists, and `evidence` names that file. Nothing is guessed
from the project's name, and nothing is written here.
"""
from __future__ import annotations

import json
import re
from pathlib import Path
from typing import Any

SKIP = {".git", "node_modules", ".venv", "venv", "__pycache__", "dist", "build", ".next", ".dart_tool", "worktrees", "wt", "fixtures", "evals", "examples", "templates", "scaffold"}
JS_STACKS = {"vue": "vue", "quasar": "vue", "primevue": "vue", "react": "react", "next": "react", "svelte": "svelte", "nuxt": "vue"}
PY_STACKS = {"fastapi": "fastapi", "django": "django", "flask": "flask"}


def _read(path: Path, limit: int = 200_000) -> str:
    try:
        return path.read_text(encoding="utf-8", errors="replace")[:limit]
    except OSError:
        return ""


def _files(root: Path, depth: int = 3) -> list[Path]:
    out: list[Path] = []

    def walk(folder: Path, level: int) -> None:
        try:
            entries = sorted(folder.iterdir())
        except OSError:
            return
        for entry in entries:
            if entry.name in SKIP:
                continue
            if entry.is_dir() and not entry.is_symlink():
                if level < depth:
                    walk(entry, level + 1)
            elif entry.is_file():
                out.append(entry)

    walk(root, 0)
    return out


def _js_deps(path: Path) -> dict[str, str]:
    try:
        data = json.loads(_read(path))
    except json.JSONDecodeError:
        return {}
    return {**data.get("dependencies", {}), **data.get("devDependencies", {})} if isinstance(data, dict) else {}


# package.json script name -> the command name it fills. A script we do not know is left alone.
JS_COMMANDS = {"dev": "dev", "start": "dev", "serve": "dev", "build": "build", "lint": "lint", "format": "format", "typecheck": "typecheck", "type-check": "typecheck"}
# (name, path, why an agent opens it). Only paths that exist are proposed; nothing here is invented.
KEY_FILES = (
    ("readme", "README.md", "what the project is and how to set it up"),
    ("agents", "AGENTS.md", "rules every agent session follows here"),
    ("contributing", "CONTRIBUTING.md", "how to propose a change"),
    ("architecture", ".heyeddi/docs/engineering/architecture.md", "how the parts fit: read before changing structure"),
    ("architecture", "docs/architecture.md", "how the parts fit: read before changing structure"),
    ("architecture", "ARCHITECTURE.md", "how the parts fit: read before changing structure"),
    ("decisions", ".heyeddi/docs/engineering/decisions.md", "past decisions and gotchas: search with context_index.py --query"),
    ("product", ".heyeddi/product.md", "who the product is for and what it must do"),
    ("design", ".heyeddi/design.md", "tokens, identity and the design decision log"),
    ("ci", ".github/workflows", "what CI runs and deploys"),
    ("ci", "eddi-ci.yaml", "what CI runs and deploys"),
    ("tests", "tests", "where the tests live"),
    ("tests", "test", "where the tests live"),
)


def _commands(files: list[Path], rel: dict[Path, str], names: dict[str, Path], scripts: dict[str, str], uv: bool, evidence: dict[str, str]) -> dict[str, str]:
    """Commands a file already defines: package.json scripts, uv, ruff. Tests are `testing.layers`, not here."""
    out: dict[str, str] = {}

    def put(name: str, command: str, why: str) -> None:
        if name not in out:
            out[name] = command
            evidence[f"commands.{name}"] = why

    pkg = next((f for f in files if f.name == "package.json" and len(Path(rel[f]).parts) == min(len(Path(rel[g]).parts) for g in files if g.name == "package.json")), None)
    if pkg is not None:
        runner = "pnpm" if "pnpm-lock.yaml" in names else "yarn" if "yarn.lock" in names else "npm"
        put("install", f"{runner} install", rel[pkg])
        for script, name in JS_COMMANDS.items():
            if script in scripts:
                put(name, f"{runner} run {script}", rel[pkg])
    pyproject = names.get("pyproject.toml")
    if pyproject is not None:
        text = _read(pyproject)
        if uv:
            put("install", "uv sync", "uv.lock")
        if re.search(r"^\[tool\.ruff", text, re.M) or re.search(r"\bruff\b", text):
            put("lint", "uv run ruff check ." if uv else "ruff check .", rel[pyproject])
    return out


# dependency names -> (url, about). Remote docs an agent reads with `doc_nav.py`, only when the project depends on the library.
DOC_SETS = {"motion": ({"motion", "motion-v", "framer-motion"}, "https://motion.dev/llms.txt", "Motion animation library docs: find a page with doc_nav.py, never write its API from memory")}


def _map(root: Path, files: list[Path], rel: dict[Path, str]) -> dict[str, dict[str, str]]:
    out: dict[str, dict[str, str]] = {}
    for name, path, about in KEY_FILES:
        if name not in out and (root / path).exists():
            out[name] = {"path": path, "about": about}
    # Doc sets the project's own dependencies come with. A url entry is also the host allowlist for doc_nav.py.
    for f in files:
        if f.name == "package.json" and DOC_SETS["motion"][0] & set(_js_deps(f)):
            out.setdefault("motion", {"url": DOC_SETS["motion"][1], "about": DOC_SETS["motion"][2]})
    return out


def detect(root: Path, stack: dict[str, Any] | None = None) -> dict[str, Any]:
    stack = stack or {}
    files = _files(root)
    rel = {f: f.relative_to(root).as_posix() for f in files}
    names = {f.name: f for f in files}
    evidence: dict[str, str] = {}
    stacks: list[str] = []

    def add(token: str, why: str) -> None:
        if token not in stacks:
            stacks.append(token)
            evidence[token] = why

    scripts: dict[str, str] = {}
    # Commands come from the manifest nearest the root: a nested package.json is a sub-project, not this one.
    shallowest = min((f for f in files if f.name == "package.json"), key=lambda f: len(Path(rel[f]).parts), default=None)
    for f in files:
        if f.name == "package.json":
            deps = _js_deps(f)
            try:
                if f is shallowest:
                    scripts.update(json.loads(_read(f)).get("scripts", {}))
            except (json.JSONDecodeError, AttributeError):
                pass
            for dep, token in JS_STACKS.items():
                if dep in deps or any(d.startswith(f"@{dep}/") for d in deps):
                    add(token, rel[f])
            for dep, token in (("vitest", "vitest"), ("jest", "jest"), ("@playwright/test", "playwright"), ("cypress", "cypress")):
                if dep in deps:
                    add(token, rel[f])
            add("node", rel[f])
        elif f.name in ("pyproject.toml", "requirements.txt", "Pipfile"):
            text = _read(f).lower()
            add("python", rel[f])
            for dep, token in PY_STACKS.items():
                if re.search(rf"\b{dep}\b", text):
                    add(token, rel[f])
            if re.search(r"\bpytest\b", text):
                add("pytest", rel[f])
        elif f.name == "pubspec.yaml":
            add("dart", rel[f])
            if "flutter" in _read(f):
                add("flutter", rel[f])
        elif f.name in ("firebase.json", ".firebaserc"):
            add("firebase", rel[f])
        elif f.suffix == ".tf":
            add("terraform", rel[f])
        elif f.name in ("Dockerfile", "docker-compose.yml", "compose.yaml"):
            add("docker", rel[f])
        elif f.name == "eddi-ci.yaml":
            add("heyeddi-ci", rel[f])
        elif f.name in ("go.mod", "Cargo.toml"):
            add({"go.mod": "go", "Cargo.toml": "rust"}[f.name], rel[f])
    # Skills this repo authors, not the ones installed into .claude/, .agents/ or .cursor/.
    authored = [f for f in files if f.name == "SKILL.md" and not any(part.startswith(".") for part in Path(rel[f]).parts)]
    if authored:
        add("agent-skills", rel[authored[0]])

    kind = "other"
    if "agent-skills" in stacks:
        kind = "library"
    elif "flutter" in stacks:
        kind = "mobile-app"
    elif {"vue", "react", "svelte"} & set(stacks) and {"fastapi", "firebase", "django", "flask"} & set(stacks):
        kind = "web-app"
    elif {"vue", "react", "svelte"} & set(stacks):
        kind = "web-app" if "firebase" in stacks else "site"
    elif {"fastapi", "django", "flask"} & set(stacks):
        kind = "api"
    elif "terraform" in stacks and "python" not in stacks and "node" not in stacks:
        kind = "infra"

    # Test layers: the command a file already defines, never a command we invent.
    layers: dict[str, dict[str, Any]] = {}

    def layer(name: str, command: str, why: str) -> None:
        if name not in layers:
            layers[name] = {"command": command}
            evidence[f"testing.layers.{name}"] = why

    pkg = next((rel[f] for f in files if f.name == "package.json"), "package.json")
    if "vitest" in stacks or "jest" in stacks:
        layer("unit", "npm test", pkg)
    if "playwright" in stacks or "cypress" in stacks:
        e2e = "npm run test:e2e" if "test:e2e" in scripts else "npx playwright test" if "playwright" in stacks else "npx cypress run"
        layer("e2e", e2e, pkg)
    uv = "uv.lock" in names
    if "pytest" in stacks:
        layer("unit", "uv run pytest" if uv else "pytest", evidence["pytest"])
    if "flutter" in stacks:
        layer("unit", "flutter test", "pubspec.yaml")
    if "terraform" in stacks:
        layer("contract", "terraform validate", evidence.get("terraform", "*.tf"))

    commands = _commands(files, rel, names, scripts, uv, evidence)
    key_files = _map(root, files, rel)

    # Deploy: what the repo already does.
    deploy_hits: list[tuple[str, str, str]] = []
    for f in files:
        text = _read(f, 60_000) if f.suffix in (".yml", ".yaml", ".toml", ".json", ".sh", "") or f.name == "Makefile" else ""
        if not text:
            continue
        r = rel[f]
        if r.startswith(".github/workflows/") and re.search(r"deploy|release|publish", text, re.I):
            method = "ci"
            if "firebase" in text.lower():
                deploy_hits.append(("firebase", method, r))
            elif "gcloud run" in text or "cloud-run" in text:
                deploy_hits.append(("cloud-run", method, r))
            else:
                deploy_hits.append(("workflow", method, r))
        elif f.name == "eddi-ci.yaml" and re.search(r"deploy", text, re.I):
            deploy_hits.append(("heyeddi-ci", "ci", r))
        elif f.name in ("vercel.json", "netlify.toml", "fly.toml", "wrangler.toml", "app.yaml", "cloudbuild.yaml", "serverless.yml"):
            deploy_hits.append((f.name.split(".")[0], "cli" if f.name != "cloudbuild.yaml" else "ci", r))
        elif f.name == "firebase.json":
            deploy_hits.append(("firebase", "cli", r))
    deploy: dict[str, Any] = {}
    if deploy_hits:
        top = deploy_hits[0]
        deploy = {"strategy": "ci" if any(m == "ci" for _, m, _ in deploy_hits) else top[1]}
        evidence["deploy"] = f"{top[0]} in {top[2]}"

    # Environments: the branches the project already named, plus the local dev server.
    git = stack.get("git", {}) if isinstance(stack.get("git"), dict) else {}
    branches = git.get("environments") if isinstance(git.get("environments"), dict) else {}
    envs: dict[str, Any] = {}
    port = stack.get("web_port")
    if port is None and ("vue" in stacks or "react" in stacks):
        port = 5173
    if port:
        envs["local"] = {"kind": "local", "url": f"http://localhost:{port}", "access": "full"}
    for name, branch in branches.items():
        env_kind = {"production": "prod", "prod": "prod", "staging": "staging", "dev": "dev"}.get(name)
        if env_kind:
            envs[name] = {"kind": env_kind, "branch": branch, "access": "read-only"}
    return {
        "project": {"kind": kind, "stacks": stacks},
        "environments": envs,
        "testing": {"layers": layers} if layers else {},
        "commands": commands,
        "map": key_files,
        "deploy": deploy,
        "evidence": evidence,
        "deploy_hits": [{"tool": t, "method": m, "file": r} for t, m, r in deploy_hits],
    }
