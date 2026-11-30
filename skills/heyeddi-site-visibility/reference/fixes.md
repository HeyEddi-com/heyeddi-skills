# Fixes by finding

Work in this order. Each finding id matches `site_audit.py` output. Fix in the source, rebuild, audit the build again.

## 1. Crawlers blocked

- `robots-blocks-search`, `robots-blocks-ai-answers`: remove the `Disallow: /` that covers the bot. A minimal file that allows everyone:

  ```text
  User-agent: *
  Allow: /

  Sitemap: https://example.com/sitemap.xml
  ```

- `robots-blocks-ai-training`: leave it if the owner chose it. Write the choice in `.heyeddi/docs/gtm/site/` so nobody reverts it.
- `robots-missing`: add `public/robots.txt` (Vite and Quasar copy `public/` to the build root).
- `noindex`: remove the robots meta tag, or the `X-Robots-Tag` header in the hosting config (`firebase.json` headers, `netlify.toml`, `vercel.json`).

## 2. Content only appears with JavaScript

`needs-javascript`, `spa-without-prerender`. Most AI crawlers read the raw HTML only.

- **Quasar:** build the marketing site in SSG or SSR mode (`quasar build -m ssr`, or a prerender step for public routes). Keep the signed-in app as SPA if it is a separate entry.
- **Plain Vite and Vue:** `vite-ssg` renders each route to HTML at build time. Use `useHead` from `@unhead/vue` for per-route title and meta.
- **Nuxt, Astro, VitePress:** already prerender. Check the route is not marked client-only.
- Verify with `curl -s <url> | grep -c "<a word from the page>"` or `site_audit.py --dir dist`.

## 3. Sitemap

`sitemap-missing`, `robots-no-sitemap`, `sitemap-off-site`, `sitemap-app-pages`.

- Generate at build time from the route list, not by hand: `vite-plugin-sitemap`, `@nuxtjs/sitemap`, `@astrojs/sitemap`, or a small script that writes `dist/sitemap.xml`.
- List only canonical, indexable, 200-status URLs on this host.
- Name it in robots.txt with the full URL.

## 4. Titles, descriptions, canonical

`title-missing`, `title-length`, `description-missing`, `description-length`, `canonical-missing`, `h1-missing`.

- Title: what the page offers, then the brand. 10 to 60 characters. Unique per page.
- Description: who it is for and what they get, 50 to 160 characters. Plain words a buyer would search.
- Canonical: the page's own full URL, without tracking parameters.
- One h1 that matches the title's promise.

## 5. Structured data

`schema-missing`, `schema-invalid`.

- Home: `Organization` (name, url, logo, sameAs links to real profiles) and `WebSite`.
- Product pages: `SoftwareApplication` with `applicationCategory` and `offers` only when the price is published on the page.
- Docs and blog: `Article` or `TechArticle` with `datePublished` and `author`.
- FAQ blocks: `FAQPage` only when the questions and answers are visible on the page.
- Never `AggregateRating` or `Review` without real reviews on the page.

## 6. Sharing cards

`open-graph`: `og:title`, `og:description`, `og:image` (1200x630), plus `twitter:card=summary_large_image`.

## 7. llms.txt

`llms-missing`, `llms-format`. Optional and cheap. At the site root:

```markdown
# Product name

> One sentence: what it is and who it is for.

## Docs
- [Getting started](https://example.com/docs/start): install and first run
- [Pricing](https://example.com/pricing): plans and limits
```

## 8. Page weight

`large-image`, `img-size`, `blocking-script`, `img-alt`.

- Serve WebP or AVIF at display size; set width and height.
- `defer` or `type="module"` on scripts in the head.
- Alt text that says what the image shows; `alt=""` for decoration.
- For real speed numbers, run Lighthouse locally against the built site. Do not run load tests against hosted environments.

## 9. Owner steps (Needs you)

- Verify the domain in Google Search Console and Bing Webmaster Tools, submit the sitemap, and request indexing of the home page.
- Claim real profiles the site links in `sameAs` (GitHub, LinkedIn, X) so assistants can tie them to the site.
- Listings in directories buyers use (marketplaces, review sites, awesome lists) are the owner's call: list candidates, do not submit.
