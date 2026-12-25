---
name: dart-type-bridger
description: Syncs a local FastAPI OpenAPI file to Dart model stubs and reads Firestore schema hints for Flutter projects. Use when writing Flutter repositories against FastAPI or Firebase backends.
version: 1.1.7
product-version: 3.36.1
author: HeyEddi-com
paths:
  - "lib/models/**"
  - "lib/repositories/**"
  - "openapi.json"
---

# Dart Type Bridger

**Script paths:** `<skills>` in a command is the folder that holds this skill's folder (the parent of the folder with this `SKILL.md`). It differs between a project install and a home-folder install, so use the real path of the copy you loaded.

**Settings (on activation):** run `python3 <skills>/dart-type-bridger/scripts/_skill_settings.py --project-root .` and use the values it prints (`api_port`). Each comes with its source: project `stack.json`, personal `preferences.json`, git, or the default. Exit 1 means a value is invalid: fix it with `@heyeddi-setup` `write_setup.py` first.

## When to use

- Flutter agent needs accurate API payload shapes
- Local `openapi.json` (or another OpenAPI file under the project root)
- Firestore rules or schema file exists for Firebase projects

## Instructions

1. **Ensure a local OpenAPI file** at `openapi.json`. Prefer the scaffolded file. If the API is running and the file is missing/stale, export to disk first (do **not** pass a URL into this skill):

   ```bash
   curl -fsS http://127.0.0.1:8090/openapi.json -o openapi.json
   ```

2. FastAPI models: `python <skills>/dart-type-bridger/scripts/sync_openapi.py --project-root .`: writes `lib/models/api_models.dart` from local `openapi.json` only (optional `--openapi path/rel.json`).

3. Firebase: `python <skills>/dart-type-bridger/scripts/fetch_firestore_schema.py --project-root .`

4. Import generated models in repositories: never guess field names. Each run overwrites `lib/models/api_models.dart`, so put extensions in another file. Enums arrive as their value type. The script exits 1 on a missing or invalid file: fix the input and rerun.
