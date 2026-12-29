# Subagents: engineering-excellence

| Phase | Subagent | Script |
|-------|----------|--------|
| Write budget | `shell` | `init_engineering_docs.py` |
| Audit | `shell` | `audit_engineering.py --check` |
| ADR | main chat + `append_decision.py` | short write |

Main chat reads audit JSON, updates the architecture note (`map.architecture`), delegates re-audit to `shell`.
