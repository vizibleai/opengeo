#!/usr/bin/env python3
"""Score pages the way answer engines read them. Python standard library only.

Usage:
  python3 -I page_score.py URL_OR_FILE [URL_OR_FILE ...] [--brand "Nordlys"] [--question "..."]
  python3 -I page_score.py --from geo/site.json [--limit 15] [--brand "Nordlys"]
  python3 -I page_score.py --compare THEIR_PAGE OUR_PAGE --question "..." [--brand "Nordlys"]
  add --out geo/pages.json to save the results

Each page gets a score out of 100 from checks an answer engine cares about: text it can
read without JavaScript, a direct answer at the top, structure, facts and numbers,
sources, freshness, authorship, schema that matches the page, and the brand named.
Every check it misses comes with the fix. Local HTML files work too, to score a draft
before it ships.
"""
import argparse
import datetime
import os
import re
import sys
from urllib.parse import urlparse

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import geolib as g  # noqa: E402

STOPWORDS = set("""a an the and or of for to in on with by at from is are be how what which who why when where
do does can should best top my our your i we you it this that vs versus de des du la le les un une et ou
pour par sur avec dans en au aux est sont quel quelle quels quelles comment pourquoi combien ou qui que
meilleur meilleure meilleurs mon ma mes notre nos votre vos""".split())
QUESTION_START = re.compile(
    r"^(how|what|which|who|why|when|where|is|are|can|does|do|should|comment|quel|quelle|quels|quelles|"
    r"pourquoi|combien|qui|que|où|est-ce|faut-il|peut-on|wie|was|welche|warum|cómo|qué|cuál|por qué)\b", re.I)
FACT = re.compile(
    r"(?:[$€£]\s?\d[\d.,]*)|(?:\d[\d.,]*\s?(?:%|€|\$|£|euros?|dollars?|k\b|m\b|ms\b|kg\b|g\b|km\b|cm\b|mm\b|h\b|"
    r"min\b|sec\b|hours?|heures?|days?|jours?|weeks?|semaines?|months?|mois|years?|ans|users?|utilisateurs|"
    r"clients?|customers?|people|personnes|pages?|steps?|étapes|times|fois|x\b))", re.I)
SHARE_LINK = re.compile(r"(facebook\.com/sharer|twitter\.com/intent|x\.com/intent|linkedin\.com/shar|"
                        r"pinterest\.com/pin/create|wa\.me|mailto:|tel:|javascript:)", re.I)
RELEVANT_TYPES = {"organization", "localbusiness", "product", "offer", "softwareapplication", "service",
                  "article", "blogposting", "newsarticle", "faqpage", "howto", "breadcrumblist", "review",
                  "aggregaterating", "event", "course", "recipe", "itemlist", "store", "restaurant",
                  "webapplication", "mobileapplication", "profilepage", "qapage"}
BYLINE = re.compile(r"(?:^|\n)\s*(?:by|par|von|por|written by|écrit par|rédigé par)\s+[A-ZÀ-Ý][\w'’-]+", re.I)
TABLE_PAGE = re.compile(r"(pricing|prices?|tarifs?|prix|plans?|compar|\bvs\b|versus|alternatives?)", re.I)
ARTICLE_PATH = re.compile(r"/(blog|guides?|articles?|ressources|resources|learn|news|actualites|insights|"
                          r"knowledge|academy|help|aide|docs?|magazine|journal)/.+", re.I)
ARTICLE_INDEX = re.compile(r"/(page/\d+|category|categorie|tag)/?", re.I)
UPDATED = re.compile(r"(updated|last updated|mis à jour|mise à jour|actualisé|aktualisiert|actualizado)"
                     r"[^\n]{0,30}?((?:19|20)\d{2}-\d{2}-\d{2}|\d{1,2}[/.]\d{1,2}[/.](?:19|20)\d{2}|"
                     r"(?:\d{1,2}\s)?[a-zéû]+\.?\s(?:19|20)\d{2})", re.I)


def keywords(text):
    return {w for w in (g.fold(x) for x in g.words(text)) if len(w) > 2 and w not in STOPWORDS}


def find_date(page):
    """The page's most recent date (YYYY-MM-DD) from schema, meta, <time> or an 'updated' line."""
    found = []
    for obj in page.jsonld:
        for key in ("dateModified", "datePublished", "uploadDate"):
            if isinstance(obj.get(key), str):
                found.append(obj[key])
    for key in ("article:modified_time", "article:published_time", "og:updated_time", "last-modified",
                "date", "dc.date", "dcterms.modified"):
        if page.meta.get(key):
            found.append(page.meta[key])
    found.extend(page.times)
    m = UPDATED.search(page.main_text)
    if m:
        found.append(m.group(2))
    dates = []
    for value in found:
        d = re.search(r"((?:19|20)\d{2})-(\d{2})-(\d{2})", value)
        if d:
            dates.append(d.group(0))
            continue
        d = re.search(r"(\d{1,2})[/.](\d{1,2})[/.]((?:19|20)\d{2})", value)
        if d:
            dates.append(f"{d.group(3)}-{int(d.group(2)):02d}-{int(d.group(1)):02d}")
            continue
        y = re.search(r"(?:19|20)\d{2}", value)
        if y:
            dates.append(f"{y.group(0)}-01-01")
    return max(dates) if dates else ""


def check(checks, cid, label, points, maximum, detail, fix):
    checks.append({"id": cid, "label": label, "points": points, "max": maximum,
                   "passed": points == maximum, "detail": detail, "fix": "" if points == maximum else fix})


def content_checks(checks, page, url, main, today):
    """Sources, freshness and authorship: for articles and guides."""
    # 7. Sources
    own = g.host_of(url) if url.startswith("http") else ""
    outbound = {h for h, _, in_main in page.links if in_main and h.startswith("http") and not SHARE_LINK.search(h)
                and g.host_of(h) and not (own and g.owned_by(g.host_of(h), own))}
    pts = 10 if len(outbound) >= 3 else 5 if outbound else 0
    check(checks, "sources", "Cites its sources", pts, 10,
          f"{len(outbound)} links to other sites in the content.",
          "Link to the sources behind your claims (studies, official pages, standards, data), inside the text.")

    # 8. Freshness
    date = find_date(page)
    if date:
        try:
            age = (today - datetime.date.fromisoformat(date)).days
        except ValueError:
            age = 9999
        pts = 10 if age <= 365 else 4
        detail = f"Latest date found: {date}."
    else:
        pts, detail = 0, "No date found (schema, meta, <time> or 'updated' line)."
    check(checks, "freshness", "Dated, and recently updated", pts, 10, detail,
          "Show a visible 'last updated' date, set dateModified in the schema, and update the page when facts change "
          "(only change the date when the content really changes).")

    # 9. Authorship
    has_author = bool(page.meta.get("author")) or any(o.get("author") for o in page.jsonld) or \
        any("person" == str(t).lower() for o in page.jsonld for t in g.as_list(o.get("@type"))) or \
        bool(BYLINE.search(main[:600]))
    check(checks, "author", "Says who wrote it or who stands behind it", 5 if has_author else 0, 5,
          "Author found." if has_author else "No author or byline found.",
          "Name the author or the team, with their role, and add author to the schema.")


def score_page(res, brand="", question="", today=None):
    today = today or datetime.date.today()
    url = res["url"]
    page = g.parse_page(res["text"], url if url.startswith("http") else "")
    checks = []
    noindex = page.noindex or "noindex" in res["headers"].get("x-robots-tag", "").lower()
    if res["status"] != 200 or noindex:
        why = f"status {res['status'] or res['error']}" if res["status"] != 200 else "marked noindex"
        return {"url": url, "title": page.title, "score": 0, "grade": "-", "blocked": why,
                "checks": [], "fixes": [f"The page can't be used by answer engines ({why}). Fix that first."]}

    main = page.main_text
    main_words = g.words(main)
    n_words = len(main_words)

    # 1. Text without JavaScript
    pts = 10 if n_words >= 300 else 5 if n_words >= 150 else 0
    js_hint = " The HTML is large but nearly empty: the content probably needs JavaScript." \
        if n_words < 150 and len(res["text"]) > 15000 else ""
    check(checks, "text", "Content readable without JavaScript", pts, 10,
          f"{n_words} words in the main content.{js_hint}",
          "Put the full content in the HTML sent by the server (SSR or static), and give the page enough "
          "substance: at least a few hundred words of real answers.")

    # 2. Direct answer at the top
    # Body paragraphs: skip bylines and "updated on" lines that sit above the text.
    body = [p for p in page.paragraphs if len(g.words(p)) >= 8
            and not BYLINE.match(p) and not (UPDATED.search(p) and len(g.words(p)) < 20)]
    first = body[0] if body else ""
    position = len(g.words(main.split(first[:40])[0])) if first and first[:40] in main else 9999
    first_two = " ".join(body[:2])
    pts, notes = 0, []
    if first and position <= 150 and 12 <= len(g.words(first)) <= 90 and not first.rstrip().endswith("?"):
        pts += 10
    elif first:
        notes.append(f"the first paragraph starts after {position} words, or is {len(g.words(first))} words long")
    else:
        notes.append("no paragraph of text found")
    target = keywords(question) if question else keywords(page.title + " " + " ".join(
        t for level, t in page.headings if level == 1))
    if target:
        overlap = len(target & keywords(first_two + " " + " ".join(t for l, t in page.headings if l == 1))) / len(target)
        if overlap >= 0.5:
            pts += 5
        else:
            notes.append(f"the opening covers {overlap:.0%} of the {'question' if question else 'title'}'s key words")
    check(checks, "answer_first", "Answers the question in the first sentences", pts, 15,
          ("First paragraph: " + first[:160]) if first else "No first paragraph.",
          "Open with one or two sentences that answer the question directly, in the buyer's words, "
          "before any introduction" + (": " + "; ".join(notes) if notes else "."))

    # 3. Title and description
    pts = (3 if 15 <= len(page.title) <= 70 else 0) + (2 if 50 <= len(page.meta.get("description", "")) <= 170 else 0)
    check(checks, "title_meta", "Clear title and meta description", pts, 5,
          f"Title {len(page.title)} characters, description {len(page.meta.get('description', ''))} characters.",
          "Write a specific title of 15 to 70 characters and a meta description of 50 to 170 characters "
          "that says what the page answers.")

    # 4. Headings
    h1 = [t for level, t in page.headings if level == 1]
    subs = [t for level, t in page.headings if level in (2, 3)]
    asks = [t for t in subs if t.rstrip().endswith("?") or QUESTION_START.match(t)]
    pts = (3 if len(h1) == 1 else 0) + (5 if len(subs) >= 3 else 2 if subs else 0) + (2 if asks else 0)
    check(checks, "headings", "Structure an engine can cut into answers", pts, 10,
          f"{len(h1)} H1, {len(subs)} H2/H3, {len(asks)} phrased as a question.",
          "Use exactly one H1, at least three H2/H3 sections, and phrase some of them as the questions "
          "buyers ask, each followed by its answer.")

    # 5. Lists and tables
    # A table is expected where buyers compare: pricing, comparison, "vs" and "alternatives" pages.
    where = (urlparse(url).path if url.startswith("http") else url) + " " + page.title
    wants_table = bool(TABLE_PAGE.search(where))
    if page.tables or (page.lists and not wants_table):
        pts = 10
    else:
        pts = 6 if page.lists else 0
    check(checks, "lists_tables", "Lists and tables", pts, 10,
          f"{page.lists} lists, {page.tables} tables" + (" (a comparison or pricing page: a table is expected)."
                                                          if wants_table else "."),
          "Put steps, options and criteria in lists" + (", and prices, plans and comparisons in a real HTML table."
                                                        if wants_table else "."))

    # 6. Facts and numbers
    facts = FACT.findall(main)
    density = len(facts) / max(1, n_words) * 300
    pts = 10 if density >= 3 else 5 if facts else 0
    check(checks, "facts", "Facts and numbers as text", pts, 10,
          f"{len(facts)} figures with a unit ({density:.1f} per 300 words).",
          "Add precise facts as text: prices, limits, sizes, durations, quantities, results with their units.")

    # 7-9 only apply to articles and guides: a pricing page or a homepage isn't expected
    # to cite sources or carry a byline.
    path = urlparse(url).path if url.startswith("http") else url
    article_types = {"article", "blogposting", "newsarticle", "techarticle", "howto"}
    is_article = any(str(t).lower() in article_types for t in page.schema_types) or (
        bool(ARTICLE_PATH.search(path)) and not ARTICLE_INDEX.search(path))
    if is_article:
        content_checks(checks, page, url, main, today)

    # 10. Schema
    types = [str(t).lower() for t in page.schema_types]
    invalid = "__invalid__" in types
    relevant = [t for t in types if t in RELEVANT_TYPES or t.endswith("business") or t.endswith("store")]
    pts = (0 if invalid or not types else 4) + (4 if relevant else 0)
    faq_note = ""
    if "faqpage" in types:
        asked = [str(q.get("name", "")) for o in page.jsonld for q in g.as_list(o.get("mainEntity"))
                 if isinstance(q, dict) and str(q.get("@type", "")).lower() == "question"]
        visible = sum(1 for q in asked if q and g.fold(q)[:40] in g.fold(page.text))
        if asked and visible >= len(asked) * 0.8:
            pts += 2
        else:
            faq_note = f" FAQPage lists {len(asked)} questions but only {visible} are visible on the page."
    else:
        pts += 2
    check(checks, "schema", "Schema that matches the page", pts, 10,
          f"JSON-LD types: {', '.join(page.schema_types) or 'none'}.{' Invalid JSON-LD found.' if invalid else ''}{faq_note}",
          "Add valid JSON-LD for what the page is (Organization, Product with Offer, LocalBusiness, Article, "
          "SoftwareApplication, Service...). Use FAQPage only for questions that are visible on the page.")

    # 11. Brand named
    if brand:
        # On its own pages the brand belongs in the title, H1 or opening. In an article it only needs
        # to appear in the text, so an engine quoting the article can attribute it.
        rx = g.name_regex(brand)
        where = "the text" if is_article else "the title, H1 or opening"
        zone = main if is_article else page.title + " " + " ".join(h1) + " " + first_two
        named = bool(rx.search(g.fold(zone)))
        check(checks, "brand", "Names the brand where engines look", 5 if named else 0, 5,
              f"Brand named in {where}." if named else f"Brand not named in {where}.",
              f"Name {brand} in {where}, so an engine quoting the page also quotes the name.")

    total = sum(c["points"] for c in checks)
    maximum = sum(c["max"] for c in checks)
    score = round(100 * total / maximum)
    grade = "A" if score >= 80 else "B" if score >= 65 else "C" if score >= 50 else "D"
    fixes = [c["fix"] for c in sorted(checks, key=lambda c: c["points"] - c["max"]) if c["fix"]]
    return {"url": url, "title": page.title, "kind": "article" if is_article else "page", "words": n_words, "score": score, "grade": grade,
            "checks": checks, "fixes": fixes}


def print_result(r):
    if r.get("blocked"):
        print(f"\n{r['url']}\n  not usable: {r['blocked']}")
        return
    print(f"\n{r['url']} ({r['kind']})\n  {r['title'][:90]}\n  GEO page score: {r['score']}/100 ({r['grade']})")
    for c in r["checks"]:
        mark = "ok " if c["passed"] else "-- "
        print(f"  {mark}{c['label']}: {c['points']}/{c['max']}  {c['detail'][:110]}")


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("targets", nargs="*", help="URLs or local HTML files")
    ap.add_argument("--from", dest="from_file", help="score the pages crawled by site_check.py")
    ap.add_argument("--limit", type=int, default=15)
    ap.add_argument("--brand", default="")
    ap.add_argument("--question", default="", help="the buyer question the page should answer")
    ap.add_argument("--compare", nargs=2, metavar=("THEIR_PAGE", "OUR_PAGE"))
    ap.add_argument("--out", default="")
    args = ap.parse_args()

    targets = list(args.targets)
    if args.from_file:
        site = g.load_json(args.from_file, {})
        home = site.get("homepage", {}).get("url")
        pages = ([home] if home else []) + [p["url"] for p in site.get("crawl", []) if p.get("status") == 200
                                           and not p.get("noindex")]
        targets += list(dict.fromkeys(pages))[: args.limit]
    if args.compare:
        targets = list(args.compare)
    if not targets:
        ap.error("give URLs or files, --from geo/site.json, or --compare")

    results = [score_page(g.read_source(t), brand=args.brand, question=args.question) for t in targets]

    if args.compare:
        a, b = results
        print(f"\nQuestion: {args.question or '(none given: matched against each page title)'}")
        print(f"\n{'check':<46}{'theirs':>8}{'ours':>8}")
        for ca in a["checks"]:
            cb = next((c for c in b["checks"] if c["id"] == ca["id"]), None)
            if cb:
                flag = "  <- they win" if ca["points"] > cb["points"] else ""
                print(f"{ca['label'][:45]:<46}{ca['points']:>4}/{ca['max']:<3}{cb['points']:>4}/{cb['max']:<3}{flag}")
        print(f"{'TOTAL':<46}{a['score']:>7} {b['score']:>7}")
        print(f"\ntheirs: {a['url']}\nours:   {b['url']}")
        if b["fixes"]:
            print("\nWhat to change on our page, biggest gap first:")
            for f in b["fixes"][:5]:
                print(f"  - {f}")
    else:
        for r in sorted(results, key=lambda r: r["score"]):
            print_result(r)
        scored = [r for r in results if not r.get("blocked")]
        if scored:
            avg = round(sum(r["score"] for r in scored) / len(scored))
            print(f"\n{len(scored)} pages scored, average {avg}/100.")
            common = {}
            for r in scored:
                for c in r["checks"]:
                    if not c["passed"]:
                        common[c["label"]] = common.get(c["label"], 0) + 1
            if common:
                print("Most common gaps:")
                for label, n in sorted(common.items(), key=lambda x: -x[1])[:5]:
                    print(f"  {label}: {n} of {len(scored)} pages")

    if args.out:
        os.makedirs(os.path.dirname(os.path.abspath(args.out)), exist_ok=True)
        g.save_json(args.out, {"brand": args.brand, "question": args.question, "pages": results})
        print(f"\nSaved {args.out}")


if __name__ == "__main__":
    main()
