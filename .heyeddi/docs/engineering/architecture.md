# Architecture

**Last updated:** 2026-11-06

How this system works: modules, data flow, and boundaries. Update when structure changes.

## Stack

Read `.heyeddi/stack.json` and summarize here after `@project-engineering` scaffold.

## Module map

| Layer | Location | Responsibility |
|-------|----------|----------------|
| Views / pages | `src/views/` | Route UI only: no business rules |
| Components | `src/components/` | Reusable UI; layout vs feature |
| Composables | `src/composables/` | Client state + API calls |
| Services / API | `src/services/` or `backend/` | Business logic, persistence |
| Router | `src/router/` | Paths only: thin |

## Data flow

1. User action in view
2. Composable or service call
3. API / store
4. Reactive UI update

## Boundaries (SOLID)

- **Single responsibility:** one reason to change per file
- **Open/closed:** extend via composables/wrappers, not forks
- **Dependency direction:** views → composables → services: not the reverse

## What not to build

See `reuse-catalog.md` before adding new abstractions.
