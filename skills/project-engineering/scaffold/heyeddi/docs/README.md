# Skill-generated documents live here.

**Date:** 2026-08-09

## Durable vs ephemeral

| Kind | Examples | Commit? |
|------|----------|---------|
| **Durable product docs** | `product.md`, `.heyeddi/docs/product/**`, design briefs you keep | Yes, when they are real project docs |
| **Per-PR scratch** | `pr-<N>-context.json`, `pr-<N>-review.md`, `pr-<N>-ci-*` | **Never here**: skills write it to the system temp folder; GitHub is SSOT. Delete old `pr-<N>-*` files you find in this folder |

Dated gate reports (`engineering-audit-*.md`, `cost-estimate-*.md`) are ephemeral too: agents must **not** `git add` them.
