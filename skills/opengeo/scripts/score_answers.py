#!/usr/bin/env python3
"""Score AI answers along the GEO chain. Standard library only.

Usage:
  python3 -I score_answers.py geo [--answers geo/answers]

Reads geo/brand.json, geo/questions.md, every answer in geo/answers/<engine>/<id>.md (extra
samples: <id>-2.md, <id>-3.md), the search trail saved next to Claude's answers
(<id>.trail.json) and, when present, geo/site.json. Writes geo/results.json, or
geo/results-<folder>.json for another answers folder.

For each answer it finds who is named and in what order, which sources are cited, whether the
brand's pages came up in the engine's own searches, and, once you have filled in who the answer
recommends, the link of the GEO chain where the brand dropped out ("breaks_at"):

  read -> found -> cited -> lifted -> recommended

The script finds names, links and searches; it can't tell a recommendation from a warning. After
the first run, fill in each answer's "recommended" and "tone" in results.json (see
references/chain.md), then run it again. You can overrule any "breaks_at"; your value is kept,
like everything else you fill in, including your corrections to "source_types_manual".
"""
import argparse
import collections
import json
import datetime
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import geolib as g  # noqa: E402

NO_ANSWER = "[no answer shown]"
HAND_FIELDS = ("recommended", "tone", "tone_quote", "notes")
# The GEO chain, in the order an answer is built. "unclaimed": the answer recommends no brand at all.
CHAIN = ("read", "found", "cited", "lifted", "recommended")
BREAKS = set(CHAIN) | {"unclaimed"}
# The crawlers (robots.txt names) an engine needs to read a site when it answers.
ENGINE_CRAWLERS = {
    "claude": ["Claude-SearchBot", "Claude-User"], "claude-app": ["Claude-SearchBot", "Claude-User"],
    "chatgpt": ["OAI-SearchBot", "ChatGPT-User"], "perplexity": ["PerplexityBot", "Perplexity-User"],
    "gemini": ["Googlebot", "Google-Extended"], "aimode": ["Googlebot"], "aioverview": ["Googlebot"],
    "copilot": ["Bingbot"], "mistral": ["MistralAI-User"],
}
TONES = {"positive", "neutral", "negative"}
ENGINE_NAMES = {"claude": "Claude", "chatgpt": "ChatGPT", "gemini": "Gemini", "perplexity": "Perplexity",
                "copilot": "Copilot", "aimode": "Google AI Mode", "aioverview": "AI Overviews",
                "claude-app": "Claude (app)", "mistral": "Le Chat", "grok": "Grok", "meta": "Meta AI"}

URL_RE = re.compile(r"https?://[^\s<>()\[\]\"'`]+[^\s<>()\[\]\"'`.,;:!?]")
BARE_IN_BRACKETS = re.compile(r"[(\[]\s*((?:www\.)?[a-z0-9-]+(?:\.[a-z0-9-]+)*\.[a-z]{2,}(?:/[^\s)\]]*)?)\s*[)\]]", re.I)
SOURCES_HEADING = re.compile(r"^\W*(sources?|references?|urls?( used)?|liens|links|citations?)\W*$", re.I)
BARE_DOMAIN = re.compile(r"\b((?:www\.)?[a-z0-9-]+(?:\.[a-z0-9-]+)*\.[a-z]{2,}(?:/\S*)?)", re.I)

SOURCE_DOMAINS = {
    "forum": ["reddit.com", "quora.com", "news.ycombinator.com", "stackoverflow.com", "stackexchange.com",
              "discourse.org", "forum.hardware.fr", "commentcamarche.net", "jeuxvideo.com", "gutefrage.net",
              "indiehackers.com", "producthunt.com/discussions", "community.", "forum.", "forums."],
    "video": ["youtube.com", "youtu.be", "tiktok.com", "vimeo.com", "dailymotion.com", "twitch.tv"],
    "review": ["g2.com", "capterra.", "trustpilot.com", "getapp.", "softwareadvice.com", "trustradius.com",
               "producthunt.com", "tripadvisor.", "yelp.", "avis-verifies.com", "appvizer.", "gartner.com",
               "sourceforge.net", "alternativeto.net", "saasworthy.com", "pagesjaunes.fr", "trustedshops.",
               "glassdoor.", "booking.com", "amazon.", "etsy.com", "ebay."],
    "encyclopedia": ["wikipedia.org", "wikidata.org", "britannica.com", "larousse.fr", "wiktionary.org"],
    "news": ["nytimes.com", "theguardian.com", "bbc.co", "reuters.com", "bloomberg.com", "forbes.com",
             "techcrunch.com", "theverge.com", "wired.com", "businessinsider.com", "cnbc.com", "ft.com",
             "wsj.com", "lemonde.fr", "lefigaro.fr", "liberation.fr", "lesechos.fr", "latribune.fr",
             "bfmtv.com", "francetvinfo.fr", "20minutes.fr", "ouest-france.fr", "journaldunet.com",
             "maddyness.com", "frenchweb.fr", "usine-digitale.fr", "numerama.com", "01net.com", "spiegel.de",
             "zeit.de", "elpais.com", "searchengineland.com", "searchenginejournal.com", "news."],
    "docs": ["github.com", "gitlab.com", "readthedocs.", "npmjs.com", "pypi.org", "developer.", "developers.",
             "docs.", "learn.microsoft.com", "support.google.com", "help."],
    "social": ["linkedin.com", "x.com", "twitter.com", "facebook.com", "instagram.com", "medium.com",
               "substack.com", "threads.net", "pinterest."],
}
LIST_PATH = re.compile(r"(best|top-?\d*|meilleur|comparatif|comparison|compare|alternatives?|versus|-vs-|/vs/|"
                       r"review|avis|ranking|classement|guide-d-achat|buying-guide|tools|outils|logiciels)", re.I)
# Directories and calendars: event listings, company and supplier directories. Matched on the host and the path.
DIRECTORY = re.compile(r"(events?|conferences?|calendar|agenda|directory|directories|annuaires?|salons?|"
                       r"webinars?|listings?|yellowpages|kompass|europages)", re.I)


# ---------------------------------------------------------------- reading

def load_questions(path):
    questions = {}
    if not os.path.exists(path):
        return questions
    for line in open(path, encoding="utf-8"):
        cells = [c.strip() for c in line.strip().strip("|").split("|")]
        if len(cells) < 4 or not re.match(r"^[qb]\d+\*?$", cells[0], re.I):
            continue
        qid = cells[0].rstrip("*").lower()
        questions[qid] = {"question": cells[1], "type": cells[2].lower(), "words": cells[3].lower(),
                          "buying": cells[0].endswith("*")}
    return questions


def tracked_brands(brand):
    """{display name: {"names": [...], "domain": ...}} for the brand and its competitors."""
    out = {brand["brand"]: {"names": [brand["brand"]] + list(brand.get("aliases", [])),
                            "domain": brand.get("domain", ""), "self": True}}
    for name, spec in (brand.get("competitors") or {}).items():
        if isinstance(spec, str):
            spec = {"domain": spec}
        out[name] = {"names": [name] + list(spec.get("aliases", [])), "domain": spec.get("domain", ""), "self": False}
    for info in out.values():
        info["regexes"] = [g.name_regex(n) for n in info["names"] if n]
        if info["domain"]:
            info["regexes"].append(g.name_regex(g.host_of(info["domain"])))
    return out


def confusion_terms(brand):
    terms = []
    for entry in brand.get("not_confused_with", []) or []:
        if isinstance(entry, str):
            terms.append(g.fold(entry))
            continue
        if not isinstance(entry, dict):
            continue
        terms += [g.fold(t) for t in g.as_names(entry.get("terms"))]
        if isinstance(entry.get("domain"), str) and entry["domain"]:
            terms.append(g.fold(entry["domain"]))
    return terms


def first_mention(text_folded, info, skip_terms):
    """Position of the first mention, ignoring sentences about a same-named other thing."""
    best = None
    for rx in info["regexes"]:
        for m in rx.finditer(text_folded):
            if skip_terms:
                start = max(text_folded.rfind(".", 0, m.start()), text_folded.rfind("\n", 0, m.start())) + 1
                end = min([i for i in (text_folded.find(".", m.end()), text_folded.find("\n", m.end())) if i >= 0]
                          or [len(text_folded)])
                if any(t and t in text_folded[start:end] for t in skip_terms):
                    continue
            if best is None or m.start() < best:
                best = m.start()
            break
    return best


def cited_urls(text):
    urls = [u.rstrip(").,;") for u in URL_RE.findall(text)]
    urls += ["https://" + m for m in BARE_IN_BRACKETS.findall(text)]
    in_sources = False
    for line in text.splitlines():
        if SOURCES_HEADING.match(line.strip().strip("*#: ")):
            in_sources = True
            continue
        if in_sources:
            urls += ["https://" + m.rstrip(").,;") for m in BARE_DOMAIN.findall(line) if not m.lower().startswith("http")]
    seen, out = set(), []
    for u in urls:
        if g.host_of(u) and u not in seen:
            seen.add(u)
            out.append(u)
    return out


def source_type(url, brand_info, manual):
    host = g.host_of(url)
    for domain, kind in manual.items():
        if g.owned_by(host, domain):
            return kind
    for info in brand_info.values():
        if info["domain"] and g.owned_by(host, info["domain"]):
            return "brand" if info["self"] else "competitor"
    full = host + (re.sub(r"^https?://[^/]+", "", url) or "")
    for kind, patterns in SOURCE_DOMAINS.items():
        for p in patterns:
            if p.endswith(".") and (host.startswith(p) or ("." + p) in "." + host):
                return kind
            if "/" in p and full.startswith(p):
                return kind
            if not p.endswith(".") and (host == p or host.endswith("." + p)):
                return kind
    if LIST_PATH.search(re.sub(r"^https?://[^/]+", "", url)):
        return "list"
    if DIRECTORY.search(full):
        return "directory"
    return "other"


def unreadable(site, engine):
    """Why this engine can't read the brand's site, from site.json; "" when it can or nothing is known."""
    if not site:
        return ""
    home = site.get("homepage") or {}
    if home.get("noindex"):
        return "the homepage is noindex"
    if home.get("status") == 200 and isinstance(home.get("words"), int) and home["words"] < 50:
        return "the homepage has almost no text without JavaScript"
    agents = (site.get("robots_txt") or {}).get("agents") or {}
    cdn = (site.get("cdn") or {}).get("results") or {}
    for agent in ENGINE_CRAWLERS.get(engine, []):
        if "/" in ((agents.get(agent) or {}).get("blocked_paths") or []):
            return f"robots.txt blocks {agent}"
        if (cdn.get(agent) or {}).get("challenged"):
            return f"the CDN blocks {agent}"
    return ""


def read_trail(path):
    """The search trail saved next to an answer: {"searches": [{"query", "results"}], "opened": [...]}."""
    trail = g.load_json(path) if os.path.exists(path) else None
    if not isinstance(trail, dict):
        return None
    searches = [s for s in trail.get("searches") or [] if isinstance(s, dict)]
    opened = [o for o in trail.get("opened") or [] if isinstance(o, dict) and isinstance(o.get("url"), str)]
    return {"searches": [{"query": str(s.get("query", "")),
                          "results": [u for u in s.get("results") or [] if isinstance(u, str)]} for s in searches],
            "opened": [o["url"] for o in opened]}


def diagnose(row, brand_name):
    """The first link of the GEO chain where the brand dropped out of this answer, or None when it
    is recommended (or the answer isn't scored yet)."""
    rec = row.get("recommended")
    if row["type"] == "branded" or not isinstance(rec, list) or brand_name in rec:
        return None
    if not rec:
        return "unclaimed"
    if row["cites_brand"]:
        return "lifted"       # its own page was a source, and what the engine took from it didn't win
    if row["brand_named"]:
        return "recommended"  # in the answer, and passed over
    if row["unreadable"]:
        return "read"         # the engine can't read the site at all
    if row["brand_retrieved"]:
        return "cited"        # its pages came up in the searches, and weren't used
    return "found"            # its pages never came up (or, without a trail, never in the sources)


def read_answers(folder):
    """Yields (engine, qid, sample, text, trail) for every answer file."""
    if not os.path.isdir(folder):
        return
    for engine in sorted(os.listdir(folder)):
        path = os.path.join(folder, engine)
        if not os.path.isdir(path):
            continue
        for name in sorted(os.listdir(path)):
            m = re.match(r"^([qb]\d+)(?:-(\d+))?\.(md|txt)$", name, re.I)
            if not m:
                continue
            text = open(os.path.join(path, name), encoding="utf-8", errors="replace").read()
            if text.strip():
                trail = read_trail(os.path.join(path, name.rsplit(".", 1)[0] + ".trail.json"))
                yield engine.lower(), m.group(1).lower(), int(m.group(2) or 1), text, trail


# ---------------------------------------------------------------- numbers

def pct(n, d):
    return f"{n}/{d} ({round(100 * n / d)}%)" if d else "0/0"


def summarize(rows, brand_name, tracked_folded):
    disc = [r for r in rows if r["type"] != "branded"]
    filled = [r for r in disc if isinstance(r.get("recommended"), list)]
    s = {
        "answers": len(disc),
        "mentioned": sum(r["brand_named"] for r in disc),
        "cited": sum(r["cites_brand"] for r in disc),
        "recommended_filled": len(filled),
        "recommended": sum(brand_name in r["recommended"] for r in filled),
        "first_place": sum(bool(r["recommended"]) and r["recommended"][0] == brand_name for r in filled),
        "with_links": sum(r["has_links"] for r in disc),
        "no_tracked_brand_named": sum(not r["named"] for r in disc),
    }
    recs = collections.Counter(b for r in filled for b in r["recommended"])
    total = sum(recs.values())
    s["share_of_voice"] = {b: round(100 * n / total, 1) for b, n in recs.most_common()} if total else {}
    s["untracked_recommended"] = {b: n for b, n in recs.most_common() if g.fold(b) not in tracked_folded and n >= 2}
    positions = [r["recommended"].index(brand_name) + 1 for r in filled if brand_name in r["recommended"]]
    s["average_position"] = round(sum(positions) / len(positions), 1) if positions else None
    s["tone"] = dict(collections.Counter(r["tone"] for r in disc if r.get("tone") in TONES))
    breaks = collections.Counter(r["breaks_at"] for r in disc if r.get("breaks_at") in BREAKS)
    s["breaks_at"] = {k: breaks[k] for k in CHAIN + ("unclaimed",) if breaks[k]}
    s["unclaimed"] = sorted({r["id"] for r in filled if not r["recommended"]})
    traced = [r for r in disc if r["trail"]]
    s["with_trail"] = len(traced)
    s["found"] = sum(bool(r["brand_retrieved"]) for r in traced)
    s["searches"] = sum(len(r["searches"]) for r in traced)
    return s


def split(rows, key, brand_name):
    out = {}
    for value in sorted({r[key] for r in rows if r["type"] != "branded"}):
        sub = [r for r in rows if r[key] == value and r["type"] != "branded"]
        filled = [r for r in sub if isinstance(r.get("recommended"), list)]
        out[value] = {"answers": len(sub), "mentioned": sum(r["brand_named"] for r in sub),
                      "recommended": sum(brand_name in r["recommended"] for r in filled),
                      "recommended_filled": len(filled)}
    return out


# ---------------------------------------------------------------- main

def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("run", help="the run folder, e.g. geo")
    ap.add_argument("--answers", default="", help="answers folder (default: <run>/answers)")
    args = ap.parse_args()

    run = args.run
    brand = g.load_brand(os.path.join(run, "brand.json"))
    if not brand or not brand.get("brand"):
        sys.exit(f"{run}/brand.json is missing or has no 'brand'.")
    questions = load_questions(os.path.join(run, "questions.md"))
    if not questions:
        sys.exit(f"{run}/questions.md has no question table (see references/questions.md).")
    answers_dir = args.answers or os.path.join(run, "answers")
    folder_name = os.path.basename(os.path.normpath(answers_dir))
    out_path = os.path.join(run, "results.json" if folder_name == "answers" else f"results-{folder_name}.json")

    site = g.load_json(os.path.join(run, "site.json"))
    previous = g.load_json(out_path, {}) or {}
    old_rows = previous.get("answers", {})
    manual_types = previous.get("source_types_manual", {})
    info = tracked_brands(brand)
    brand_name = brand["brand"]
    skip = confusion_terms(brand)
    tracked_folded = {g.fold(n) for i in info.values() for n in i["names"]}

    rows, unknown, no_answer = {}, [], collections.Counter()
    for engine, qid, sample, text, trail in read_answers(answers_dir):
        q = questions.get(qid)
        if not q:
            unknown.append(f"{engine}/{qid}")
            continue
        if text.strip() == NO_ANSWER:  # the engine showed no answer (common for AI Overviews)
            no_answer[engine] += 1
            continue
        folded = g.fold(URL_RE.sub(" ", text))  # a name inside a link is a citation, not a mention
        positions = {}
        for name, bi in info.items():
            pos = first_mention(folded, bi, skip if bi["self"] else [])
            if pos is not None:
                positions[name] = pos
        named = sorted(positions, key=positions.get)
        urls = cited_urls(text)
        key = f"{engine}/{qid}" + (f"-{sample}" if sample > 1 else "")
        own = brand.get("domain", "")
        retrieved = []
        if trail:
            for u in [u for s in trail["searches"] for u in s["results"]] + trail["opened"]:
                if u not in retrieved:
                    retrieved.append(u)
        row = {
            "engine": engine, "id": qid, "sample": sample, "question": q["question"], "type": q["type"],
            "words": q["words"], "buying": q["buying"], "named": named, "brand_named": brand_name in named,
            "cites_brand": any(g.owned_by(g.host_of(u), own) for u in urls),
            "cited_urls": urls, "has_links": bool(urls),
            "trail": trail is not None,
            "searches": [s["query"] for s in trail["searches"]] if trail else [],
            "retrieved_urls": retrieved,
            "brand_retrieved": (any(g.owned_by(g.host_of(u), own) for u in retrieved) if own else False)
            if trail else None,
            "unreadable": unreadable(site, engine),
        }
        row["cited_not_named"] = row["cites_brand"] and not row["brand_named"]
        old = old_rows.get(key) or {}
        for field in HAND_FIELDS:
            row[field] = old.get(field, None if field != "notes" else "")
        # A breaks_at that differs from what the script worked out last time was set by hand: keep it.
        row["breaks_at_manual"] = bool(old.get("breaks_at_manual")) or (
            old.get("breaks_at") not in (None, "") and old.get("breaks_at") != old.get("breaks_at_auto"))
        row["breaks_at"] = old.get("breaks_at") if row["breaks_at_manual"] else None
        rows[key] = row

    if not rows:
        sys.exit(f"No answers found in {answers_dir}/<engine>/<id>.md")

    # Sources: cited, and (where a trail exists) retrieved by the engine's own searches
    types, per_engine_domains = {}, collections.defaultdict(collections.Counter)
    domain_counts, retrieved_counts, retrieved_cited = collections.Counter(), collections.Counter(), collections.Counter()
    for row in rows.values():
        if row["type"] == "branded":
            continue
        hosts = set()
        for u in row["cited_urls"]:
            host = g.host_of(u)
            types.setdefault(host, source_type(u, info, manual_types))
            hosts.add(host)
        for host in hosts:
            domain_counts[host] += 1
            per_engine_domains[row["engine"]][host] += 1
        for host in {g.host_of(u) for u in row["retrieved_urls"]} - {""}:
            types.setdefault(host, source_type("https://" + host, info, manual_types))
            retrieved_counts[host] += 1
            retrieved_cited[host] += host in hosts
    type_counts = collections.Counter()
    for host, n in domain_counts.items():
        type_counts[types[host]] += n

    # Checks on what was filled in by hand
    warnings = []
    for key, row in rows.items():
        for field, allowed in (("breaks_at", BREAKS), ("tone", TONES)):
            value = row[field]
            if isinstance(value, list) and len(value) == 1:  # ["found"] means "found"
                value = row[field] = value[0]
            if value in (None, ""):
                continue
            if not isinstance(value, str) or value not in allowed:
                warnings.append(f"{key}: {field} {json.dumps(value, ensure_ascii=False)} is not one of {sorted(allowed)}")
                if not isinstance(value, str):  # kept when it's a typo to fix, dropped when it can't be counted
                    row[field] = None
        if row["recommended"] is not None and (not isinstance(row["recommended"], list)
                                               or not all(isinstance(b, str) for b in row["recommended"])):
            warnings.append(f"{key}: recommended must be a list of brand names")
            row["recommended"] = None
        row["breaks_at_auto"] = diagnose(row, brand_name)
        if not row["breaks_at_manual"] or row["breaks_at"] in (None, ""):
            row["breaks_at_manual"] = False
            row["breaks_at"] = row["breaks_at_auto"]

    row_list = list(rows.values())
    engines = sorted({r["engine"] for r in row_list})
    summary = {"all": summarize(row_list, brand_name, tracked_folded),
               "by_engine": {e: summarize([r for r in row_list if r["engine"] == e], brand_name, tracked_folded)
                             for e in engines},
               "by_type": split(row_list, "type", brand_name),
               "by_words": split(row_list, "words", brand_name)}

    # Samples: questions with several answers from the same engine
    samples = collections.defaultdict(list)
    for r in row_list:
        if r["type"] != "branded":
            samples[(r["engine"], r["id"])].append(r)
    summary["samples"] = {}
    for (engine, qid), group in sorted(samples.items()):
        if len(group) > 1:
            filled = [r for r in group if isinstance(r["recommended"], list)]
            summary["samples"][f"{engine}/{qid}"] = {
                "samples": len(group), "mentioned": sum(r["brand_named"] for r in group),
                "recommended": sum(brand_name in r["recommended"] for r in filled) if filled else None}

    results = {
        "brand": brand_name, "generated": datetime.date.today().isoformat(), "answers_dir": answers_dir,
        "engines": {e: ENGINE_NAMES.get(e, e) for e in engines},
        "summary": summary,
        "sources": {
            "top_domains": [{"domain": d, "answers": n, "type": types[d],
                             "share": round(100 * n / sum(domain_counts.values()), 1)}
                            for d, n in domain_counts.most_common(40)],
            "retrieved": [{"domain": d, "retrieved": n, "cited": retrieved_cited[d], "type": types[d]}
                          for d, n in retrieved_counts.most_common(40)],
            "by_type": dict(type_counts.most_common()),
            "by_engine": {e: [{"domain": d, "answers": n, "type": types[d]} for d, n in c.most_common(15)]
                          for e, c in per_engine_domains.items()},
        },
        "searches": [{"key": k, "query": q} for k, r in sorted(rows.items()) if r["type"] != "branded"
                     for q in r["searches"]],
        "source_types": types,
        "source_types_manual": manual_types,
        "no_answer_shown": dict(no_answer),
        "warnings": warnings,
        "answers": rows,
    }
    g.save_json(out_path, results)

    # Print
    print(f"{'engine':<11}{'answer':<9}{'type':<13}{'words':<9}{'cited':<6}named (first mention first)")
    for key in sorted(rows, key=lambda k: (rows[k]["engine"], rows[k]["id"], rows[k]["sample"])):
        r = rows[key]
        label = r["id"] + (f"-{r['sample']}" if r["sample"] > 1 else "")
        print(f"{r['engine']:<11}{label:<9}{r['type']:<13}{r['words']:<9}{'yes' if r['cites_brand'] else 'no':<6}"
              f"{', '.join(r['named']) or '(no tracked brand)'}")
    a = summary["all"]
    print(f"\n{brand_name}, discovery answers ({', '.join(results['engines'].values())}):")
    print(f"  mentioned {pct(a['mentioned'], a['answers'])} | own site cited {pct(a['cited'], a['answers'])}"
          f" | answers with links {pct(a['with_links'], a['answers'])}")
    if a["with_trail"]:
        print(f"  found in the engine's own searches {pct(a['found'], a['with_trail'])} "
              f"({a['searches']} searches, answers with a search trail only)")
    if a["recommended_filled"]:
        print(f"  recommended {pct(a['recommended'], a['recommended_filled'])} | first place {a['first_place']}"
              f" | average position {a['average_position']}")
        if a["breaks_at"]:
            print("  where the chain breaks: " + ", ".join(f"{k} {n}" for k, n in a["breaks_at"].items()))
        print(f"  share of voice: {', '.join(f'{b} {v}%' for b, v in list(a['share_of_voice'].items())[:8])}")
        if a["untracked_recommended"]:
            print(f"  recommended but not tracked: {a['untracked_recommended']} -> add them to brand.json and rerun")
    else:
        named_counts = collections.Counter(b for r in row_list if r["type"] != "branded" for b in r["named"])
        print(f"  times named: {dict(named_counts.most_common())}")
    for w, v in summary["by_words"].items():
        print(f"  {w} words: mentioned {pct(v['mentioned'], v['answers'])}"
              + (f", recommended {pct(v['recommended'], v['recommended_filled'])}" if v["recommended_filled"] else ""))
    print(f"\nSources cited, by type: {dict(type_counts.most_common())}")
    print("Most cited: " + ", ".join(f"{d['domain']} ({d['answers']}, {d['type']})"
                                     for d in results["sources"]["top_domains"][:10]))
    cnn = [k for k, r in rows.items() if r["cited_not_named"]]
    if cnn:
        print(f"Cited without being named: {', '.join(cnn)}")
    if no_answer:
        print("No answer shown (left out of every rate): " + ", ".join(f"{e} {n}" for e, n in no_answer.items()))
    if unknown:
        print(f"\nIgnored (id not in questions.md): {', '.join(unknown)}")
    todo = sum(1 for r in row_list if r["type"] != "branded" and r["recommended"] is None)
    print(f"\nSaved {out_path}.")
    if todo:
        print(f"{todo} discovery answers still need 'recommended' (and 'tone'): read each one, fill them in, "
              "then run this again to get where the chain breaks. What you fill in is kept.")
    for w in warnings[:15]:
        print(f"  warning: {w}")


if __name__ == "__main__":
    main()
