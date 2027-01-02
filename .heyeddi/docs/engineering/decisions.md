# Engineering decisions

**Last updated:** 2026-11-06

Engineering ADRs: separate from the **Design Decision log** in `.heyeddi/design.md`.

## Template

```markdown
### YYYY-MM-DD: Title

**Context:** …
**Decision:** …
**Consequences:** …
```

### 2026-11-06: PR replies stay on review threads

**Context:** Quote-replying issue comments posted the untrusted wrapper and then replied to the new conversation note.

**Decision:** Post only on unresolved pull-request review threads at the root comment id. Skip issue comments. Keep the untrusted wrapper on body and the plain text on body_raw. Refuse to post a body that still contains the wrapper.

**Consequences:** Conversation-tab notes, tests-hold comments, and review summaries are not reply targets. verify_response --live checks in_reply_to_id on pull review comments only.

### 2026-11-29: Chat style is a stack.json mode, one skill

**Type:** decision

**Context:** The user wanted the ideas from i-have-adhd, i-have-autism, caveman, and no-ai-slop, plus modes for neurotypical readers, without heavy questioning.

**Decision:** One skill, heyeddi-communication, holds a shared core (answer first, facts vs assumptions, need test, decoding) and four modes in reference/modes: direct (default), explain, audhd, caveman. communication.mode in stack.json picks the mode; the user can switch it for a session in chat. Slop patterns went into PROSE_ANTI_SLOP so they cover every surface. The need test is a row in the autonomy pause table.

**Consequences:** Modes change chat only; books, PRs, docs keep their own voice. Hub default is direct so public users do not get a style they did not pick.

### 2026-11-29: Reads run in every environment; costly reads and writes are gated

**Type:** decision

**Context:** The cautious preset asked before any staging or prod read, and SQL with a write word inside a string literal (WHERE kind = 'delete') counted as a prod write. Object downloads from gs:// and s3:// counted as writes.

**Decision:** read is auto for every env in every preset. New read_costly action (ask in every preset): bq query with no --maximum_bytes_billed, recursive bucket copy or sync, pg_dump / mysqldump / mongodump / mongoexport against a live server. SQL write detection ignores literals and comments. gcloud storage cp/mv/rm/rsync uploads and deletes are now writes.

**Consequences:** Agents can read prod logs, rows and objects without a question. Writes, infra changes and prod changes keep the same levels.

### 2026-11-29: Pre-merge prose audit skipped the rulebook only in tests

**Type:** gotcha

**Context:** pre_merge_gate re-scanned every changed .md in full, including PROSE_ANTI_SLOP.md copies, which quote banned words by design. Any PR that touches the rulebook failed the gate with 1500+ findings.

**What bites:** changed_prose_globs skips PROSE_ANTI_SLOP.md and docs/prose-anti-slop.md, the same exclusion the repo tests already use.

**Consequences:** Document follow-ups in next audit.

### 2026-11-29: GTM pack skills each ship their own copy of the checker

**Type:** decision

**Context:** Seven skills install alone from skills.sh, so a shared script in one skill would break the others when installed alone.

**Decision:** check_artifacts.py and reference/research-signals.md are identical copies; tests/test_heyeddi_gtm.py fails if they drift. Each skill differs only in scripts/artifacts.json.

**Consequences:** Document follow-ups in next audit.

### 2026-11-29: Signed-in last30days results vs the lead book's no-login rule

**Type:** gotcha

**Context:** Book 01 forbids the lead agent from reading anything behind a login; the user wants to use signed-in last30days runs.

**What bites:** The autonomous lead loop never logs in. A last30days run the user starts may be imported: public URLs only, one row per item, through the review queue. Nothing is ever posted or sent through the user's sessions.

**Consequences:** Document follow-ups in next audit.

### 2026-11-30: The skills hub tracks .heyeddi/ like consumer apps

**Type:** decision

**Context:** The hub ignored all of .heyeddi/, so decisions, the GTM packet and post drafts were lost with each worktree. The user asked to stop ignoring it.

**Decision:** Commit .heyeddi/. Ignore only the PR scratch and gate report rules from the scaffold snippet, plus sync-state.json and skills-index.json, which hold absolute paths and timestamps for one machine.

**Consequences:** tests/test_audit_leftovers.py fails if the hub ignores .heyeddi/ again or drops a scratch rule.

### 2026-11-30: Update check read third-party skill versions

**Type:** gotcha

**Context:** check_skills_update took the highest version of any skill in the install tree. The third-party last30days skill (4.8.1) sat next to HeyEddi 3.13.0, so the check said up_to_date.

**What bites:** Only product-version counts as the installed hub version; sync-skill-frontmatter stamps it on HeyEddi skills only.

**Consequences:** A skill without product-version is ignored by the update check.

### 2026-11-30: PR review wrote per-PR files into .heyeddi/docs

**Type:** gotcha

**Context:** @heyeddi-pr-review cached pr-<N>-context.json and wrote pr-<N>-review.md under .heyeddi/docs/, and its SKILL.md allowed pr-<N>-* scratch there, so agents also left pr-<N>-audit/drift/gate files.

**What bites:** All per-PR scratch lives in the system temp folder ($TMPDIR/heyeddi/pr-<N>/review-<repo>/), like ci-fails and pr-respond. Docs forbid pr-<N>-* files under .heyeddi/docs/.

**Consequences:** Document follow-ups in next audit.

### 2026-12-01: No setting named where worktrees go

**Type:** gotcha

**Context:** Rules said to use a worktree and claim it, but no rule, stack.json key, or hook named the folder. The only hint was ~/.heyeddi/active-workspace.json, which records an app's active task. An agent put a worktree next to the repo and claim accepted it.

**What bites:** With no named place, an agent falls back to git's habit of `../<repo>-<topic>`, and nothing stops it.

**Consequences:** Fixed with `git.worktree_root` (stack.json, then ~/.heyeddi/preferences.json, then ~/Documents/HeyEddi/worktrees), layout `<root>/<repo>/<topic>`. `session_worktree.py path` prints it, `claim` refuses a new worktree elsewhere, and the session-start hook prints it with the config file paths. Worktrees that already have a marker keep working where they are.

### 2026-12-01: Gates never match words in plans

**Type:** decision

**Context:** The plan gate flagged plans containing words like listener, realtime, Firestore, cron, LLM, or claude-, so agents raised cost reviews on changes that moved no spend. The cost estimate also warned about budget.json and billing alerts on every run.

**Decision:** check_engineering_plan.py no longer reads plan text; the agent answers its checklist. estimate_change_cost.py measures values in the diff, returns cost_change false with no warnings or report when no detector fires, counts a model name only where code sets the model or calls an API, and now prices CPU and memory size changes.

**Consequences:** A plan that adds cost but whose diff shows nothing (e.g. a console change) relies on the agent stating it. Scripts keep only measurable checks.

### 2026-12-02: Each skill checks its own settings from one key registry

**Type:** decision

**Context:** Skills read stack.json keys each in their own way. Setup rejected keys that scripts read (read_costly, targets). A worktree without stack.json gave different answers per script. Agents guessed values nobody printed.

**Decision:** templates/skill/scripts/_skill_settings.py holds every key once (type, allowed values, default, person or project). Each skill lists its keys in manifest.json settings and runs its copy on activation: value plus source, exit 1 only on an invalid value, never writes. heyeddi-setup validates through the same registry on every write path.

**Consequences:** Copies must match the template byte for byte (test). New keys go in KEYS first; a manifest naming an unregistered key fails the tests.

### 2026-12-02: Stop hook checks unfinished state, not words

**Type:** decision

**Context:** finish_guard.py matched phrases like 'waiting for your go'. A reply ending 'Not run: audit, gate. Next: I'll run the audit' got through. The chat modes ended every turn with 'Next: <the action you take now>', which taught agents to announce work instead of doing it.

**Decision:** finish_guard.py reads git state for worktrees this session owns: uncommitted changes, unpushed commits, and no pre-merge-gate --signoff stamp (heyeddi-signoff.json in the worktree git dir) at HEAD. In every chat mode, Next names only the user's step or new work.

**Consequences:** A turn that ends with a question but clean, signed-off work is not blocked; the wording is no longer checked.

### 2026-12-04: gh pr checks --watch had no deadline

**Type:** gotcha

**Context:** Three skills told the agent to run gh pr checks <N> --watch in the background until every check finishes. A check that stays queued, a runner that never starts, or a required check that never reports keeps it open forever, and the turn never ends.

**What bites:** Every wait has a deadline and returns its result: watch_checks --pr <N> (heyeddi-ci-fails) polls for 15 minutes at most and prints JSON: green, failed (names, links, failed-log tail), pending, none, or moved. A bare --watch printed a table and never said why a check failed. The gh fallback is timeout 900 gh pr checks <N> --watch --fail-fast. Pending and none go under Needs you. Fix-and-rerun loops stop after 3 tries on the same failure. One rule file, @heyeddi reference/bounded-waits.md; tests/test_bounded_waits.py fails on any unbounded watch. run_tests --watch is removed because vitest watch never exits.

**Consequences:** Hub 3.19.1. A wait that needs longer than 15 minutes is a decision for the user, not a longer timeout.

### 2026-12-04: Long jobs and post-merge waits return results

**Type:** how-it-works

**Context:** A deadline alone ends a wait but leaves the agent without results. Tests, audits, the gate and renders ran in the background with no deadline, and nothing said how to confirm the release workflow after a merge. Five skills said repeat until it passes with no cap.

**How it works:** bounded_run (heyeddi) runs one command with a deadline, kills its process group, and prints passed, failed, or timeout with the output tail. watch_run (heyeddi-ci-fails) waits for one workflow run on a commit, such as release.yml on the merge commit, and checks the release tag. Retry loops stop after 3 tries and link bounded-waits.md. The standalone video skill uses plain timeout, because it must not depend on other skills.

**Consequences:** Hub 3.20.0. tests/test_bounded_waits.py fails on a repeat-until line with no cap.

### 2026-12-04: Worktree guard blocked new branches from a locked folder

**Type:** gotcha

**Context:** The guard locks any claimed folder, including the repo's main checkout. git worktree add worked from a locked folder, but git branch <new> [<start>] and a relative worktree path after cd were denied, so a session could not start a branch from the main folder's dev branch.

**What bites:** git branch <new> [<start>] (new ref, no checkout move, only --track/--no-track/-q) is allowed from a locked folder, and cd to a literal path keeps relative worktree paths resolvable. Everything that changes the folder's checkout or history stays denied: commit, push, reset, switch, checkout -b, branch -d/-D/-m/-f/-u/-c.

**Consequences:** Hub 3.20.1. Reading the marker file by name through a shell loop is still denied; use session_worktree.py list or check.

### 2026-12-04: watch_checks judged too early: stale head after push, external check before Actions jobs

**Type:** gotcha

**Context:** gh pr view can report the previous commit for a moment after git push, so its finished checks were judged. On heyeddi-api-gateway PR 146 the HeyEddi Actions runners check passed at 03:08:17Z, before the tests and e2e-emulator jobs started at 03:10:10Z, so a rollup with only external checks looked green.

**What bites:** watch_checks waits, within the grace, until the PR head equals the local HEAD when run on the PR branch. In a repo with active workflows it is green only once a rollup CheckRun with a workflowName (a GitHub Actions job) exists; otherwise it ends as none with a detail.

**Consequences:** The workflow count is read once per wait; an unreadable count counts as having workflows. The JSON keys and exit codes are unchanged; detail is added for none and pending.

### 2026-12-07: AI work: tier per step by eval, context as a measured budget

**Type:** decision

**Context:** The agent and the AI products it builds both need small context and cheaper models where they pass. A rule written as words ('use a cheap model for simple tasks') cannot be checked.

**Decision:** heyeddi-ai-products names four tiers (route, work, plan, deep), maps them to models in .heyeddi/docs/ai/models.md with a price and a check date, and its ai_design.py check measures numbers and file paths only: loop caps, context under a ceiling, cost cap under the run cap, eval file present, used tier priced. Which tier suits which job is a default to be moved by an eval, not a rule.

**Consequences:** Prices are never written from memory. A design with no eval file for a step fails the check. The delegation doc maps subagent work to the Agent tool model parameter.

### 2026-12-07: Model ids and prices are configuration in stack.json, not skill text

**Type:** decision

**Context:** The AI skill's first version wrote model ids, prices and thinking levels in markdown tables. They went stale within weeks, and a Gemini model already had a removal date.

**Decision:** A new ai key in stack.json holds one row per provider and tier (model, thinking levels, prices, checked, optional sunset) over dated defaults in heyeddi-ai-products/scripts/models.json. The check fails on a thinking level the row does not list, a row older than max_age_days, or a passed sunset. Rows are refreshed from the provider's own docs page; third-party price lists disagreed with it.

**Consequences:** The key is registered in the shared _skill_settings.py, so all 26 copies and manifests changed in one PR. Shipped defaults age out 30 days after their checked date until the skill is updated or the project writes its own rows.

### 2026-12-10: A list the user gives is staged in leads/inbox before it reaches leads.csv

**Type:** how-it-works

**Context:** Users hand the leads skill their own CSV to enrich. The lead loop only knew rows it found itself, and nothing marked which values a person wrote.

**How it works:** import_list.py maps headers (English and Spanish aliases, --map for the rest), keeps the user's values and names them in an optional provided_fields column, writes UNKNOWN for gaps, drops suppress.csv hits and rows the list marks customer or do-not-contact, and skips keys already in leads.csv. Rows wait in leads/inbox/ until check_leads.py passes without --staging. Enrichment fills UNKNOWN cells only and never overwrites provided_fields. Scripts print and never write.

**Consequences:** provided_fields is an extra column, so existing leads.csv files stay valid. COLUMNS in _leads_schema.py must match templates.md and artifacts.json; a test enforces it.

### 2026-12-12: Packages: one home per skill, bundle generated

**Type:** how-it-works

**Context:** The hub shipped one 50-skill pack plus four overlapping mirrors; every skill mentions taste-penpot and heyeddi-design, so a strict dependency closure would pull in everything.

**How it works:** packs/*.json hold own, requires (hard) and recommends (soft). scripts/build-packages.py generates each bundle (skills), packages.json for the router, both marketplaces and plugin manifests. Soft mentions between skills are not requirements; the router reports a missing mention instead.

**Consequences:** Edit own or requires, run build-packages.py then sync-plugins.sh. test_packages.py fails on drift.

### 2026-12-12: Installed-skill scans see trash, version folders and hub copies

**Type:** gotcha

**Context:** Scanning ~/.claude/plugins listed removed copies (.trash, ~gN folders), several versions of one plugin, and the hub's own skills/ as a second install of every HeyEddi skill.

**What bites:** _inventory skips .trash and ~g folders, names a plugin from .claude-plugin/plugin.json, marks the hub folder source=hub, and overlaps ignore source=hub. Matching unknown third-party skills by keywords needs three points, because 'dashboard' and 'implementation plan' matched stripe skills.

**Consequences:** Tune reference/capabilities.json known lists before keywords; run skill_packages.py overlaps on a real machine after changing either.

### 2026-12-13: Worktree guard blocked path and mkdir when starting a worktree from a locked folder

**Type:** gotcha

**Context:** A session started in a repo folder another session had claimed. git worktree add and git branch <new> were allowed, but session_worktree.py path --topic and mkdir -p <worktree root>/... were denied, so the agent gave up and cloned the repo instead.

**What bites:** What bites: any command in the chain that is not on the read-only list denies the whole command while the working folder is locked. Allowed now: session_worktree.py path (prints a path only) and mkdir [-p] when every folder resolves outside a foreign worktree. The deny message names the worktree add command so no one clones. Starting a branch or worktree is never blocked.

**Consequences:** tests/test_worktree_guard.py covers both. Run worktree_guard.py --install to refresh the copy in ~/.claude/hooks.

### 2026-12-13: stack.json is the project index; no doc is created from a template

**Type:** decision

**Context:** Agents kept missing how to test and how the system fits. The scaffold wrote a Vue architecture template, an empty reuse catalog, backlog stubs and workflow logs; the plan gate only checked those files existed, so a template passed. The session brief showed layer names, never commands.

**Decision:** stack.json holds commands, testing (command per layer, layers per environment), project.about and map (path and why for each file worth opening). _profile fills them from files that exist. The session start prints them with what is still missing. docs_sync sync creates no doc and check fails generic or empty ones and dead map paths. The plan gate reads map.architecture: no entry warns, an entry pointing at nothing or an empty file fails.

**Consequences:** Document follow-ups in next audit.

### 2026-12-13: A gate that checks a file exists is satisfied by its template

**Type:** gotcha

**Context:** check_engineering_plan required architecture.md and reuse-catalog.md to exist and be over 100 bytes, so init_engineering_docs wrote Vue-shaped templates that every project passed and no one filled.

**What bites:** Gate on a value that needs real content: a stack.json map path that exists and is not empty, and a docs check that reports the old generic files (legacy_templates in docs-map.json). Never write a placeholder to satisfy a gate.

**Consequences:** Document follow-ups in next audit.

### 2026-12-13: Init scripts that wrote empty docs are removed; forms stay only where check fails on TODO

**Type:** decision

**Context:** Review of every doc-writing skill after the stack.json index change. heyeddi-product init wrote a backlog with a placeholder row plus an empty reviews table and a generic features README. ux-flow-auditor init wrote an invented update-profile flow with made-up selectors and an index row for it, and every trace report carried an Agent fills placeholder. GTM skills scaffold nothing and check headings, so they were already right.

**Decision:** heyeddi-product and ux-flow-auditor lose their init scripts. backlog.py add creates backlog.md with the first item. trace_flow creates and updates the ux-flows.md row only for a task it traced. ops_docs and ai_design keep --init because their --check fails while any TODO remains, so a placeholder cannot pass a gate. pr-review drift reads map.architecture. heyeddi-gtm tells the agent to add map.gtm.

**Consequences:** Document follow-ups in next audit.

### 2026-12-13: Motion AI Kit is the docs layer for motion; presets and slop rules stay ours

**Type:** decision

**Context:** Motion AI Kit (motion.dev/ai-kit) gives agents a free /motion skill and docs MCP; Motion+ features are paid.

**Decision:** motion-physics keeps its three @vueuse/motion presets and anti-slop rules. Motion code outside the presets goes through the kit's docs search (package motion, Vue port motion-v). Free tier only; Motion+ is never installed or required, it goes under Needs you.

**Consequences:** Where the kit's advice disagrees with the slop rules, the rules win. Kit absent: write presets from the skill and say so.

### 2026-12-14: Worktree guard denied the worktree command its own deny message recommends

**Type:** gotcha

**Context:** The deny text told agents to run git worktree add with a command substitution of session_worktree.py path. The guard rejected every command containing a substitution, so a session in a repo owned by another session could not start a worktree and stopped.

**What bites:** A substitution is allowed only as a whole word and only when it is session_worktree.py path, which prints a path. It is replaced by a placeholder outside every worktree before the read-only check. Any other substitution, backticks, a suffix on it, or a different subcommand stays denied.

**Consequences:** tests/test_worktree_guard.py covers the allowed forms and the denied lookalikes. Run worktree_guard.py --install to refresh the copy in ~/.claude/hooks.

### 2026-12-14: Motion docs are read as Markdown on demand, no MCP server

**Type:** decision

**Context:** Motion AI Kit installs a hosted MCP that searches the docs. An MCP adds tool definitions to every session. motion.dev serves every docs page as Markdown and an llms.txt index.

**Decision:** motion-physics tells the agent to fetch llms.txt and the one .md page it needs. The kit and its MCP are optional and never installed for the user. Supersedes the entry above on using the kit's docs search.

**Consequences:** No standing token cost. The agent needs web access to motion.dev.

### 2026-12-14: doc_nav.py reads any map source by section; remote caches rebuild on drift

**Type:** decision

**Context:** Agents loaded whole doc pages into context. A remote docs index (Motion) could go stale; local docs cannot, they are read live.

**Decision:** stack.json map entries take path or url. @heyeddi doc_nav.py lists, outlines, finds, greps and prints one section of any source, including skill:<name>/<file>. The hosts named in map urls are the only remote hosts it fetches. Remote pages keep ETag and Last-Modified, are rechecked daily, refetch once on a miss, and check/refresh rebuild on demand.

**Consequences:** No MCP server is needed for docs. Local sources need no stored index, so no drift to rebuild. The motion map entry is added by project detection when package.json depends on motion, motion-v or framer-motion.

### 2026-12-17: Code-made images check their token cost first, from sizes

**Type:** decision

**Context:** A detailed portrait drawn in hand-written canvas code cost about 21,000 tokens across two writes and three looks. A model prompt is a few hundred. Code only wins when the same code makes many images.

**Decision:** heyeddi-images runs images.py plan before custom code: it estimates tokens from planned code bytes and views, exit 3 means tell the user and offer a model first. Named kinds (poster, card, backdrop, chart, icon) skip the gate. The gate never matches words in the request.

**Consequences:** A one-off request costs one line of estimate instead of a long build. The budget is 4000 tokens in kinds.py.

### 2026-12-17: A chart script that failed still passed every automatic image check

**Type:** gotcha

**Context:** The chart template declared const top. In a page script that clashes with window.top and stops the script. The PNG still had the title, so size, not-flat and alpha checks passed with an empty chart.

**What bites:** Open every finished image. The skill says so and names this case. Template scripts avoid names that exist on window (top, name, status, length).

**Consequences:** Checks prove the file is a PNG of the right size, not that it looks right.

### 2026-12-17: Image design rules are measured: golden-ratio type steps, OKLCH palettes, a layout and pixel-contrast lint

**Type:** decision

**Context:** Prose design advice costs tokens and proves nothing. Early images passed size and not-flat checks with a headline jammed against its subtitle and a footer at 3.0:1 contrast.

**Decision:** heyeddi-images builds every type size as a step of phi on one base unit, centres the focal block on the 38.2% line, and generates palettes in OKLCH with fixed lightness per role. make runs an in-page lint (clipped, overlap, margin, size, spacing, hierarchy) and a measured contrast pass that renders the page with its text hidden and samples the pixels under each text box. Errors fail the render.

**Consequences:** Chrome dump-dom needs a fresh user-data-dir and font loading plus a timer, not requestAnimationFrame, or it returns nothing about one run in four. A fitted headline breaks the golden scale on purpose and the lint says so.

### 2026-12-17: The lint hid SVG shapes when it hid text, and Chrome dump-dom was flaky

**Type:** gotcha

**Context:** To measure contrast the page is rendered with its text hidden. A style that set fill transparent on every element also hid SVG rects, so diagram label pills vanished and a clean label measured 3.8:1. Separately, chrome --dump-dom returned nothing about one run in four.

**What bites:** Hide text only (color and -webkit-text-fill-color, plus fill on text and tspan). Load fonts explicitly, wait with a timer instead of requestAnimationFrame, use a fresh --user-data-dir per run, and retry up to three times.

**Consequences:** Lint findings name the measured text. WebGL kinds skip drawing when the page URL ends in #lint so the lint never waits on software GPU.

### 2026-12-19: Explainer-video engine is wrapped at a pinned commit with a local voice

**Type:** decision

**Context:** doorlessai/explainer-video (MIT) offers 132 channel styles on its own Three.js engine. Its speech step sends text to a hosted service and its SKILL.md carries referral and promotion text.

**Decision:** heyeddi-video runs the engine cloned to the tool cache at one commit (npm ci --ignore-scripts), calls its readcheck, mixer and renderer, and replaces its voice with Kokoro. build refuses a demo as shipped, a stub SOURCES.md, any network load, a voice longer than the film, and a failed verify. Promotion text is not carried over.

**Consequences:** A pin bump needs a read of upstream's diff and a test run. Credits of shipped CC BY assets are copied to the project. Audio is measured, not heard.

### 2026-12-19: No video is built without a confirmed brief; app screens come from a privacy-scanned capture

**Type:** decision

**Context:** The video skill could start building from a one-line request, and app screens were drawn by hand or pasted in by the user.

**Decision:** BRIEF.md (nine measured fields, filled from the user, .heyeddi docs or a ticket) must exist and match the hash saved by brief confirm before render or explainer build run. Editing it after confirmation invalidates it. capture.py drives a page with Playwright, draws a pointer and click ripples in the page, logs click positions, and stops when visible text holds an email, token or key.

**Consequences:** A one-word edit to BRIEF.md needs a new confirmation. The clip is filmed at CSS size, so phone stills (3x) carry the sharpness. No Android emulator exists on this machine, so only web and Flutter web are captured.

### 2026-12-19: App demos: Android capture through adb and uiautomator, camera and frame composed in code

**Type:** decision

**Context:** A capture clip needed zooms on each click, a device frame, and an Android source. The machine has the Android SDK under ~/Android/Sdk and a KVM, but no adb on PATH, and another project's emulator already exists.

**Decision:** capture android finds the SDK itself, creates its own heyeddi-video emulator only when asked with --boot, and stops only the emulator it started. Taps are found by text, id or description from a uiautomator dump. appdemo reads events.json, eases a camera to each click, draws the phone or browser frame with Pillow, and pipes frames through ffmpeg; the length must be within 30 percent of the confirmed brief.

**Consequences:** Click times on Android are estimated to about 0.3 s. Frames are generic shapes. A frame-by-frame Python loop is slower than an ffmpeg filter graph but keeps the camera testable as a pure function.

### 2026-12-19: Paid research tools become a free method plus an optional free account, not an install

**Type:** decision

**Context:** A social video named Gojiberry, Spyglass, Playad, Virlo and a copywriting brain. Each is paid or unverified. The user wants the jobs done with free tools or the existing AI subscription.

**Decision:** heyeddi-gtm-research holds the method for each job and reads free public sources (ad libraries, last30days). A free account the user creates is allowed; the agent only uses a browser session or an env var name from stack.json and never reads a key. Nothing sends, posts or follows. The copy method is written in our own words; the unverified third-party package is not installed.

**Consequences:** Tools in stack.json (state, account, key_env) and a pricing skill are the next change, after the user approves the report in docs/research-tools-report.md.

### 2026-12-19: The orchestrator picks research tools from a hub catalog plus stack.json state

**Type:** how-it-works

**Context:** Research tools and outside skills (ad libraries, OCR, video data, third-party skills) differ in cost, account need and where to get them. The router has to choose the best one for a job without a person listing them each time.

**How it works:** skills/heyeddi/reference/tools.json holds what each tool is, its cost, link and when to use it. stack.json tools holds only the state here (ready, installed, not-signed-up, off) and key_env, the NAME of an env var. skill_packages.py tools --job <job> merges the two and picks the first ready free tool; a paid tool or an unset key is never started without a yes. The session brief lists ready tools.

**Consequences:** A new tool is one catalog entry. The 28 copies of _skill_settings.py share the new tools check, so every skill validates it. Third-party skills marked 'license not read' are suggest-only.

### 2026-12-19: Brand facts have one home: .heyeddi/brand/, owned by heyeddi-brand

**Type:** decision

**Context:** taste-penpot runs an identity gate and heyeddi-design records tokens in design.md. Posters, logos and social images had no home, so palette and type could differ between the app and the artwork.

**Decision:** heyeddi-brand owns brand facts in .heyeddi/brand/ (brand, visual, channels, assets, decisions). design.md keeps app-only parts. An approved brand counts as pinned in the identity gate, and a gate pick is written back to visual.md as draft. Freedom is ask, propose or decide: taste is decided by the designer at decide, facts and brand changes never are. Craft rules for static artwork link to taste-rules (UI) and heyeddi-images design.md (lint) and do not restate them.

**Consequences:** images and video stay installable alone: they mention the brand folder without an @skill reference. brand.py measures colours, fonts, contrast, grid and safe zones; it never writes a brand fact.

### 2026-12-19: Copy has one owner: heyeddi-copy, with plain words, names and proof in messaging.md

**Type:** decision

**Context:** The three public sites read as internal talk: status chips, config names and coined labels in heroes, JD and ATS never explained, Hey Eddi and HeyEddi mixed. Sentence length was fine (reading ease 49 to 74), so reading level is not the cause; unexplained inside words are. PROSE_ANTI_SLOP bans bad patterns but never asks who is reading.

**Decision:** heyeddi-copy owns .heyeddi/brand/messaging.md (promise, reader, names, plain-words table, proof bank). copy.py measures first-screen acronyms and jargon, wrong names, numbers with no source, sentence length and reading level, and prints the three first-screen questions for a person to answer. It never judges quality and never writes a fact. Stories and numbers come from the person or the proof table, never invented. Same ask, propose, decide levels as heyeddi-brand. Voice stays in product.md.

**Consequences:** images and video mention copy without an @skill reference so they install alone. Site critique and rewrite drafts stay out of this public repo and go to a private page.

### 2026-12-20: Drawn art goes through a draft pass and an ink pass, with measured checks

**Type:** decision

**Context:** Pictures drawn in code came out as circles, rectangles, one line width and flat colour: the thumbnail stage of a human drawing, shipped as the final.

**Decision:** heyeddi-video owns the artist pass: reference/artist.md (stages, rules, by subject, review flaws), scripts/ink.js (tapered strokes, organic outlines, hatching, colour ramps, clip, filters) and scripts/artist.py (init, lint, compare, render-check, sheet). lint and compare count marks in the SVG against fixed numbers; render-check measures tones and silhouette on the rendered PNG when Pillow and numpy exist. heyeddi-images points to it and its plan gets --ink, which counts two drawings and five looks.

**Consequences:** a pass on the checks is a count, not a verdict: the picture is still opened. Code inking stays vector and flat-shaded; painterly or photographic work goes to an image model. images keeps depending on the video skill it already needs; neither mentions another skill with an @ reference. numpy joins the dev dependencies for the pixel test.

### 2026-12-20: New kinds of design start from a studied reference: study.py measures, a document keeps the reasons

**Type:** decision

**Context:** Drawn pieces made from imagination looked clean and weak: a rocket poster with a centred focal point, empty floor and no idea behind its layout. A poster built on the measured structure of a respected one (Der Film, 1960) matched it on all nine measures and looked clearly better.

**Decision:** heyeddi-brand owns analyse, document, replicate. scripts/study.py measures empty space, palette and shares, where the weight sits against thirds and golden points, shared left edge, symmetry and detail; writes .heyeddi/brand/references/<name>.md (numbers and the designer's notes, never the picture); and compares a new piece against a reference with tolerances. reference/study-replicate.md is the method; reference/library/ holds four studied references. The golden ratio is used to place weight, not as proof: claims that famous logos were built from it are disputed.

**Consequences:** structure is replicated, never the artwork or a living artist's hand. The measures are counts and cannot say whether a design is good: the written notes carry the reasons. Pillow and numpy are needed, and without them the tool says so. Three references are a small sample: more should be studied before any rule is written from them.

### 2026-12-20: A drawn piece you would not sign is not delivered as done: artist.py review, three rounds at most

**Type:** decision

**Context:** A HeyEddi Code Review poster passed every measured check (nine structure measures, mark counts) and was still weak: a black slab with round eyes and no pose. The agent saw this and delivered it anyway. Measures match layout and counts, not life.

**Decision:** review.py (in heyeddi-video, shared by images, brand and video) records one written review round in a REVIEW.md beside the render, tied to a hash of the render so an unchanged file cannot count as fixed, with a rubric per kind of piece (poster, logo, chart, card, character, scene, frame). artist.py review is the drawn-art entry to it. A round is graded with findings blocker, major or minor. Exit 0 ship, 1 improve, 2 stop. The limit is three rounds: at the limit with a blocking finding open the piece is delivered labelled "not at the bar" with the open findings, never as finished. A round with no findings and no --pass is refused.

**Consequences:** passing the measured checks never ships a piece alone. A fourth round needs the person's yes. The rubric is judged by the agent from the render, so it is only as honest as the agent: the log makes a dishonest pass visible after the fact.

### 2026-12-30: Blueprint before any image or video render

**Type:** how-it-works

**Context:** People ask for a visual in one sentence. The sentence leaves light, framing, palette and words open, so results varied and every retry changed everything. Bria's image docs describe the fix: expand the request into a structured description, render from it with a seed, change one field at a time.

**How it works:** skills/heyeddi-video/scripts/blueprint.py holds one JSON blueprint per piece (new, check, lock, diff, spec, prompt). It lives in heyeddi-video because heyeddi-images already depends on that skill. The agent fills the fields; the script only checks, locks and converts. It calls no model. images.py make --spec now refuses a spec that leaves out a word or data parameter, because the kind's sample text was drawn.

**Consequences:** An existing spec file that set only some text parameters now fails until each is set (empty string for none). A hosted model backend is not built: prompt writes text for a model the person picks.

### 2026-12-30: Mention check takes URLs from the agent's searches, no paid backlink data

**Type:** decision

**Context:** Sites that name a competitor and not the brand are the outreach targets. claude-seo gets that gap only from paid DataForSEO or two sites in one Bing account.

**Decision:** mention_check.py fetches each search result URL and classifies it (linked, unlinked, gap, absent, unread). Unreadable pages (Reddit often answers 403) are unread, never absent. Outreach stays a draft a person sends.

**Consequences:** Document follow-ups in next audit.

### 2027-01-02: A live run showed false gaps and vendor lists as targets

**Type:** gotcha

**Context:** mention_check on 42 real pages: rivals' own lists counted as gaps, and a competitor named like a word can match plain prose

**What bites:** Competitor names match with their capitals; --rival-domain drops other sellers' sites; the playbook checks a target's audience before ranking it

**Consequences:** Document follow-ups in next audit.

### 2027-01-01: Premium is the default look, and it includes movement and short pain-first copy

**Type:** decision

**Context:** First designs worked but did not look designed. The taste skill read 'more premium' as less motion, skipped the HTML when Penpot boards existed, and nothing measured movement. A test page moved at 0 of 4 scroll stops; 12 respected product sites all moved at one or more. Half of those sites have 28 words or fewer to read on the first screen.

**Decision:** premium-finish.md makes finish and movement the default: one custom thing, a movement table, a moving hifi.html with every design, the idea on three pieces. pain-first.md sets the message (pain, fix shown, one action) and a word budget. audit_premium.py measures the rendered page per mode. design_refs.py picks references from values measured in awesome-design-md at a pinned commit.

**Consequences:** A still landing page fails the check; a user who wants one says so. Word limits come from 12 technology sites chosen by hand, so they are a guide for other fields. The check counts movement, not whether it is good: the agent still watches the page.

### 2027-01-01: Counting CSS and Web Animations misses movement made with scripts

**Type:** gotcha

**Context:** The first study counted document.getAnimations() and reported a page with a requestAnimationFrame tide as still.

**What bites:** Measure pixels: Chrome screencast frames, at least 1 percent of the screen changed over three or more frames. Repeat once before reporting a still page, because a loaded computer drops frames.

**Consequences:** Needs Chromium. Functions in a Playwright init script must be set on window to be callable from evaluate.

### 2027-01-01: New pages get SEO basics while they are written, without more text

**Type:** decision

**Context:** Two test pages made with the new design rules had a title and a description by luck, and no share card, page data or canonical link. heyeddi-site-visibility covered whole sites after launch, and no design or copy skill used it.

**Decision:** be-found.md in heyeddi-copy sets the words: one search per page, carried by the title and the line under the headline, so the headline can stay short. site_audit.py --page checks one file, and audit_premium.py runs it: errors when the page sells, warnings on other public pages.

**Consequences:** Canonical and og:image need the real address, so they are listed for the owner and never invented. Design without the gtm package reports SEO as not checked.

### 2027-01-02: Production changes warn about consequences and ask; the yes is tied to the exact command

**Type:** decision

**Context:** balanced denied every production write and --approved could not lift it, which stopped remote-control work. The gate also missed vercel --prod, fly deploy, deploying GitHub workflows and gcloud update-traffic.

**Decision:** write.prod is ask in every preset. consequences.py supplies what happens and the undo; check_permission prints a question and, for production changes and deletions, an approval_id hashed from command and folder. Refused only: deleting a repository, or a whole production database, project or environment, and whatever a project sets to deny.

**Consequences:** Every project on balanced changes from refusal to a question. The approval_id prevents a stale or changed command from reusing a yes; it does not prove the user answered. Unnamed targets still count as production.

### 2027-01-02: Finding writers stays in heyeddi-site-visibility, not a new skill

**Type:** decision

**Context:** The user asked for ways to find bloggers and magazine writers in the niche

**Decision:** mention_check reports who wrote each page with the contacts that page publishes; heyeddi-gtm-outbound drafts the message; no guessed or GitHub emails

**Consequences:** Document follow-ups in next audit.

