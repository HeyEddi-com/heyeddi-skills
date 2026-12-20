# Skill scripts

`images.py` runs from any directory and needs `heyeddi-video` installed next to this skill.

- `setup`: fonts and three.js into the tool cache.
- `kinds`: kinds, parameters, palettes, fonts.
- `plan make|custom`: token estimate; exit 3 means tell the user first. `--ink` counts a draft and an ink pass (two drawings, five looks).
- `make <kind> -o out.png`: render a named kind, then check size, not-flat, alpha.
- `new` / `shot`: hand-written project and its render.
- `verify <file>.png`: size, bytes, flatness, alpha.
