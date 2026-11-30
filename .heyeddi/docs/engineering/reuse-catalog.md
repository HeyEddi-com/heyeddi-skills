# Reuse catalog

**Last updated:** 2026-11-06

**DRY rule:** search this file before creating a new component, composable, or helper.

| Name | Path | Use when |
|------|------|----------|
| *(empty: agent fills after audit)* | | |

## Patterns to prefer

- Shared UI: `src/components/ui/` before new PrimeVue wrappers
- API access: one composable per domain (`useUsers`, `useTasks`)
- Layout: `AppShell`, `AppSidebar`, `AppTopBar`: do not duplicate shell markup per route

## Anti-patterns

- Copy-pasting a Card+form block across views → extract wrapper
- Second `api.ts` fetch helper → extend existing composable
