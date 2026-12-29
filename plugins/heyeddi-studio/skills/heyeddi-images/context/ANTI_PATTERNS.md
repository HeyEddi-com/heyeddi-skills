# Anti-patterns

- NEVER hand-write a long one-off picture before running `images.py plan` and telling the user the estimate.
- NEVER decide the cost question by matching words in the request. Measure sizes.
- NEVER put an invented number, quote, or logo on an image as if it were real.
- NEVER say an image is done from a passing check alone: open the PNG.
- NEVER promise a photograph, a likeness, or a painting from code.
- NEVER load fonts or libraries from a CDN, call an image model, or upload anything unless the user asked and was told it leaves the machine.
- NEVER ship AI prose slop on an image or in the report: plain words, no em dashes, no hype.
- NEVER pick type sizes or spacing by eye in a named kind: use the phi steps (`--s0` to `--s5`) and say when a fitted headline breaks them.
- NEVER pick text colours by feel: generated palettes fix lightness per role, and the lint measures the pixels.
- NEVER call a layout finished because the lint is quiet: it checks defects, not taste.
