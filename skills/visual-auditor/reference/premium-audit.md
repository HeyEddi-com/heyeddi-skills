# Finish check: `audit_premium.py`

Run it on every design HTML and every built route, after contrast passes.

```bash
python3 <skills>/visual-auditor/scripts/audit_premium.py --route / --mode persuade --check
python3 <skills>/visual-auditor/scripts/audit_premium.py --mode operate --fixture .heyeddi/designs/<feature>/hifi.html --check
```

`--mode` is the taste mode of the surface: `persuade`, `operate`, `read`,
`experience`. One page takes about 40 seconds.

| Measure | How | Persuade | Experience | Operate | Read |
|---|---|---|---|---|---|
| Moves on load | pixels across Chrome screencast frames | error if still | error if still | not judged | not judged |
| Moves on scroll | same, after each 700px stop, five at most | error at 0 stops | error at 0 stops | not judged | not judged |
| Still moving under reduced motion | same, reduced motion on | error | error | error | error |
| Buttons react to the pointer | look before and after | error under 80% | error | error | error |
| Buttons could be reached at all | hover attempt | error if none, warning if some | same | same | same |
| Buttons react to a press | same | warning under 50% | warning | warning | warning |
| Text cut off, page wider than the screen | 1440 and 390 | error | error | error | error |
| Text cut off with the full text in `title` | 1440 and 390 | warning | warning | warning | warning |
| Words on the first screen | rendered text | error over 45 | | | |
| Longest text block | rendered text | error over 40 words | | | |
| Words on the page | rendered text | warning over 450 | | | |
| Button on the first screen | 1440 and 390 | error if none | | | |
| Title, description, share card, product data, text in the HTML | `@heyeddi-site-visibility` `site_audit.py` on the same page | error | warning | | warning |
| Largest empty rectangle | 1440 screenshot | | | warning from 10% | |

Movement counts when at least 1% of the screen changed over three or more frames,
so one late image or a font swap is not movement. Movement made with CSS, script,
canvas or video all counts. When the first look finds a still page, it looks a
second time, because a busy computer drops frames.

It presses buttons but releases outside them, so nothing is submitted.

On a `--route` it reads the page after scripts ran, because a dev server sends an
empty shell. Check the built site with `site_audit.py --dir <build> --check` before release.
When `heyeddi-site-visibility` is not installed, it says "SEO not checked".

## What it cannot tell

Whether the movement is beautiful, whether it means something, whether people find
it, and whether the words are true. Watch the page yourself and say what you saw.
Adding a meaningless fade to pass is a failure of the design, not a pass.

When the user asked for a still page, do not run `--check` for movement: write their
words in the review and run the other checks by eye from the JSON report.
