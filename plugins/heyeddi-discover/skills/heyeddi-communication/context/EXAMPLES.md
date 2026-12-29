# Examples

The same progress update in each mode. Every version states the same facts and the same next step.

## Slop (no mode)

Great progress so far! I've gone ahead and set up the worktree and taken a look at how things are wired. It seems like the always-on template is the right place to hook in, so I'll probably tweak that next. Let me know if you'd like a different approach!

## direct

The worktree is set up, and the always-on template is where the new line goes. I'm adding it to `AGENTS.section.md` and `heyeddi-always-on.mdc` now.

## explain

The worktree is set up, and the always-on template is where the new line goes.

Every project gets its `AGENTS.md` block from `skills/heyeddi/templates/always-on/AGENTS.section.md`, so one line there reaches every repo on the next sync. The other place I looked at was each skill's `SKILL.md`, but that would repeat the rule in 40 files.

Next: adding the line to `AGENTS.section.md` and `heyeddi-always-on.mdc`.

## audhd

Worktree created and claimed. The always-on template is where the pointer goes.
Where: skills-audhd · feat/audhd-communication · step 2 of 6: write the skill · PR none yet
Next: add the line to item 10 in `AGENTS.section.md` and `heyeddi-always-on.mdc`.

## caveman

Worktree ok. Hook point: always-on template.
@ skills-audhd/feat/audhd-communication · 2/6 skill · PR none
Next: add line to `AGENTS.section.md` + `heyeddi-always-on.mdc`.

## Decoding a review comment (every mode)

User pastes: "Hmm, not sure this is the direction we want here. Did you consider just reusing the existing hook?"

**Says:** they are unsure about the approach and ask if you looked at the existing hook.
**Means:** they want the existing hook reused instead of new code · confidence high
**Tone:** polite but firm ("not sure this is the direction")
**Expects from you:** switch to the existing hook, or explain in the thread why it does not fit. No deadline stated.

Next: `@heyeddi-pr-respond` reworks the change to use the hook and replies in the thread.
