---
name: flutter-patterns
description: "Provides FastAPI Dio and Firebase client patterns for Flutter: repositories, Riverpod providers, auth. Context-first skill; use when writing or reviewing Dart data layers for HeyEddi Flutter apps."
version: 1.0.4
product-version: 3.36.1
author: HeyEddi-com
paths:
  - "lib/**"
  - "pubspec.yaml"
---

# Flutter Patterns

**Script paths:** `<skills>` in a command is the folder that holds this skill's folder (the parent of the folder with this `SKILL.md`). It differs between a project install and a home-folder install, so use the real path of the copy you loaded.

## When to use

- Writing auth, API, or Firestore repositories
- Choosing FastAPI JWT vs Firebase client patterns
- Reviewing provider error handling and token refresh

## Instructions

0. Write the failing test first per `@heyeddi` `reference/testing.md` (unit for repositories and providers, widget test for screens).
1. Read `context/fastapi-dio.md` for REST + JWT projects.
2. Read `context/firebase-client.md` for Firebase/Firestore projects.
3. Read `context/riverpod.md` for provider conventions.
4. Optional: `python <skills>/flutter-patterns/scripts/validate_provider.py --project-root . --path lib/providers/users_provider.dart`

## Notes

- Prefer context docs over improvising interceptors or security rules.
- Widgets stay thin; repositories + providers own I/O.
