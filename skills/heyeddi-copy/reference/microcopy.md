# Microcopy: the words inside the product

Interface text is read in a hurry, by someone trying to do something else. It must say what happened, what it means, and what to do. For layout and flow, follow `taste-penpot` and `heyeddi-design`. For flow friction, `ux-flow-auditor` measures it. This file covers the words.

## Rules

1. **Say what the thing does, not what it is called.** "Save and close" over "Submit".
2. **Verb first on buttons.** One or two words: "Create project", "Send invite". Never "OK" or "Yes" alone for a choice with consequences.
3. **Name the object.** "Delete project" not "Delete".
4. **Same word for the same thing everywhere.** "Workspace" or "project", never both.
5. **Plain labels.** "Email", not "Electronic mail address".
6. **Sentence case.** Capital letter at the start only, except names.
7. **No jargon in the interface unless the reader knows it.** Add a short help line or tooltip for the rest.
8. **Numbers and dates in the reader's format.**
9. **Right language.** Strings go through the project's i18n. Never hard-code text in a component when the project has i18n.

## Messages

| Kind | Say | Example |
|------|-----|---------|
| Error | What went wrong, in plain words, then what to do. Never blame the person | "That email is already used. Sign in instead, or use another email." |
| Empty state | What this place is for, then the first action | "No reviews yet. Open a pull request on a connected repository and the review shows up here." |
| Success | What happened, briefly | "Invite sent to ana@example.com." |
| Loading | The real operation | "Fetching your pull requests" not "Loading..." |
| Confirm (destructive) | What will be lost, button repeats the action | "Delete 3 runs? This cannot be undone. [Delete 3 runs] [Keep them]" |
| Permission | Who can do it and how to ask | "Only admins can change billing. Ask an admin." |
| Limit | What the limit is and what it costs to go beyond | "Balance is $0. Add funds to resume reviews." |

## Forms

- A label above each field, always visible. A placeholder is an example, not a label.
- Say the format before the error: "Use 8 or more characters".
- Mark optional fields, not required ones, when most are required.
- Error text sits next to the field and says how to fix it.

## Onboarding

- One step, one action. Say how long it takes: "2 minutes".
- Explain why you ask for something (an email, a permission) at the moment you ask.

## Tone

Match the voice in `.heyeddi/product.md`. In errors, be calm and brief. Humour only where nothing has gone wrong for the reader.

## Strings to hand off

Give the UI skills a table: key, text, where it appears, notes. They put it in the i18n file.
