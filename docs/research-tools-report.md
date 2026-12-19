# Research tools report: what to wrap, and what else is worth having

**Date:** 2026-12-19 · **Status:** approved; built in this PR as `heyeddi-gtm-research`, `heyeddi-gtm-pricing`, the `tools` key and `skill_packages.py tools`

Facts come from public pages and review sites read today. Where sources disagree or I found nothing, the line says so. Prices and free tiers change: check the vendor page before you sign up.

## 1. The six tools from the video

| Name you heard | What I found | Account and cost | Verdict |
|----------------|--------------|------------------|---------|
| Gojiberry | Intent-lead tool for LinkedIn. Finds people who match signals, runs outreach from LinkedIn senders. | One public plan at $99 a month. Trial terms differ by source: 7 days, 14 days, or 50 credits ([G2](https://www.g2.com/products/gojiberryai/pricing), [Salesforge](https://salesforge.ai/blog/gojiberry-ai-review)). | Not free. Copy the method (intent signals from public pages) and skip the tool. Its LinkedIn sending is outside our rules. |
| Tesseract | A web search for a Claude skill or AI tool by that name found nothing; it returned last30days and similar research skills. The well-known Tesseract is the open source OCR engine. | Free, local, no account. | Probably misheard or a niche tool. Use the OCR engine to read text in ad and video frames. If you remember the creator or the video, I can look again. |
| Play add | Almost certainly [Playad](https://playad.ai): AI that plans and runs paid ads on Meta, Google, TikTok, with a competitor library. | Freemium. Free tier limits not confirmed. Paid from about $39 a month on directory listings ([theresanaiforthat](https://theresanaiforthat.com/ai/playad/)). | Optional account for the ad library only. We do not run ads from it. |
| Spygrass | No match. Closest is Spyglass, a creative intelligence platform for ads, organic content, and landing pages ([moge.ai](https://moge.ai/product/spyglass)). | Pricing and trial not found. | The job is covered free by Meta Ad Library, Google Ads Transparency Center, and TikTok Creative Center. Confirm the name before any signup. |
| Video database as social strategist | Closest match is Virlo: a database of 40M+ viral short videos, with an API and 17 free open source skills that run in sample mode without a key ([Virlo](https://virlo.ai/free-claude-skill)). | Plans from $49 a month with a 7-day trial. Some API endpoints are free. A grant gives free access to students and researchers. No free API tier confirmed ([Virlo](https://virlo.ai/developers)). | Wrap the free skills and the trial key. Our own outlier script covers the rest from public videos. |
| Stefan brain for copywriting | Stefan Georgi's RMBC method (Research, Mechanism, Brief, Copy). A third-party package of 44 skills built on it exists. I could not verify who owns it ([pkgstats](https://www.pkgstats.com/pkg:dtcmarketingskills)). | The method is public in outline. His course is paid. | Do not install the unverified package. Build the method as `reference/copy-brief.md` (written, in our own words). |

**Cost summary:** nothing here needs money to be useful. Gojiberry, Virlo, and Playad give value only past a trial, and our free routes cover the same jobs.

## 2. What each one would do for you

| Job | Where it plugs in | Output |
|-----|-------------------|--------|
| Intent signals | `heyeddi-gtm-leads`, `heyeddi-gtm-outbound` | Companies and people with a dated public reason to talk, as unverified rows for review |
| Competitor ads | `heyeddi-gtm`, `heyeddi-gtm-content` | Angles per competitor with counts, gaps nobody covers, at most 5 tests |
| Video outliers | `heyeddi-gtm-content`, `heyeddi-video` | Which videos beat their account's median, why, five posts to make |
| Copy brief | `heyeddi-gtm-content`, `heyeddi-gtm-outbound` | Reader words, mechanism, proof, objections, claim map |
| OCR | competitor ads, video frames | Text from images for the notes |

Drafted already in this worktree: `skills/heyeddi-gtm-research` (SKILL.md, six references, `outliers.py`, checker). Nothing is committed.

## 3. Accounts and logins

Your message allows logins where a free tier needs one. I would change my first draft ("public pages only") to this:

| Kind | Rule |
|------|------|
| No account (ad libraries, Google Trends, Wayback Machine, last30days public sources) | Use freely. |
| Free account you create (Virlo trial or grant, Playad free tier, Ahrefs Webmaster Tools for your own sites) | Allowed. You sign up and sign in. I use the browser session or an env var name you put in `stack.json`. I never see, copy, or store a password or key. |
| Paid | Not started. Listed with price and what the free route gives. You decide. |
| Anything that sends, posts, follows, likes, connects, or DMs | Never, with or without an account. A person does it. |
| Reading other people's private data through your login | Never. Only items that also have a public URL. |

## 4. How `stack.json` would know

New top-level key `tools`, one entry per tool. Each has the job it does, whether an account is needed, its state, and the name of the env var that holds the key. Values never go in the file.

```json
"tools": {
  "meta-ad-library":   {"job": "competitor-ads",  "account": "none",        "state": "ready"},
  "google-ads-transparency": {"job": "competitor-ads", "account": "none",    "state": "ready"},
  "tiktok-creative-center":  {"job": "competitor-ads", "account": "none",    "state": "ready"},
  "last30days":        {"job": "market-voice",    "account": "none",        "state": "ready"},
  "tesseract-ocr":     {"job": "ocr",             "account": "none",        "state": "installed"},
  "virlo":             {"job": "video-data",      "account": "free-trial",  "state": "not-signed-up", "key_env": "VIRLO_API_KEY"},
  "playad":            {"job": "competitor-ads",  "account": "free-tier",   "state": "not-signed-up"},
  "ahrefs-webmaster-tools": {"job": "seo",        "account": "free-tier",   "state": "not-signed-up"}
}
```

- `heyeddi` reads `tools` at session start, like `connectors`, and routes a request to a tool whose `state` is `ready`.
- A tool in `not-signed-up` makes the skill write one line under Needs you: the signup link and the one thing to do. It then uses the free route.
- A check (`skill_packages.py tools`) lists each tool, its state, and whether the env var is set. It prints `set` or `unset`, never the value.
- A `docs/stack-json.md` row and a test for the check go in the same change.

## 5. Other skills and tools worth having, by area

Everything marked "free" is a free open source repo or a free tier. Star counts and install numbers in the roundups differ, so I do not quote them. Read each repo's license and README before installing.

| Area | Have already (installed or in the hub) | Worth adding | Gap |
|------|----------------------------------------|--------------|-----|
| GTM and positioning | `heyeddi-gtm` and its five skills; `last30days` | None needed | None |
| Marketing and content | `heyeddi-gtm-content`; plugin skills `marketing:*`, `small-business:content-strategy`, `social-content-engine` | [coreyhaines31/marketingskills](https://claudemarketplaces.com/skills/coreyhaines31/marketingskills/pricing-strategy): about 51 skills including copywriting. Free, with paid sponsors disclosed. Read before use. | Copy craft beyond our brief |
| Pricing | Pricing sits inside `heyeddi-gtm` offer work | `pricing-strategy` in [thatrebeccarae/claude-marketing](https://www.skills.sh/thatrebeccarae/claude-marketing/pricing-strategy) or `marketingskills`; [alirezarezvani/claude-skills](https://skillmd.pages.dev/blog/best-free-claude-skills-github) | **Gap: no pricing skill.** I would build `heyeddi-gtm-pricing` from evidence, not install one blind. |
| Competitive analysis | `marketing:competitive-brief`, `sales:competitive-intelligence`, `product-management:competitive-brief` (all installed) | [AgriciDaniel/claude-ads](https://tessl.io/registry/skills/github/AgriciDaniel/claude-ads/ads-competitor/review) `ads-competitor`; alirezarezvani Competitive Intelligence Tracker | Ad angles and a comparison matrix: our new skill covers ads |
| Research | `last30days`; `anthropic-skills:deep-research` | [ScrapeCreators social-media-research-skills](https://scrapecreators.com/skills): outlier posts, comment mining, ad libraries. Needs a ScrapeCreators API key, free credit not confirmed. | Cross-platform video data without our own CSV |
| Video and social | `heyeddi-video`, `heyeddi-images`, Metricool connector | [Virlo free skills](https://virlo.ai/free-claude-skill) in sample mode; [bradautomates instagram-research](https://skills.sh/bradautomates/head-of-content/instagram-research), which needs an Apify token and a Gemini key | Real view data per account |
| Websites and SEO | `heyeddi-site-visibility`, `small-business:seo-ai-visibility`, Ahrefs and Similarweb connectors (sign-in needed) | `AgriciDaniel/claude-seo`, `aaron-he-zhu/seo-geo-claude-skills` ([roundup](https://ryandoser.com/best-github-repos-for-marketing/)) | Mostly covered. Add only for backlinks and keyword data. |
| Product | `heyeddi-product`, `heyeddi-intake`, `product-management:*` | None | None |
| Coding | `engineering-excellence`, `pre-merge-gate`, `superpowers:*`, `engineering:*`, `security-review`, AWS and GCP skills | None | None |
| Sales data | `sales:*`, Apollo, Clay, Lusha, ZoomInfo connectors (all need your paid accounts) | Not free: leave off | Skip |

Free data sources, no account: [Meta Ad Library](https://www.facebook.com/ads/library/), [Google Ads Transparency Center](https://adstransparency.google.com/), [TikTok Creative Center](https://ads.tiktok.com/business/creativecenter/), Google Trends, Wayback Machine, public job boards. Free with an account: Google Search Console, Ahrefs Webmaster Tools (your own sites only, per a [Semrush comparison](https://semrush.com/blog/competitor-analysis-tools/)). Similarweb: free scope not confirmed.

## 6. What I would build, in order

1. **`heyeddi-gtm-research`** (drafted): market voice, competitor ads, video outliers, intent signals, copy brief. Update its rules for free accounts as in section 3.
2. **`tools` in `stack.json`** with the check and docs row (section 4).
3. **`heyeddi-gtm-pricing`**: a pricing skill with the same free-source method (competitor price pages with dates, Wayback history, buyer words about price). Evidence in, a recommendation out, never an invented number.
4. **Adopt, do not copy:** list `marketingskills`, `claude-ads`, and Virlo's free skills under `skill_packages.py suggest` as other publishers' plugins worth installing next to the `gtm` package. That is a data file change, not new code.
5. **Tests:** `outliers.py` unit tests, the checker, the `tools` check, and the package and registry tests that count skills.

## 7. Open points

| Point | My default if you say nothing |
|-------|-------------------------------|
| Which names are right: Spygrass, Tesseract | Treat as Spyglass and the OCR engine, as above |
| Sign up for Virlo, Playad, Ahrefs Webmaster Tools | I list them as `not-signed-up` and use the free route. You sign up when you want them. |
| Build the pricing skill | Yes, as step 3 |
| Install other publishers' skills | Suggest only. You install. |

Reviewed by me against the sources above. Not verified: free-tier limits for Playad and Spyglass, Gojiberry's trial length, ScrapeCreators free credit, Similarweb's free scope.
