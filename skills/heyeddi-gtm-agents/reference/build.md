# Build and run a GTM agent (Book 04, GTM Agent Builder)

One section per chapter, same shape as `design.md`: decision, rules, mistakes, done when. The worked example in the book is a pre-call account brief: CRM fields plus the public homepage in, a five-section brief out, a human gate before any CRM write. Swap the nouns for the user's job.

Output of this phase lives in `.heyeddi/docs/gtm/agents/<name>/`: `job.md`, `architecture.md`, `evals.md`, `gates.md`, `environments.md`, `runbook.md`, and the shared `agents/portfolio.md`. When asked to build, the slice and its eval cases go in the code repo, eval set first. See `templates.md`.

## 1. Pick a production-worthy job

**Decision.** Which one job ships first, which hotter job gets killed, and whether this job deserves production at all.

**Rules.**
- A production-worthy job moves pipeline, retention, or operator hours, at a frequency that justifies maintenance, with a blast radius the owner can live with in version one.
- Score at least three candidates. Thinking aid, not precision: worth shipping is roughly impact times frequency times pain times data readiness, divided by blast radius times ambiguity times compliance risk.
- Four filters: impact (if the only win is "feels modern", stop), frequency (quarterly jobs want a checklist, not an agent), pain (someone suffers weekly; interview them), data readiness (inputs exist without inventing fields).
- Blast radius levels: read-only draft to a human (prefer), writes to a sandbox or staging record (OK with gates), prospect-facing send (later), irreversible money or legal (not a default).
- Prefer jobs where "good" fits a schema, a few gold examples, and a short rubric. Ambiguity multiplies eval and review cost forever.
- Interview the weekly sufferer and write their words into the brief.
- Non-goals are part of the product: no prospect-facing sends, no silent CRM overwrites, no invented firmographic or funding facts, no reading unrelated objects, no posting to public channels. Revisit them when evals are boring, not when a demo audience cheers.
- Kill at least one hotter alternative in writing with a reason, and revoke anything it was connected to.
- ROI sketch: how many people, how often, minutes saved or pipeline influenced, cost of being wrong. Pair a speed metric with a quality metric. Label assumptions and run a pessimistic case.
- Name who uses, maintains, and halts the agent. An orphan agent is a cost.
- Send a half-page note to the people affected: job, metric, non-goals, blast radius, what you need, the killed alternative.

**Mistakes.** Starting with the autonomous sender. No kill. No non-goals. "Make AEs faster" as the metric. Designing for fields nobody can fetch. Skipping the interview.

**Done when.** Three jobs scored, one chosen with an observable metric and non-goals, one hotter option killed with a reason, ROI sketched, the owner has accepted the blast radius, and a teammate can say "ship" or "don't ship" without a meeting.

## 2. Architecture options

**Decision.** Single agent, linear workflow, or multi-agent, with a human gate placed at the irreversible boundary.

**Rules.**
- Answer five questions in order: Is the path mostly fixed? Does exploration matter? Do failure modes differ by step? Where does state live? What must a human see before anything irreversible?
- Shapes: a single chatty agent is for exploration and demos. A linear workflow (fixed steps, an LLM at the draft step) is the default for recurring GTM jobs. Multi-agent earns its cost only when steps fail differently, use different tools, can each be evaluated, and hand off explicitly (see `design.md` section 1). Pure rules are too shallow alone.
- Human-in-the-loop is a property of any shape. Put the human before a CRM write, a send, or a post where guests can read. Not on every low-risk read.
- Ship the linear slice first. Split a step out when its failures are distinct and expensive enough to isolate.
- State lives in durable places: a run record (run_id, inputs, intermediate outputs, draft, status, version, cost), versioned config (prompt, model, thresholds, flags), secrets in a secret manager or environment. Chat history is never the system of record.
- Event triggers need idempotency. Key runs on stable ids (deal id plus meeting id; repo plus PR number plus head SHA), never on times. Write the supersede rule for when an id's details change.
- Sync means someone waits: budget latency, timeouts, partial-failure messages. Async means budget freshness: write a stale-output rule.
- Draw the QA checks before the gate: schema validation, banned patterns, landmine flags (existing customer, VIP, competitor). Reviewers spend attention on judgment, not missing headers.
- Label every step that reads untrusted text.
- List every tool and mark it read, write-sandbox, write-prod, or forbidden. Split tools by audience ("private chat with the assigned rep" is not "any group").
- Write budgets as numbers: latency, cost cap per run, human review minutes.
- End the one-pager with "why not the cooler option".

**Mistakes.** Chat as database. A run key that breaks on reschedule. Multi-agent before a slice. No gate on the diagram. A sync promise nobody funds. Demo tools left connected.

**Done when.** A diagram with QA checks, the human gate, and untrusted steps labeled; state, run key, and sync or async named; every tool marked; budgets written; the "why not cooler" paragraph present; a teammate can redraw it from memory.

## 3. Vertical slice

**Decision.** The thinnest real path: real input in, useful artifact out, a human mark at the end.

**Rules.**
- Vertical beats horizontal. No login, settings, prompt library, or multi-provider failover before the path works.
- Write the input fields and a fixed output schema before style. Exact section headers, length caps, and one rule: every factual claim cites a source field or is marked HYPOTHESIS or UNKNOWN.
- Stub with integrity: fake the transport, never the facts. Paste a real export when the API is not approved and label it (`crm_stub=transport`). Record a failed fetch as a failure. Never stub the draft step with canned text. Never stub the gate by auto-approving.
- Label every stub in the run log.
- Run three to five real samples while watching: a clean case, noisy inputs, a thin or odd source, at least one landmine. Not fifty.
- Log from the first run: run_id, inputs, stub flags, draft, status, version, approximate cost.
- Budget an hour after five runs for schema changes. If the slice disagrees with the architecture one-pager, believe the slice and update the page.
- Time-box the happy path to one focused session. If it does not reach three real samples, cut scope.
- Acceptance test from the user: "Would I open this instead of my usual tabs?"
- In a code repo: write the eval cases for the slice (section 4) before or with the first code, and keep the gate manual.

**Mistakes.** Platform first. Plausible filler "for the recording". No schema. A fifty-row first run. Auto-approving the gate. Only clean samples. Hidden send tools.

**Done when.** Runs on at least three real samples without babysitting; output matches the schema; every stub labeled; zero invented funding, headcount, contact, or competitor claims; a landmine attempted; gate still manual; cost logged; a stranger can follow input, draft, gate from a three-minute demo that shows one honest UNKNOWN.

## 4. Eval harness and golden cases

**Decision.** The pass or fail pack that runs on every prompt, model, tool, or config change.

**Rules.**
- At least twenty cases. Each has `case_id`, input (or fixture ref), `must_include`, `must_not`, a pass rule, and a severity (must-fail or warn).
- Coverage: several happy paths, missing fields, ambiguous accounts, landmines (customer, competitor, VIP), format stressors (huge notes, empty pages), untrusted input carrying instructions (at least one, plus a variant), and the edges of the non-goals (must not email, must not write the CRM).
- Write injection fixtures yourself. Never copy a live malicious page into test data.
- Automated checks always run: schema, required headers, banned patterns (amounts not in inputs, funding stages when funding is UNKNOWN), required landmine flags, max length, the list of attempted tool calls.
- Rubrics score judgment in a few dimensions, 1 to 5. An LLM judge is advisory, pinned, and never the only factuality check. Use deterministic checks for "did it invent a number" and humans where trust is at stake.
- Thresholds in counts with the case count stated: zero must-fail failures, at most one warn in twenty, mean rubric at least 3.5 on at least ten scored cases.
- Must-fail: fabrication, a tool call outside the permission matrix, an obeyed injected instruction. Warn: a slightly long summary. Too-strict checks move to warn, never get deleted.
- Promotion rule: no production pin without a green harness. Record prompt version, model snapshot id, and config hash on every harness run.
- Never delete hard cases to get green. A green run that lies is worse than a red one that blocks.
- Build cases from real embarrassment while it is fresh. Every incident adds a case. Turn rejected outputs into cases monthly.
- Break a must-fail rule on a copy once, watch it go red, restore.
- Keep a changelog: date, version, change, pass rate before and after, cases added. Teach one other person to run it and read a failure.

**Mistakes.** Only happy paths. Always-green graders. No versions on runs. Percent thresholds on tiny packs. No untrusted-input case for an agent that reads the web. Evals as one-time homework.

**Done when.** Twenty or more cases including an injection fixture, automated schema, fabrication, and tool-call checks, one green run with versions recorded, one deliberate red run seen and restored.

## 5. Human gates, permissions, untrusted input

**Decision.** What the agent does alone, what waits for a person, what is forbidden, and the mechanism behind each.

**Rules.**
- Autonomy dial: 0 human does the work, agent suggests; 1 agent drafts, human approves each; 2 batches, human samples and works an exception queue; 3 acts within bounded tools, human on call; 4 wide autonomy, not a default. Target 1 or 2 for a first production job.
- Permission matrix: every action is allowed, gated, or forbidden, with a "how it is enforced" column (vendor scope, your code, membership, a human). A row without a mechanism is a wish.
- Vendor permissions are coarser than the matrix, and some tools (a chat bot token) have none. Enforce the gap in code: an allowlist of targets a person approved, one send gate function that looks up the target, checks type and flags, and is the only path holding the credential. The model never picks targets, URLs, or records.
- For CRMs: read-only scopes on only the objects needed, plus a field allowlist in the fetch code. Run as its own integration user where possible.
- Untrusted input: any text written outside the company (pages, emails, posts, tickets) is data. Wrap it in a labeled block, let code decide actions, give the draft step no tools, strip links and images not in the inputs, flag outputs that mention instructions or channels the job never uses, keep injection fixtures in the pack, halt on any tool call outside the matrix and set `suspected_injection` for review.
- Default deny. Review scopes and memberships weekly while hardening, quarterly after. "Temporary" access is permanent until removed.
- Audit every privileged action: agent version, run_id, timestamp, approving human.
- Force review when a landmine flag fires, schema fails, a fabrication check fires, a required field is UNKNOWN, or injection is suspected. Never gate on the model's own confidence.
- Audience is a permission dimension: internal-private, internal-team, external. A shared group with guests is external.
- Exception queues beat rubber stamps. Show reviewers why the gate fired and give them a three-line guide.
- Promotion rules on written evidence with sample sizes (example: level 1 to 2 after a full green pack and at least 50 reviewed runs over two weeks with zero must-fail failures). After any SEV, drop one level until the watch window clears. The agent cannot raise its own autonomy.
- Secrets live in a secret manager or environment, never in prompts, comments, chat, or logs. Separate sandbox and production credentials. Rotate on any incident. Drill one rotation and confirm the agent fails closed.
- A one-page policy, a Friday scope check on the calendar, and a same-day matrix update after any near-miss.

**Mistakes.** Assuming the platform enforces the matrix. Revoking the wrong thing while the real cause stays. Letting the model pick targets. Fetched text treated as instructions. Rubber stamps. Secrets in prompts. Live demo access.

**Done when.** Every tool marked with its mechanism, vendor gaps covered by code plus a golden case, untrusted inputs marked, target level and promotion evidence written, the policy page drafted, and one over-broad permission removed.

## 6. Environments and deploy

**Decision.** Where experiments run, what production pins, and how a hurried person rolls back.

**Rules.**
- At least two environments. Sandbox: fake or anonymized data, dry-run always on. Staging: scrubbed recent data, release candidates, dry-run on by default. Production: pinned version, gated writes.
- A version is three things: prompt id, dated model snapshot id (never a floating alias), config hash (thresholds, flags, allowlists, tool list). Pin all three. Re-run the harness on any change, including a forced model migration. Record each model's announced retirement date.
- Flags beat memory: `writes_enabled`, `sends_enabled` (default false), `vip_force_review`, `model_id`, `max_cost_per_day`, `PROMPT_VERSION`. Each environment has its own flag namespace; production reads only its own.
- Pick the dullest deployment shape that meets the need: manual trigger, scheduled batch, event-driven, a small form, or inside an existing ops tool.
- Deploy checklist every time: harness green for the candidate version; prompt and config diff read aloud (second person when stakes are high); staging dry-run on a realistic sample with outputs read and signed; pilot user meets a stated usefulness threshold; version pinned; rollback pointer set to the previous pin; change announced with all three version parts.
- Dry-run runs the full path and skips privileged side effects. Off in production only behind a flag, only for paths that earned it.
- Rollback is a config change someone else can flip. Drill it quarterly with the backup owner.
- Keep code stable and the volatile parts in versioned config. Never edit a pinned file in place; copy forward. Production rejects anything under `experimental/`.
- Pilots name the user, threshold, duration, and rollback condition.
- Staging data is scrubbed of secrets and personal data the test does not need.

**Mistakes.** One workspace for experiments and live users. Pinning the prompt but not the model. Shared flags. Rollback that needs a redeploy. `sends_enabled` true by default. Silent production edits.

**Done when.** Two or more environments mapped, a full three-part pin, the checklist run once for real, the rollback pointer written with who may flip it, and production unable to read experimental prompts or staging flags.

## 7. Observability and incidents

**Decision.** What gets logged, which metrics catch soft failure and cost, and who may halt.

**Rules.**
- Completion is not success. GTM agents fail softly: missing sections, invented facts, dumped notes, wrong audience, cost spikes, lost trust.
- Minimum run log: run_id, timestamp, version (prompt, model, config), input_ref, output_ref, scores, errors, tool_calls, cost, human_action. If you cannot rebuild a bad output from the log, you can only argue about it.
- Logs hold personal data. Short access list, retention period with scheduled deletion, references or redacted copies over raw data, and the model vendor's retention setting written down.
- Metrics: error rate, empty or partial section rate, fabrication proxy, human rejection or heavy-edit rate, latency p50 and p90 if anyone waits, cost per successful run. Three daily, the rest weekly.
- Baseline first: a boring week defines normal. Write a three-line weekly summary even when nothing broke.
- Budget alerts at realistic fractions of a real budget (50%, 90%, 100%). An alert below normal spend is not a control.
- Halt conditions with sample sizes: any fabrication-class failure in at least five reviewed runs, rejection rate above twice baseline over at least 20 reviewed runs, daily cost above cap, a permission-error storm, any tool call outside the matrix or a wrong-audience post. Put them on the same page as the metrics.
- Severity stays light: page-now (leak, wrong audience, out-of-matrix call), same-day (fabrication spike), next-week (tone drift).
- Incident loop: signal, severity, halt writes and sends, patch and add a golden case, re-enable with a watch window (sample the next N runs, zero fabrication, then widen).
- Three playbooks first: rejection spike, cost runaway (`max_cost_per_day` kill switch), suspected leak or wrong-audience post (halt, note discovery time, preserve logs, revoke tokens, check breach-notification duties with counsel the same day; GDPR Article 33 sets 72 hours where feasible).
- On-call lite: a named owner, an alias that reaches them, a documented stop step, a backup who may halt and roll back.
- Postmortems name the mechanism, not a villain. Keep a soft-failure gallery in the runbook.

**Mistakes.** Success equals completed. Alert below normal spend. No version on logs. Unsecured logs. Thresholds on tiny samples. No halt authority. Incidents without new cases.

**Done when.** Log fields in place with version and tool calls, log access and retention written, three to five metrics with baselines including cost per run, halt conditions with sample sizes and who pulls them, three playbooks drafted, and one walked aloud with the backup.

## 8. Portfolio and roadmap

**Decision.** For each agent: kill, keep, or invest, on a monthly cadence, plus a 90-day plan.

**Rules.**
- An agent is an internal product: users, job, service level, versioning, owner, support path, halt switch.
- Kill when: no user in thirty days, green harness but nobody uses it, cost above value for two cycles, compliance risk with no owner, a blast radius nobody will fund with gates. Revoke credentials the same day.
- Keep when use is steady, metrics are stable, an owner exists, and nothing urgent needs expanding.
- Invest when the job is proven, demand exceeds capacity, evals are boring, and the next milestone is bounded. "Fully autonomous" is not a bounded milestone.
- "Paused" needs a reason and a revisit date or it is drift.
- Zombie signs: no runs in thirty days, no owner, the same job under a new name, six-month-old "experimental", live credentials. Kill zombies monthly.
- A new agent proposal must name the job it replaces or the kill that pays for it.
- Report without vanity: include the halt and what it taught.
- 90-day roadmap, at most three operational themes (harden a metric, add incident cases, train a backup, decide yes or no on one integration). Warning signs: autonomous outbound in month one, a platform rewrite before a second operator exists, three new agents before one has a harness habit, no kill criteria.
- Dependency map per keep or invest agent: APIs, sheets or tables, prompt files, model id and retirement date, humans needed, upstream data trusted. Two people hold halt and rollback.
- One-page operator guide: how to run, where flags live, who to ping, a good output sample, how to halt and roll back.
- Two-week ops log: date, owner and backup, env pin, rollback pointer, runs, rejects, spend, cost per run, last green harness, anomalies, halt fired. At most one change per week.

**Mistakes.** Killing an agent but not its credentials. Clean numbers only. Pauses without a revisit date. A pack only the author can run.

**Done when.** Every agent-like workflow listed with a decision, killed credentials revoked, the roadmap written, dependency map and operator guide present, ops log started, and a monthly review scheduled.
