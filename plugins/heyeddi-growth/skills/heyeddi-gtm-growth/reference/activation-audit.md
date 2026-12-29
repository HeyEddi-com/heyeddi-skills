# Activation audit

Trace the path from signup to first value in the product's code, count what stands in the way, and list the analytics events that exist and the ones that should. Output: `.heyeddi/docs/gtm/growth/activation.md` (template in `templates.md`).

This audit is static: it reads code. For click counts in the running app, hand the traced path to `ux-flow-auditor` (local app, test login). Hosted environments are look-only.

Every finding cites `path:line`. A step you cannot find in the code is marked `[NEED_DATA: ...]`, never assumed.

## 1. Name first value

Read `growth/north-star.md` and `scoreboard.md` when present. Write the activation behavior as one sentence a user does: "runs the first diagnostic on a real job description", "merges a PR that got a review comment". If none exists, propose one from what the product's core job is and mark it as a proposal.

Then find where that behavior happens in code: the API handler, mutation, job or component that produces the value. That location is the finish line of the trace.

## 2. Find the start

Look for the entry points a new user hits:

- **Marketing entry:** landing page CTA links (`href` to `/signup`, `/register`, `/start`, `/get-started`, `/install`), pricing page buttons.
- **Routes:** the router config (`router/`, `routes.ts`, `app/` or `pages/` directories, `urls.py`, `routes.rb`, FastAPI or Express route files). List public routes and the ones behind an auth guard.
- **Auth:** the provider and its setup (Firebase Auth, Auth0, Clerk, Supabase, NextAuth, Cognito, a custom `/auth` handler). Note the sign-in methods offered.
- **Guards and redirects:** `beforeEach`, middleware, `requiresAuth`, `onAuthStateChanged`, server redirects. These decide where a new user lands after signup.
- **Install flows:** GitHub App or OAuth app installs, browser extensions, CLI install docs. For developer tools the install is often the signup.

## 3. Walk the path

Follow the code from the start to first value, one screen or request at a time. For each step record:

| Field | What to look for |
|---|---|
| Step | Route or screen name |
| Evidence | `path:line` of the route, component or handler |
| Required inputs | Form fields with `required`, validation rules (zod, yup, vee-validate, Quasar `rules`, PrimeVue `invalid`), backend validators, `NOT NULL` columns without defaults |
| Optional inputs | Fields that can be skipped. Check whether the UI says so |
| Decisions | Choices the user must make: plan, workspace name, role, template, integration |
| Wall | Login before value, email verification, payment or card, permission or OAuth scope, admin approval, invite-only |
| Wait | Anything that leaves the app or blocks on time: verification email, magic link, approval queue, provisioning, background job, data import, first sync, CI run |
| Empty state | What the screen shows with no data: blank list, sample data, template, a single next action |
| Email | Transactional email sent at this step (verification, welcome, nudge). Find templates and senders (Resend, SendGrid, Postmark, SES, Firebase triggers, Cloud Functions) |

Places onboarding hides: components named `Onboarding`, `Welcome`, `Setup`, `Wizard`, `GetStarted`, `FirstRun`, `Checklist`; flags like `onboarded`, `hasCompletedSetup`, `firstLogin`; empty-state markup (`v-if="!items.length"`, `EmptyState`, "No ... yet"); seed or sample data scripts.

## 4. Count

Sum the path in a counts table:

- **Steps:** screens or requests between start and first value.
- **Required inputs:** total required fields, and the ones that are not needed for first value (candidates to defer).
- **Decisions:** choices the user must make before value.
- **Walls:** each wall and whether value could come before it.
- **Waits:** each wait, with the cause and a time estimate from the code (token expiry, job schedule, queue). Out-of-app waits count double: users leave.
- **Blank slates:** empty states with no template, sample or single next action.

Mark each friction with a kill idea from the playbook: value before the wall, defaults instead of settings, a sample instead of a blank slate, show the payoff early, defer fields, refuse input that cannot produce value.

Pick one friction for this cycle. Rank by how many users hit it times how close it sits to the start. Write the expected change in TTV as a guess, labeled as a guess.

## 5. Find what is tracked

Search for analytics in code and config:

- Libraries: `posthog`, `@segment/analytics`, `analytics.track`, `mixpanel`, `amplitude`, `gtag`, `dataLayer.push`, `plausible`, `umami`, `logEvent` (Firebase Analytics), `rudderstack`, `heap`, a custom `/events` or `/track` endpoint.
- Server-side: event writes to a table, audit logs, webhooks to an analytics service.
- Config: keys in `.env.example`, consent banners, cookie settings.

List every event with its name, properties and `path:line`. Note events fired on the client that a blocker would drop, and events that carry personal data in properties.

## 6. Events that should exist

Compare what is tracked with this minimum set. Use the repo's naming style if one exists.

| Event | Fires when | Why |
|---|---|---|
| `signup_started` | The user opens the signup or install flow | Start timestamp for TTV |
| `signup_completed` | Account or install is created | Separates signup from activation |
| `email_verified` | Only when verification is required | Measures the wait |
| `onboarding_step_completed` | Each onboarding step, with a `step` property | Finds where the path drops |
| `first_key_action` | The first step that touches the core job | Second TTV timestamp |
| `activated` | The activation behavior, named in the north star | Finish line for TTV and the cohort start |
| `core_action` | Each repeat of the core action | Retention curves (`loops.md`) |
| `invite_sent`, `invite_accepted` | Only if a growth loop exists | Shows the loop is real |

Every event carries a stable user or account ID, a timestamp, and the source of the signup (UTM or referrer) on the first event. No email addresses, names or free text in properties. Respect the repo's consent rules.

Mark each row: tracked, tracked under another name (give it), or missing. Missing `signup_started`, `first_key_action` or `activated` means TTV is unknown; say so plainly in the output.

Adding events is a code change. When the request covers it, add them on the feature branch with tests at the layer they touch. Never send test events to a hosted analytics project.

## 7. Write the output

Fill `growth/activation.md` from the template: activation event, path table with evidence, counts, frictions with kill ideas, the one friction for this cycle, the events table, and TTV (measured from data, or unknown with the missing events named).

## Done when

The path runs from a real entry point to the code that delivers first value, every step has `path:line` evidence or NEED_DATA, the counts add up, one friction is picked, and every event in the minimum set is marked tracked, renamed or missing.
