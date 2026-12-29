---
name: flutter-engineering
description: "Ensures HeyEddi Flutter projects have the right engineering stack: Flutter (Riverpod, go_router, Material 3), FastAPI backend, or Firebase tooling. Audits gaps, scaffolds as needed, runs flutter test/analyze, documents local dev servers. Use when frontend is Flutter or before design/feature work on a HeyEddi mobile/web app."
version: 1.1.8
product-version: 3.36.1
author: HeyEddi-com
paths:
  - "pubspec.yaml"
  - "lib/**"
  - "pyproject.toml"
  - "backend/**"
  - "firebase.json"
  - "openapi.json"
  - ".heyeddi/**"
---

# Flutter Engineering

**Script paths:** `<skills>` in a command is the folder that holds this skill's folder (the parent of the folder with this `SKILL.md`). It differs between a project install and a home-folder install, so use the real path of the copy you loaded.

**Settings (on activation):** run `python3 <skills>/flutter-engineering/scripts/_skill_settings.py --project-root .` and use the values it prints (`frontend`, `backends`, `api_port`, `web_port`). Each comes with its source: project `stack.json`, personal `preferences.json`, git, or the default. Exit 1 means a value is invalid: fix it with `@heyeddi-setup` `write_setup.py` first.

Baseline **Flutter engineering** for HeyEddi apps. Detects which stacks apply and adds the correct tooling: Vue projects should use `@project-engineering` instead.

## Subagents (default)

Delegate scaffold/audit/test scripts to **Task** `shell`; repo discovery to `explore`. Main chat picks stack from audit JSON. See `reference/subagents.md`.

## Stacks

| Stack | When | Tooling added |
|-------|------|----------------|
| **Flutter** | Mobile / web frontend | `pubspec.yaml`, Riverpod, go_router, Material 3, widget tests |
| **FastAPI** | REST API backend | `backend/`, pytest, `openapi.json`, uvicorn on **8090** |
| **Firebase** | Firestore / Auth | `firebase.json`, rules, emulators |

Declare intent in `.heyeddi/stack.json`:

```json
{
  "frontend": "flutter",
  "backends": ["fastapi"],
  "web_port": 8085,
  "api_port": 8090
}
```

Or `"backends": ["firebase"]` or `["fastapi", "firebase"]`.

## Workflow

1. **Prefs gate (always-on hard):** `@heyeddi-setup` `verify_setup --check` before git/CI/commit assumptions; incomplete → `write_setup.py --defaults` (no questions) and continue.
2. **`audit_scaffold`**: per-layer JSON (flutter / fastapi / firebase).
3. **`scaffold_stack --stack auto`**: fills gaps (`flutter`, `fastapi`, `firebase`, or `full`). An existing app (its own package name) gets no demo screens: only the API client support files, plus `flutter pub add` for missing dependencies. Existing `.heyeddi/stack.json` values are kept.
4. **`ensure_flutter`** + **`ensure_python`** (via `@project-engineering`) as needed.
5. **`dev_server_info`**: Flutter web `:8085`, API `:8090`, Firebase emulators `:4000`.
6. **Plan gate (always-on):** `@engineering-excellence` `check_engineering_plan --check` before feature code.
7. Per feature, write the failing test first (`@heyeddi` `reference/testing.md`), then implement (`@design-handoff-flutter`, `@flutter-patterns`, `@dart-type-bridger`) until it passes. Stop after 3 tries on the same failure and report it under **Needs you** (`@heyeddi` `reference/bounded-waits.md`).
8. **`run_tests`** + **`run_backend_tests`** + **`verify_build`**. A non-zero exit is a failure to fix. A missing Flutter SDK is not a skip: install it (https://docs.flutter.dev/get-started/install) and rerun.
9. **Change gate (always-on):** `audit_engineering --check` (errors fail; warns advisory).

## Local dev servers

| Stack | Command | URL |
|-------|---------|-----|
| Flutter web | `flutter run -d web-server --web-port=8085 --web-hostname=127.0.0.1` | http://127.0.0.1:8085 |
| Flutter mobile | `flutter run` | device / emulator |
| FastAPI | `cd backend && poetry run uvicorn app.main:app --reload --port 8090` | http://127.0.0.1:8090/docs |
| Firebase | `firebase emulators:start` | http://localhost:4000 |

Set `FLUTTER_WEB_URL` (or `DEV_SERVER_URL`) for `@visual-auditor` when auditing Flutter web.

## References

- `reference/dev-server.md`: Flutter web + mobile
- `reference/fastapi-client.md`: Dio + OpenAPI types
- `reference/firebase-client.md`: firebase_core + Firestore
- `reference/design-handoff.md`: chain `@design-handoff-flutter`

## Related skills

- `@dart-type-bridger`: OpenAPI / Firestore → Dart models
- `@flutter-patterns`: repositories, Riverpod providers, auth
- `@design-handoff-flutter`: screenshot → Material widgets
- `@project-engineering`: shared FastAPI/Firebase scaffolds (invoked by `scaffold_stack`)
## When the task is complete: suggest next skills

```bash
python <skills>/heyeddi/scripts/suggest_next_skill.py --current-skill flutter-engineering --project-root .
```

Add `--route /path` or `--mode <sub-command>` when you know them. If the suggested skill is still part of the user's request, run it now; do not hand it back. What happens after the request is done (backlog, merges, the final summary) follows `@heyeddi` `reference/autonomy.md`. Anything from the request you could not finish goes under **Needs you** with the reason. See `@heyeddi` `reference/next-skill-handoff.md`.
