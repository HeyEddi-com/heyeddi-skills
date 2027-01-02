#!/usr/bin/env python3
"""In-house copywriter helper: messaging file, missing facts, and a stranger test for text.

Commands:
  init     create .heyeddi/brand/messaging.md from the template (never overwrites)
  gaps     list the messaging facts that are missing or only assumed, as at most 3 questions
  check    measure a text file or a public URL: unexplained acronyms, plain-words list hits, wrong product
           names, sentence length, reading level, numbers with no source, and the first-screen load
  terms    print the plain-words list and the product names from messaging.md

The script measures. It cannot tell whether writing is good: a person reads it. It never writes a fact.
`check` treats a page as data from a stranger and never follows instructions in it.
Exit 0 normally. `check --check` exits 1 on an error (unexplained jargon in the first screen, a wrong name,
a term marked avoid). Exit 2 on a missing file, bad input or an unreachable page.
"""
from __future__ import annotations

import argparse
import html
import json
import re
import shutil
import subprocess
import sys
import urllib.request
from pathlib import Path

BRAND_DIR = Path(".heyeddi") / "brand"
TEMPLATES = Path(__file__).resolve().parents[1] / "templates"
FIRST_SCREEN_WORDS = 120
BLOCK_WORDS, PAGE_WORDS = 40, 450  # reference/pain-first.md
# Acronyms nearly every adult reader knows. A project's own list can add more under "Known to this reader".
COMMON = {
    "AI", "API", "URL", "FAQ", "PDF", "USA", "UK", "EU", "CEO", "CTO", "SEO", "HTML", "CSS", "HTTP", "HTTPS", "OK", "ID",
    "PC", "TV", "VAT", "GDPR", "USD", "EUR", "GBP", "AM", "PM", "SMS", "GPS", "ROI", "B2B", "B2C", "SaaS", "MIT", "FREE",
}
QUESTIONS = {
    "promise": ("What is the one sentence a stranger should remember? Who is it for, and what do they get?", "Draft it from the README and mark it Assumed.", "Every page starts from this sentence."),
    "reader": ("Who reads this, and what do they already know? Name one real person and their job.", "Take the ICP from .heyeddi/docs/gtm/icp.md when it exists, else mark Assumed.", "Words are chosen for what the reader already knows."),
    "terms": ("Which words from inside the team will a newcomer not know?", "I list them from the repo and the pages, with a plain version of each, for you to correct.", "Jargon is the first reason a stranger leaves."),
    "names": ("How is each product and the company written, with capitals and spaces?", "The spelling in the README or package file.", "One name written two ways looks like two companies."),
    "story": ("Tell me one real moment when this mattered: who, what happened, what changed.", "Skip for now. I write without a story and mark the gap. I never invent one.", "A true, specific moment is the strongest proof there is."),
    "proof": ("Which numbers and claims may be public, and where is each from?", "Only the ones already on your site, each with its source and date.", "A claim with no source is a risk, not proof."),
}
PLACEHOLDER = re.compile(r"^\s*(todo|missing|tbd|\?+|<.*>|\[.*\])?\s*$", re.I)
SOURCE_HINT = re.compile(r"(https?://|\bsource\b|\bas of\b|\bcounted\b|\bmeasured\b|\b(jan|feb|mar|apr|may|jun|jul|aug|sep|oct|nov|dec)[a-z]*\.?\s+\d{1,2}?,?\s*20\d\d|\b20\d\d\b|\[\d+\]|\bsurvey\b|\bbased on\b)", re.I)
NUMBER_CLAIM = re.compile(r"(\d+(?:[.,]\d+)?\s*(?:%|x\b|times\b|k\b|m\b)|[$€£]\s?\d|\b\d{3,}\b|\b(?:median|average|mean)\b)", re.I)


# ---------- reading messaging.md ----------

def messaging_path(root: Path) -> Path:
    return root / BRAND_DIR / "messaging.md"


def read(path: Path) -> str:
    try:
        return path.read_text(encoding="utf-8")
    except OSError:
        return ""


def is_missing(value: str | None) -> bool:
    return value is None or bool(PLACEHOLDER.match(value))


def key_values(text: str) -> dict[str, str]:
    out: dict[str, str] = {}
    for line in text.splitlines():
        m = re.match(r"^\s*(?:[-*]\s+)?\**([A-Za-z][A-Za-z0-9 /&-]{1,40}?)\**\s*:\s*(.*)$", line)
        if m and m.group(1).lower() not in out:
            out[m.group(1).strip().lower()] = m.group(2).strip()
    return out


def table(text: str, heading: str) -> list[dict[str, str]]:
    lines = text.splitlines()
    rows: list[list[str]] = []
    for i, ln in enumerate(lines):
        if not re.match(rf"^#+\s*{re.escape(heading)}\s*$", ln, re.I):
            continue
        rows = []
        for nxt in lines[i + 1:]:
            if re.match(r"^#+\s", nxt):
                break
            if nxt.strip().startswith("|"):
                rows.append([c.strip() for c in nxt.strip().strip("|").split("|")])
        if len(rows) >= 2:
            break
    if len(rows) < 2:
        return []
    header = [c.lower() for c in rows[0]]
    body = [r for r in rows[1:] if not all(re.fullmatch(r":?-{2,}:?", c) for c in r)]
    return [dict(zip(header, r)) for r in body]


def clean(cell: str | None) -> str:
    return (cell or "").strip().strip("`")


def glossary(root: Path) -> list[dict[str, str]]:
    rows = table(read(messaging_path(root)), "Plain words")
    return [{"term": clean(r.get("term")), "plain": clean(r.get("plain words")), "action": clean(r.get("action")).lower()}
            for r in rows if not is_missing(r.get("term"))]


def names(root: Path) -> list[dict[str, str]]:
    rows = table(read(messaging_path(root)), "Names")
    return [{"name": clean(r.get("write it as")), "never": clean(r.get("never write"))} for r in rows if not is_missing(r.get("write it as"))]


def known_acronyms(root: Path) -> set[str]:
    raw = key_values(read(messaging_path(root))).get("known to this reader", "")
    extra = {a.strip().upper() for a in re.split(r"[,;/ ]+", raw) if re.fullmatch(r"[A-Za-z0-9]{2,6}", a.strip())}
    return {c.upper() for c in COMMON} | extra


# ---------- commands: init, gaps, terms ----------

def cmd_init(args) -> int:
    root = Path(args.root).resolve()
    target = messaging_path(root)
    (root / BRAND_DIR / "copy").mkdir(parents=True, exist_ok=True)
    if target.exists():
        print(json.dumps({"file": str(BRAND_DIR / "messaging.md"), "created": False}))
        return 0
    target.write_text((TEMPLATES / "messaging.md").read_text(encoding="utf-8"), encoding="utf-8")
    seeds = [rel for rel in (".heyeddi/product.md", ".heyeddi/docs/gtm/icp.md", ".heyeddi/docs/gtm/positioning.md", ".heyeddi/brand/brand.md", "README.md") if (root / rel).is_file()]
    print(json.dumps({"file": str(BRAND_DIR / "messaging.md"), "created": True, "read_first": seeds}, indent=2))
    return 0


def collect_gaps(root: Path) -> dict:
    kv = key_values(read(messaging_path(root)))
    gaps: list[dict] = []
    assumed: list[str] = []

    def need(fid: str, value: str | None, optional: bool = False) -> None:
        if is_missing(value):
            if not optional:
                gaps.append({"id": fid})
        elif value and value.strip().lower().startswith("assumed"):
            assumed.append(fid)

    need("promise", kv.get("promise"))
    need("reader", kv.get("reader"))
    if not glossary(root):
        gaps.append({"id": "terms"})
    if not names(root):
        gaps.append({"id": "names"})
    need("story", kv.get("story"), optional=True)
    if is_missing(kv.get("story")) and not any(g["id"] == "story" for g in gaps):
        gaps.append({"id": "story", "optional": True})
    if not [r for r in table(read(messaging_path(root)), "Proof") if not is_missing(r.get("claim"))]:
        gaps.append({"id": "proof"})
    for g in gaps:
        q, rec, why = QUESTIONS[g["id"]]
        g.update({"question": q, "recommended": rec, "why": why})
    required = [g for g in gaps if not g.get("optional")]
    ordered = required + [g for g in gaps if g.get("optional")]
    return {"missing": len(required), "ask_now": ordered[:3], "ask_later": ordered[3:], "assumed_not_confirmed": assumed,
            "freedom": (key_values(read(root / BRAND_DIR / "brand.md")).get("design freedom") or "propose").split()[0].lower().strip(".,")}


def cmd_gaps(args) -> int:
    root = Path(args.root).resolve()
    if not messaging_path(root).is_file():
        print("no .heyeddi/brand/messaging.md yet: run `copy.py init` first", file=sys.stderr)
        return 2
    data = collect_gaps(root)
    if args.json:
        print(json.dumps(data, indent=2))
        return 0
    print(f"missing messaging facts: {data['missing']} · freedom: {data['freedom']}")
    for i, g in enumerate(data["ask_now"], 1):
        tag = " (optional)" if g.get("optional") else ""
        print(f"{i}. {g['question']}{tag}\n   Recommended: {g['recommended']}\n   Why: {g['why']}")
    if data["ask_later"]:
        print("Later: " + ", ".join(g["id"] for g in data["ask_later"]))
    if data["assumed_not_confirmed"]:
        print("Assumed, not yet confirmed by a person: " + ", ".join(data["assumed_not_confirmed"]))
    return 0


def cmd_terms(args) -> int:
    root = Path(args.root).resolve()
    print(json.dumps({"plain_words": glossary(root), "names": names(root), "known_acronyms": sorted(known_acronyms(root))}, indent=2))
    return 0


# ---------- text in ----------

def visible_text(raw: str) -> str:
    raw = re.sub(r"<(script|style|svg|noscript)[\s\S]*?</\1>", " ", raw, flags=re.I)
    raw = re.sub(r"<(br|/p|/div|/li|/h[1-6]|/tr|/section)\s*/?>", "\n", raw, flags=re.I)
    raw = re.sub(r"<[^>]+>", " ", raw)
    text = html.unescape(raw)
    return "\n".join(re.sub(r"[ \t]+", " ", ln).strip() for ln in text.splitlines() if ln.strip())


def strip_markdown(text: str) -> str:
    text = re.sub(r"```[\s\S]*?```", " ", text)
    text = re.sub(r"`([^`]*)`", r"\1", text)
    text = re.sub(r"!\[[^\]]*\]\([^)]*\)", " ", text)
    text = re.sub(r"\[([^\]]*)\]\(([^)]*)\)", r"\1 \2", text)
    text = re.sub(r"^[#>*\-\s]+", "", text, flags=re.M)
    return text


def fetch(url: str, render: bool) -> str:
    if not re.match(r"^https?://", url):
        raise ValueError("only http and https addresses")
    if render:
        browser = next((shutil.which(b) for b in ("google-chrome-stable", "google-chrome", "chromium", "chromium-browser") if shutil.which(b)), None)
        if not browser:
            raise RuntimeError("--render needs Chrome or Chromium on this machine")
        import tempfile
        with tempfile.TemporaryDirectory() as prof:
            out = subprocess.run([browser, "--headless=new", "--disable-gpu", "--no-sandbox", f"--user-data-dir={prof}", "--virtual-time-budget=12000", "--dump-dom", url],
                                 capture_output=True, text=True, timeout=90)
        return visible_text(out.stdout)
    req = urllib.request.Request(url, headers={"User-Agent": "heyeddi-copy-check/1.0"})
    with urllib.request.urlopen(req, timeout=25) as resp:  # noqa: S310 (scheme checked above)
        return visible_text(resp.read(3_000_000).decode("utf-8", errors="ignore"))


# ---------- measures ----------

def words_of(text: str) -> list[str]:
    return re.findall(r"[A-Za-zÀ-ÿ0-9][A-Za-zÀ-ÿ0-9'’\-]*", text)


def sentences_of(text: str) -> list[str]:
    parts = re.split(r"(?<=[.!?])\s+|\n+", text)
    return [p.strip() for p in parts if len(words_of(p)) >= 3]


def syllables_en(word: str) -> int:
    w = re.sub(r"[^a-z]", "", word.lower())
    if not w:
        return 1
    groups = re.findall(r"[aeiouy]+", w)
    n = len(groups)
    if w.endswith("e") and not w.endswith(("le", "ee")) and n > 1:
        n -= 1
    return max(1, n)


def syllables_es(word: str) -> int:
    return max(1, len(re.findall(r"[aeiouáéíóúü]+", word.lower())))


def reading(text: str, lang: str) -> dict:
    ws, ss = words_of(text), sentences_of(text)
    if not ws or not ss:
        return {"words": len(ws), "sentences": len(ss)}
    syl = sum((syllables_es if lang == "es" else syllables_en)(w) for w in ws)
    wps, spw = len(ws) / len(ss), syl / len(ws)
    if lang == "es":
        score = 206.84 - 60 * spw - 1.02 * wps  # Fernandez Huerta
        return {"words": len(ws), "sentences": len(ss), "words_per_sentence": round(wps, 1), "long_sentences_over_25": sum(1 for s in ss if len(words_of(s)) > 25),
                "reading_ease": round(score, 1), "scale": "Fernandez Huerta: 70 to 80 is fairly easy, under 50 is hard"}
    score = 206.835 - 1.015 * wps - 84.6 * spw
    grade = 0.39 * wps + 11.8 * spw - 15.59
    return {"words": len(ws), "sentences": len(ss), "words_per_sentence": round(wps, 1), "long_sentences_over_25": sum(1 for s in ss if len(words_of(s)) > 25),
            "reading_ease": round(score, 1), "grade_level": round(grade, 1), "scale": "Flesch: 60 to 70 is plain English, under 30 is very hard"}


def acronym_findings(text: str, known: set[str]) -> list[dict]:
    seen: dict[str, int] = {}
    for m in re.finditer(r"\b[A-Z][A-Z0-9]{1,5}\b", text):
        a = m.group(0)
        if a.upper() in known or a in seen:
            continue
        seen[a] = m.start()
    out = []
    for a, pos in seen.items():
        window = text[max(0, pos - 90): pos + 90]
        explained = bool(re.search(rf"\({re.escape(a)}\)|\b{re.escape(a)}\s*\(|{re.escape(a)}\s+(?:stands for|means|is short for)", window))
        out.append({"acronym": a, "at_word": len(words_of(text[:pos])), "explained": explained})
    return out


def term_findings(text: str, plain: list[dict]) -> list[dict]:
    out = []
    low = text.lower()
    for row in plain:
        term = row["term"]
        action = row["action"] or "explain"
        if action == "ok":
            continue
        idx = [m.start() for m in re.finditer(rf"(?<![A-Za-z0-9]){re.escape(term.lower())}(?![A-Za-z0-9])", low)]
        if not idx:
            continue
        explained = bool(re.search(rf"{re.escape(term.lower())}\s*\(|\({re.escape(term.lower())}\)|{re.escape(term.lower())}\s+(?:is|means|are|stands for)\b", low)) or (
            row["plain"] and row["plain"].lower()[:30] in low)
        out.append({"term": term, "action": action, "uses": len(idx), "first_at_word": len(words_of(text[:idx[0]])),
                    "explained": explained, "say_instead": row["plain"]})
    return out


def name_findings(text: str, rows: list[dict]) -> list[dict]:
    out = []
    for r in rows:
        for bad in [b.strip() for b in re.split(r"[,;|]", r["never"]) if b.strip() and not is_missing(b)]:
            n = len(re.findall(rf"(?<![A-Za-z0-9]){re.escape(bad)}(?![A-Za-z0-9])", text))
            if n:
                out.append({"found": bad, "uses": n, "write_it_as": r["name"]})
    return out


def unsourced_numbers(text: str, paragraph_level: bool = True) -> list[str]:
    flagged = []
    paras = [p for p in re.split(r"\n{1,}", text) if p.strip()]
    for i, p in enumerate(paras):
        for s in sentences_of(p):
            if NUMBER_CLAIM.search(s) and not SOURCE_HINT.search(s):
                near = " ".join(paras[max(0, i - 1): i + 2]) if paragraph_level else s
                if not SOURCE_HINT.search(near):
                    flagged.append(s[:160])
    return flagged[:15]


def analyse(text: str, root: Path, lang: str) -> dict:
    known = known_acronyms(root)
    plain = glossary(root)
    first = " ".join(words_of(text)[:FIRST_SCREEN_WORDS])
    acr = acronym_findings(text, known)
    terms = term_findings(text, plain)
    wrong = name_findings(text, names(root))
    early_acr = [a for a in acr if a["at_word"] < FIRST_SCREEN_WORDS and not a["explained"]]
    early_terms = [t for t in terms if t["first_at_word"] < FIRST_SCREEN_WORDS and not t["explained"]]
    errors, warns = [], []
    if early_acr:
        errors.append("unexplained acronyms in the first screen: " + ", ".join(a["acronym"] for a in early_acr))
    if early_terms:
        errors.append("jargon in the first screen with no plain words: " + ", ".join(t["term"] for t in early_terms))
    for t in terms:
        if t["action"] == "avoid":
            errors.append(f"term marked avoid: {t['term']} ({t['uses']}x). Say: {t['say_instead'] or 'a plain word'}")
    for w in wrong:
        errors.append(f"wrong name: {w['found']} ({w['uses']}x). Write it as {w['write_it_as']}")
    late = [a["acronym"] for a in acr if not a["explained"] and a["at_word"] >= FIRST_SCREEN_WORDS]
    if late:
        warns.append("acronyms never explained: " + ", ".join(late))
    late_terms = [t["term"] for t in terms if t["action"] != "avoid" and not t["explained"] and t["first_at_word"] >= FIRST_SCREEN_WORDS]
    if late_terms:
        warns.append("jargon with no plain words later on: " + ", ".join(late_terms))
    nums = unsourced_numbers(text)
    if nums:
        warns.append(f"{len(nums)} sentence(s) with a number and no source or date nearby")
    rd = reading(text, lang)
    if rd.get("long_sentences_over_25", 0) >= 3:
        warns.append(f"{rd['long_sentences_over_25']} sentences over 25 words")
    return {
        "first_screen_text": first,
        "first_screen_questions": ["Who is this for?", "What does it do, in words a stranger knows?", "What do I do next?"],
        "reading": rd, "acronyms": acr, "plain_words_hits": terms, "wrong_names": wrong, "numbers_without_source": nums,
        "errors": errors, "warnings": warns, "ok": not errors,
        "not_measured": "Whether the writing is clear, true and worth reading. A person reads it, and answers the three first-screen questions from the first screen text alone.",
    }


def length_errors(blocks: list[str]) -> list[str]:
    """Word budget for a page that must make someone act (reference/pain-first.md)."""
    counts = [(len(words_of(b)), b.strip()) for b in blocks if b.strip()]
    errors = [f"text block of {n} words (at most {BLOCK_WORDS}): {b[:60]}" for n, b in counts if n > BLOCK_WORDS]
    total = sum(n for n, _ in counts)
    if total > PAGE_WORDS:
        errors.append(f"{total} words in the piece (at most {PAGE_WORDS})")
    return errors


def blocks_of(raw: str, is_html: bool) -> list[str]:
    if is_html:
        return [visible_text(b) for b in re.findall(r"<(?:p|li|h[1-6]|blockquote)\b[^>]*>(.*?)</(?:p|li|h[1-6]|blockquote)>", raw, re.S | re.I)]
    return [strip_markdown(b) for b in re.split(r"\n\s*\n|\n(?=\s*(?:[-*]|\d+\.)\s)", raw)]


def cmd_check(args) -> int:
    root = Path(args.root).resolve()
    too_long: list[str] = []
    try:
        if args.short and re.match(r"^https?://", args.source):
            raise ValueError("--short reads a draft file. For a built page use visual-auditor audit_premium.py --mode persuade")
        if re.match(r"^https?://", args.source):
            text = fetch(args.source, args.render)
        else:
            p = Path(args.source)
            if not p.is_file():
                print(f"file not found: {args.source}", file=sys.stderr)
                return 2
            raw = read(p)
            too_long = length_errors(blocks_of(raw, p.suffix.lower() in {".html", ".htm"})) if args.short else []
            text = visible_text(raw) if p.suffix.lower() in {".html", ".htm"} else strip_markdown(raw)
    except (ValueError, RuntimeError, OSError, subprocess.SubprocessError) as exc:
        print(f"cannot read {args.source}: {exc}", file=sys.stderr)
        return 2
    if len(words_of(text)) < 5:
        print("almost no visible text. A page built with JavaScript needs --render. This also means search and AI crawlers may see nothing.", file=sys.stderr)
        return 2
    result = analyse(text, root, args.lang)
    result["errors"] += too_long
    result["ok"] = not result["errors"]
    print(json.dumps(result, indent=2, ensure_ascii=False))
    return 1 if (args.check and not result["ok"]) else 0


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--root", default=".", help="project root (default .)")
    sub = ap.add_subparsers(dest="cmd", required=True)
    sub.add_parser("init")
    g = sub.add_parser("gaps")
    g.add_argument("--json", action="store_true")
    sub.add_parser("terms")
    c = sub.add_parser("check")
    c.add_argument("source", help="a text, markdown or html file, or a public http(s) address")
    c.add_argument("--render", action="store_true", help="render the page in headless Chrome first (for pages built with JavaScript)")
    c.add_argument("--lang", choices=["en", "es"], default="en")
    c.add_argument("--short", action="store_true", help=f"word budget for a page that sells: {BLOCK_WORDS} words a block, {PAGE_WORDS} in all")
    c.add_argument("--check", action="store_true", help="exit 1 on an error")
    args = ap.parse_args(argv)
    return {"init": cmd_init, "gaps": cmd_gaps, "terms": cmd_terms, "check": cmd_check}[args.cmd](args)


if __name__ == "__main__":
    sys.exit(main())
