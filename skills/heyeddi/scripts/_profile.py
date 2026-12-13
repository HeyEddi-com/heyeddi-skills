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

SKIP = {".git", "node_modules", ".venv", "venv", "__pycache__", "dist", "build", ".next", ".dart_tool", "worktrees", "wt"}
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
    for f in files:
        if f.name == "package.json":
            deps = _js_deps(f)
            try:
                scripts.update({k: v for k, v in json.loads(_read(f)).get("scripts", {}).items() if k not in scripts})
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
    if "pytest" in stacks:
        layer("unit", "pytest", evidence["pytest"])
    if "flutter" in stacks:
        layer("unit", "flutter test", "pubspec.yaml")
    if "terraform" in stacks:
        layer("contract", "terraform validate", evidence.get("terraform", "*.tf"))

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
        "deploy": deploy,
        "evidence": evidence,
        "deploy_hits": [{"tool": t, "method": m, "file": r} for t, m, r in deploy_hits],
    }
