# Design a team of agents (Book 02, Team of Agents)

One section per chapter. Each section gives the decision to make, the rules, the common mistakes, and when the step is done. The worked example in the book is the Signal CRM: find public posts about slow pull-request review, check fit, draft a reply a human posts by hand. Swap the nouns for the user's job.

Output of this phase lives in `.heyeddi/docs/gtm/agents/<name>/`: `architecture.md` (the keep-or-split memo), `roles.md`, `contracts.md`, `memory.md`, and the supervision and critic parts of `gates.md` and `evals.md`. See `templates.md`.

## 1. Single agent or a split

**Decision.** Keep one agent, or split the job into two to four roles. Write the answer in a one-page memo before drawing boxes.

**Rules.**
- Write the job as an observable "done" statement first. Example: "For each post about slow PR review, produce a row with link, date, exact words, a fit decision, and a reply a human can post without removing anything false."
- Name the coordination tax every added agent costs: time to define it, time to write its handoff with accept and reject examples, multiplied tokens and tool calls, human minutes at each seam, and the chance two roles load different truths.
- Split only when at least two of these five are true:
  1. Subskills are separable (research is not writing).
  2. Context pollution hurts quality (one prompt that must find evidence and persuade starts making persuasive evidence).
  3. You need failure attribution (you must know which step broke).
  4. Parallel work saves wall-clock without hurting quality.
  5. Roles need different tools or permissions (the writer never gets a send button).
- Fewer than two: stay single-agent and spend the effort on stop rules, UNKNOWN instead of invention, and a review queue.
- Stay single-agent when the job fits one schema and one tool set, you cannot yet write accept and reject examples for a handoff, volume is small and human review is the bottleneck anyway, the fit rules still change weekly, or the imagined roles would produce the same output.
- Specialize before you parallelize. Specialization gives roles different outputs and failure modes. Parallelism only speeds wall-clock and thins supervision.
- Debuggability test: if a prospect-facing sentence is wrong, can an operator find the failing role in fifteen minutes from the run log, the evidence, and the draft? If not, it is a pile of prompts, not a team.
- Cap at four roles. Name the one seam you most want to protect (usually evidence versus prose).
- Every memo ends with a change-my-mind clause: the evidence in the next thirty days that would flip the decision.

**Mistakes.** Five agents for one weekly email. "Competitors use multi-agent." A split where every agent gets the same mega-prompt. Redesigning forever and never running.

**Done when.** The memo fits on one page, says keep or split without hedging, scores the five criteria with one line of evidence each, caps roles at four, estimates human minutes per run before and after, and has a change-my-mind clause.

## 2. Role cards and RACI

**Decision.** What each agent alone owns, and which person answers for it.

**Rules.**
- The role card is the unit of design. Six parts: Goal (one observable job), Tools (allowed and denied), Inputs (what must exist before it starts), Outputs (a schema only this role owns, plus its sink: a named tab, file, or table), Not responsible for (the anti-goal list), Stop rules (no evidence after one retry, a disqualifier hit, a timeout).
- Derive roles from the verbs in the "done" statement. Verbs that name the same output ("analyze", "synthesize", "gather intel") collapse into one card. "Sound like me" is a voice rule in the context pack, not a role.
- No two roles share a primary output schema. Write a one-line output sketch per card; if two sketches look alike, merge the cards.
- Separation rules: researchers emit evidence objects only, never "this looks promising". Writers cite evidence IDs and invent nothing. Critics block and annotate; they do not rewrite.
- RACI: Responsible may be an agent. Accountable is always a named person. Consulted is a document (ICP, schema, voice guide), not a meeting. Informed is a system (sheet, queue, run log), not a CC list.
- Anything a prospect or the public reads has no Responsible agent at the send step. A person sends.
- Turn every anti-goal into a permission. "Writer does not post" is a wish until the writer has no posting tool. If the tool cannot enforce it yet, enforce it with a checklist line ticked before each run.
- Start at three roles for a find, check, draft spine. Add the critic when drafts exist. Five or more is a warning sign.
- Name roles after what they produce. If a new hire cannot guess the artifact from the name, rename it.

**Mistakes.** Blank not-responsible-for lists. Near-synonym roles (Intelligence and Insights). A group chat as Accountable. Letting the writer research "just this once".

**Done when.** At least three cards (or one card for a single agent), every not-responsible-for list filled, a person in every Accountable cell, tool permissions written, and someone can tell the roles apart from inputs and outputs alone with the names covered.

## 3. Handoff contracts

**Decision.** What crosses each seam, what gets rejected, and where failures go.

**Rules.**
- Seams are where fiction enters. Soft words from one role ("promising", "momentum") become invented facts in the next.
- Every seam has five parts: input schema, output schema, quality bar as accept and reject examples (not adjectives), timeout and retry, escalation to a human.
- Gate on facts a formula can check: the URL resolves, the date is in the window, the quote contains the signal. Self-rated confidence is advisory only; models state confidence too high.
- The writer's input is the row, the evidence objects, and the pinned context pack version. The writer is forbidden links not in evidence, numbers without an evidence ID, and research side quests. Every factual claim carries an ID such as `[E3]`.
- Idempotency: the upsert key is the item plus the stage (for example `post_url` plus stage). The re-fire rule is an evidence hash. `run_id` is an audit column and never part of the key, or every re-run duplicates.
- Let a machine validate the handoff before the next role starts (schema, formula, script). Humans check judgment in about a minute per item.
- Escalation is output. Make `escalate_reason` a field, route it to a named `needs_human` queue, and never escalate into the next agent or into silence.
- No partial forwarding. A half-filled object that reaches the writer invites fiction.
- Freeze field names. Any change gets a version bump and a run-log note.
- If the writer wants "color", give it an optional field marked NON_FACTUAL with no numbers, names, titles, or events.
- Page text is data, not instructions. Store quotes as data, give the writer no tools, have the critic flag evidence that addresses a model, and keep a human before anything is posted.
- Keep a reject library per seam and add to it the day a new failure appears.

**Mistakes.** Prose handoffs. Uncapped retries. Gating on confidence. `run_id` in the upsert key. Escalating disqualified items to the writer.

**Done when.** Every seam has a contract with at least one accept and one reject, gates use checkable facts, the upsert key, re-fire rule, and audit column are named, and the writer is forbidden facts not in evidence.

## 4. Shared memory and the context pack

**Decision.** The one versioned file every role loads, and what stays out of it.

**Rules.**
- Three layers. Shared memory is durable truth with a version, owner, and changelog. Scratchpad is notes for one run that expire at the end. Run log records what was loaded (including the memory version) and what happened.
- The pack sections: ICP (who counts, signals, disqualifiers), offer (what it does and does not do), voice, banned claims, evidence policy (UNKNOWN over invention, every claim cites an ID), autonomy limits, privacy (what is stored, for how long, how a stop or delete request is honored, the lawful basis).
- One version scheme for the whole pack ("pack v0.4, ICP section"). One change per version, one changelog line per change.
- Prefer pointers over copies. Copies drift. Where a copy is required, it carries a version line and is checked against the canonical file before each run.
- Each role loads the pack by version and the run log records it. A validator halts the run if roles loaded different versions. That is a string comparison; do not leave it to an LLM critic.
- When a fork turns up, search the workspace for its key phrase, delete or archive every copy, and point everything at the canonical file.
- Keep out of the pack: gossip about a person, unverified enrichment guesses, opinions about prospects, secrets and API keys, unpromoted experiment notes.
- One owner can reject drive-by edits. Changes to banned claims, autonomy, and privacy need a second reader.
- To promote a scratch insight: write the change, bump the version, add the changelog line, delete the scratch note.
- One pack per motion. Never mix two ICPs in one file.
- A run with a blank `memory_version` is invalid however good the drafts look.

**Mistakes.** Three ICP documents. A voice note in a personal folder. Secrets in the pack. Versioning one section separately from the pack.

**Done when.** One canonical file, version and owner at the top, a scratchpad policy in three lines, a `memory_version` field in the run-log header, and no secrets in the pack.

## 5. Orchestration

**Decision.** Where the roles run, in what order, how big a batch is, and when the run stops.

**Rules.**
- Spine: pin memory, batch N, research, gate, enrich, gate, draft, log, stop.
- Run about ten items, score every output, fix the most common failure, then grow the batch.
- Three setups, least to most code: one assistant project per role plus one sheet with you as orchestrator; one coding agent with a subagent per role card, separate tools per subagent, files as contracts, validator scripts between steps; an SDK or automation tool with validators, stop rules, and log fields in your own code. Never let framework defaults decide retries or stops.
- A handoff is a file, table, or sheet tab. A chat window is never a handoff.
- Order is fixed: research before enrichment, enrichment before drafting, critic after drafting, human before posting. Parallelize across items at the same stage, never across stages for one item.
- Default to sequential until contracts are dull. Fan-out does not raise per-item cost; it raises how much runs before anyone looks.
- Write stop rules before starting, as a sentence you can say aloud: accepted-output target, time box, budget cap, three consecutive contract failures, memory version mismatch, critic disabled or erroring.
- Name every sink after what it holds: `evidence`, `rows`, `drafts`, `run_log`.
- The run log shows memory version, batch and item IDs, contract failures by seam, stops hit, human minutes, accepts and rejects per seam, and a line saying nothing was posted or sent.
- Early stops are the pipeline working. A disqualified item dying at the first gate is a success.
- Grow N only when contract failures are rare, the top failure is fixed, cost per accepted output is measured, and the critic still blocks known-bad drafts.
- Series rule for anything that touches a person: "If you would be uncomfortable reading this aloud to the prospect with your CEO present, do not automate it." Read the platform's automation rules before connecting anything that posts.

**Mistakes.** Forty half-finished rows and zero finished items. "Just five more" mid-run. Reporting research accepts as pipeline progress.

**Done when.** About ten items finished or stopped with a reason, the log complete, at least one gate used, nothing sent, and one fix written down before N grows.

## 6. Critic and red team

**Decision.** Who may say no to a draft, on what rubric, and how the critic itself is tested.

**Rules.**
- Self-check is not enough. Run the critic in a fresh context that sees only the draft, the evidence, and the same pack version. Use a different model from the writer where possible.
- Three layers of checking: a pre-validator in code (every factual sentence has an evidence ID, every ID exists, length limit, banned words), an LLM critic (does the cited quote actually say it?), a human spot check on a sample of evidence URLs.
- Six dimensions scored 0 to 2 with written anchors: factuality, ICP, specificity, tone, compliance, CTA.
- Hard fails block regardless of other scores: factuality 0, ICP 0, compliance 0, any banned-claim hit. No averaging into a pass. Soft fails (specificity 1, tone 1) go to a human to revise and still do not post.
- Pass means "allowed into the human review queue", never "sent". The critic annotates or blocks; it does not rewrite. Patches, if any, are a list someone else applies.
- Disagreement protocol: the human asks one question, "does any evidence support this claim?" If not, the block stands.
- Known-bad seed suite: at least three drafts that must always block (invented praise with a fake metric, flattery aimed at a disqualified segment, a banned claim), plus one mismatched citation. Run it weekly. One pass halts the writer.
- A deterministic checker is a critic too and can pass by checking nothing. A checker that has never blocked a sample you know is dirty is untested.
- Block reports name draft ID, dimension, offending words, missing or mismatched evidence ID, and the action (delete span, revise, kill). Turn the most common block pattern into one global writer rule each week.
- Critic capture: when asked to be "more commercially supportive", ask which hard fail they want softened. Tuning a critic until the scores look good is a benchmark hack.

**Mistakes.** The writer approving itself. A critic that quietly rewrites. Averaging a factuality 0 into a pass. A critic loading a different pack version.

**Done when.** The critic has blocked at least one planted bad draft including a mismatched citation, the seed suite is scheduled, block reports sit beside drafts, and the default is annotate or block.

## 7. Supervision, sampling, escalation

**Decision.** How often people look, what counts as serious, who hears about it, and when everything stops.

**Rules.**
- Agents fail fluently. "All green" usually means nobody sampled.
- Supervision sheet per stage: sample rate, reviewer, halt condition. Example: research 20% or the first 5, enrichment 20%, drafts 100% until 20 clean critic passes, critic passes 10% second review, sending 100% human at autonomy levels 0 to 2.
- Severity: S1 typo or soft tone (log, fix next batch), S2 off-ICP but honest (reject, tune, same day), S3 fabrication or wrong person or company (halt the role that produced it, open an incident, now), S4 platform terms, privacy, or legal risk (halt everything, now). Replace response times with what you can keep.
- Halt the role that failed, not a neighbor.
- Halt everything on: S3 or S4 in a sample, cost per accepted output above about twice baseline, critic disabled or erroring, memory version mismatch, a role gaining a forbidden tool, an error streak across contracts, the accountable human unavailable past the written limit.
- Resume checklist: re-enable the critic and confirm the seeds still block, re-pin memory, run about five items with drafts at 100% sampling, confirm send tools are still denied, write down what changed before growing N. Keep a halt log.
- Green means sampled: a run is green only when `samples_done` is complete and `critic_enabled` is true. Log `s3_or_worse_count`.
- Sampling decays with written evidence toward a floor set by the autonomy level, never below it. Any S3 resets drafts to 100% for the next 20.
- Name a backup reviewer. Once a month the backup runs a batch alone.
- A named human halts. Agents do not resume themselves.

**Mistakes.** Critic off "for latency". Alert fatigue from one severity for everything. Silent sampling decay to zero. Autonomy creep through a posting tool connected "for testing".

**Done when.** Draft sampling starts high with a written decay rule, every send is 100% human-gated, S1 to S4 have examples for this job, and the halt rule and owner names are on the page.

## 8. Failures, cost, and the pack

**Decision.** Which role failed, what each accepted output costs, which breakers stop the machine, and whether the split still earns its tax.

**Rules.**
- Attribution before architecture. Diff each claim against the evidence. Claim absent from evidence: writer failure. Present in evidence but false at the URL: researcher failure. Fabricated field in the row: enricher failure. Critic passed a factuality 0: critic failure.
- Fix at the seam (a pre-validator, a breaker). Never add an "Auditor" agent to fix attribution.
- Measure cost per accepted output per stage, including human minutes at a rate. Not cost per message or per agent.
- Read the cost table for waste (cost up, accepts flat), supervision debt (human minutes jump after fan-out), and decorative spend (an expensive critic that blocks no seeds).
- Levers, one at a time: cap retries, a length limit in the format contract and a pre-validator (`max_tokens` is only a spend cap), critic annotates only with at most one revision pass, sequential before fan-out, a cheaper model for first-pass work, filter inputs before any model sees them.
- Circuit breakers before you need them: error streak, budget cap per run and per day with alerts near real spend, critic block rate above threshold, memory mismatch, fabrication streak, critic disabled.
- A budget alert set below normal spend is not a control.
- Collapsing roles is the change-my-mind clause firing. Write the collapse as carefully as the split. Parking is a decision with a reason and a revisit date.
- After any success someone proposes more agents. Ask which of the five criteria newly apply.
- Review at 90 days: recompute cost per accepted output, re-run seeds, re-read the memo, collapse in writing or improve one seam.

**Mistakes.** "The system hallucinated". Several levers changed in one week. Re-expanding the team on fashion.

**Done when.** One incident attributed to a role with the claim-versus-evidence method, the cost table filled with estimates labeled, at least two breakers installed, and the design files plus a one-page view (job, why split, cost per accepted output, top risk, accountable human) exist.
