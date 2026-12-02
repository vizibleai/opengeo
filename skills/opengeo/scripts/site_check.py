#!/usr/bin/env python3
"""Can AI assistants reach and understand a website? Python standard library only.

Usage:
  python3 -I site_check.py example.com [--brand "Example"] [--crawl 40]
                           [--pricing /pricing] [--out geo/site.json]

Checks AI crawler access (robots.txt and CDN blocking), text readable without
JavaScript, noindex and canonicals, the sitemap, llms.txt, prices as text, and
whether the brand describes itself the same way in titles, descriptions, schema
and llms.txt. Crawls up to --crawl pages from the sitemap, key pages first.
Only sends requests to the audited site (and its subdomains).
"""
import argparse
import os
import re
import sys
import time
from urllib.parse import urljoin, urlparse
import xml.etree.ElementTree as ET

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import geolib as g  # noqa: E402

# robots.txt tokens. role: "search" builds an engine's index or fetches pages for its answers,
# "user" fetches a page when a person asks the assistant, "training" collects training data,
# "grounding" is a robots.txt token only (no crawler of its own) controlling Gemini's use.
AI_AGENTS = {
    "OAI-SearchBot": ("search", "ChatGPT search"),
    "ChatGPT-User": ("user", "ChatGPT, when a person asks it to open a page"),
    "GPTBot": ("training", "OpenAI model training"),
    "PerplexityBot": ("search", "Perplexity"),
    "Perplexity-User": ("user", "Perplexity, when a person asks"),
    "Claude-SearchBot": ("search", "Claude search"),
    "Claude-User": ("user", "Claude, when a person asks"),
    "ClaudeBot": ("training", "Anthropic model training"),
    "Googlebot": ("search", "Google Search, AI Overviews and AI Mode"),
    "Google-Extended": ("grounding", "Gemini apps and Gemini training"),
    "Bingbot": ("search", "Bing and Copilot"),
    "DuckAssistBot": ("search", "DuckDuckGo AI answers"),
    "Applebot": ("search", "Siri and Spotlight"),
    "Applebot-Extended": ("training", "Apple model training"),
    "MistralAI-User": ("user", "Le Chat (Mistral), when a person asks"),
    "Meta-ExternalAgent": ("training", "Meta AI"),
    "Amazonbot": ("search", "Alexa and Amazon answers"),
    "CCBot": ("training", "Common Crawl, used to train many models"),
}

# User agents sent to compare what a CDN or firewall returns to AI crawlers.
CRAWLER_UAS = {
    "OAI-SearchBot": "Mozilla/5.0 AppleWebKit/537.36 (KHTML, like Gecko); compatible; OAI-SearchBot/1.3; +https://openai.com/searchbot",
    "ChatGPT-User": "Mozilla/5.0 AppleWebKit/537.36 (KHTML, like Gecko); compatible; ChatGPT-User/1.0; +https://openai.com/bot",
    "GPTBot": "Mozilla/5.0 AppleWebKit/537.36 (KHTML, like Gecko); compatible; GPTBot/1.2; +https://openai.com/gptbot",
    "PerplexityBot": "Mozilla/5.0 AppleWebKit/537.36 (KHTML, like Gecko; compatible; PerplexityBot/1.0; +https://perplexity.ai/perplexitybot)",
    "Claude-User": "Mozilla/5.0 AppleWebKit/537.36 (KHTML, like Gecko; compatible; Claude-User/1.0; +Claude-User@anthropic.com)",
    "Googlebot": "Mozilla/5.0 (compatible; Googlebot/2.1; +http://www.google.com/bot.html)",
    "Bingbot": "Mozilla/5.0 AppleWebKit/537.36 (KHTML, like Gecko; compatible; bingbot/2.0; +http://www.bing.com/bingbot.htm) Chrome/132.0 Safari/537.36",
}

CDN_CAVEAT = ("The CDN test sends each crawler's user agent from this computer's IP address. "
              "CDNs such as Cloudflare check real crawlers by IP, so a fake crawler can be blocked while "
              "the real one gets in, or the other way round. Confirm in the CDN's bot settings or logs "
              "before changing anything.")

KEY_PAGE = re.compile(
    r"/(pricing|prices?|tarifs?|prix|preise|precios|plans?|offres?|blog|articles?|guides?|resources?|"
    r"ressources|learn|docs?|documentation|faq|compare|comparatifs?|comparisons?|vs|alternatives?|"
    r"products?|produits?|shop|boutique|collections?|services?|solutions?|features?|fonctionnalites|"
    r"use-cases?|cas-d-usage|customers?|clients?|case-stud|temoignages|integrations?|locations?|"
    r"magasins?|contact)(/|$|-)", re.I)
LOW_VALUE = re.compile(
    r"/(terms|tos|privacy|legal|cookies?|cgu|cgv|mentions-legales|confidentialite|careers|jobs|"
    r"recrutement|emplois?|press|presse|login|signin|signup|register|account|cart|panier|checkout|"
    r"wp-admin|tag|author|page/\d+)(/|$|-)", re.I)
LANG_SEGMENT = re.compile(r"^[a-z]{2}([-_][a-zA-Z]{2})?$")
PRICING_PATH = re.compile(r"/(pricing|prices?|tarifs?|prix|preise|precios|plans?|offres?)(/|$|\?)", re.I)
MONEY = re.compile(
    r"(?:[$€£¥₹]|\b(?:usd|eur|gbp|chf|cad|aud)\b)\s?\d[\d\s.,]*"
    r"|\d[\d\s.,]*\s?(?:[$€£]|\b(?:usd|eur|gbp|chf|euros?|dollars?)\b)", re.I)
CHALLENGE = re.compile(r"just a moment|challenge-platform|cf-chl|captcha|attention required|"
                       r"access denied|verify you are (a )?human|ddos protection", re.I)


# ---------------------------------------------------------------- robots.txt

def parse_robots(text):
    """Returns (groups, sitemaps). groups: list of (agents, rules), rules: (allow, pattern)."""
    groups, sitemaps = [], []
    agents, rules, last_was_agent = [], [], False
    for line in (text or "").splitlines():
        line = line.split("#", 1)[0].strip()
        if ":" not in line:
            continue
        key, value = (part.strip() for part in line.split(":", 1))
        key = key.lower()
        if key == "user-agent":
            if not last_was_agent and (agents or rules):
                groups.append((agents, rules))
                agents, rules = [], []
            agents.append(value.lower())
            last_was_agent = True
        elif key in ("allow", "disallow"):
            last_was_agent = False
            if agents:
                rules.append((key == "allow", value))
        elif key == "sitemap":
            sitemaps.append(value)
    if agents:
        groups.append((agents, rules))
    return groups, sitemaps


def rules_for(groups, agent):
    """Rules that apply to a crawler: its own groups if any name it, else the * groups."""
    agent = agent.lower()
    mine = [r for agents, rules in groups if agent in agents for r in rules]
    if any(agent in agents for agents, _ in groups):
        return mine
    return [r for agents, rules in groups if "*" in agents for r in rules]


def _pattern_regex(pattern):
    anchored = pattern.endswith("$")
    body = re.escape(pattern.rstrip("$")).replace(r"\*", ".*")
    return re.compile("^" + body + ("$" if anchored else ""))


def is_allowed(groups, agent, path):
    """Google's rules: the longest matching pattern wins, Allow wins a tie, empty Disallow allows."""
    best_len, allowed = -1, True
    for allow, pattern in rules_for(groups, agent):
        if pattern == "":
            continue
        if _pattern_regex(pattern).match(path):
            length = len(pattern)
            if length > best_len or (length == best_len and allow):
                best_len, allowed = length, allow
    return allowed


# ---------------------------------------------------------------- sitemap

def read_sitemaps(urls, max_files=8, rewrite=lambda u: u, keep=lambda u: True):
    """Returns (page URLs, lastmod dates, errors, the sitemap files that were read).

    keep(url) says whether a URL belongs to the audited site: other hosts are never fetched.
    """
    found, lastmods, errors, seen, read = [], [], [], set(), []
    queue = [rewrite(u) for u in urls if keep(u)]
    while queue and len(seen) < max_files:
        url = queue.pop(0)
        if url in seen:
            continue
        seen.add(url)
        res = g.fetch(url)
        if res["status"] != 200:
            errors.append(f"{url}: {res['status'] or res['error']}")
            continue
        text = res["text"].lstrip()
        if re.search(r"<!(DOCTYPE|ENTITY)", text[:4000], re.I):  # a sitemap never needs them; they can blow up the parser
            errors.append(f"{url}: declares a DOCTYPE or entities, not read")
            continue
        try:
            root = ET.fromstring(text.encode("utf-8"))
        except ET.ParseError:
            errors.append(f"{url}: not valid XML")
            continue
        read.append(url)
        tag = root.tag.split("}")[-1]
        for node in root:
            loc = lastmod = None
            for child in node:
                name = child.tag.split("}")[-1]
                if name == "loc":
                    loc = (child.text or "").strip()
                elif name == "lastmod":
                    lastmod = (child.text or "").strip()[:10]
            if not loc or not keep(loc):
                continue
            if tag == "sitemapindex":
                queue.append(rewrite(loc))
            else:
                found.append(loc)
                if lastmod:
                    lastmods.append(lastmod)
    return found, lastmods, errors, read


def crawl_order(urls, base_host):
    """Key pages first, one per section in turn; low-value pages last."""
    own = []
    for u in dict.fromkeys(urls):
        if g.owned_by(g.host_of(u), base_host):
            own.append(u)
    key, other, low = [], [], []
    for u in own:
        path = urlparse(u).path or "/"
        (low if LOW_VALUE.search(path) else key if KEY_PAGE.search(path) else other).append(u)
    by_section = {}
    for u in key:
        parts = [x for x in urlparse(u).path.strip("/").split("/") if x]
        if parts and LANG_SEGMENT.match(parts[0]):  # /en/blog/... -> section "blog"
            parts = parts[1:]
        section = parts[0] if parts else ""
        by_section.setdefault(section, []).append(u)
    ordered = []
    while any(by_section.values()):
        for section in list(by_section):
            if by_section[section]:
                ordered.append(by_section[section].pop(0))
    return ordered + other + low


# ---------------------------------------------------------------- checks

def page_summary(res):
    page = g.parse_page(res["text"], res["url"])
    noindex = page.noindex or "noindex" in res["headers"].get("x-robots-tag", "").lower()
    text = page.text
    return page, {
        "url": res["url"],
        "status": res["status"],
        "title": page.title,
        "description": page.meta.get("description", ""),
        "h1": [t for level, t in page.headings if level == 1],
        "text_chars": len(text),
        "words": len(g.words(page.main_text)),
        "html_bytes": len(res["text"]),
        "canonical": page.canonical,
        "noindex": noindex,
        "schema_types": page.schema_types,
        "lang": page.lang,
        "hreflang": sorted(set(page.hreflangs)),
    }


def problem(found, severity, what, where, fix):
    found.append({"severity": severity, "what": what, "where": where, "fix": fix})


def check_page(info, problems):
    url = info["url"]
    if info["status"] != 200:
        problem(problems, "high", f"Page answers {info['status'] or 'nothing'}", url,
                "Fix or redirect it to the closest live page.")
        return
    if info["noindex"]:
        problem(problems, "high", "Marked noindex: search engines and AI answers built on them skip it", url,
                "Remove the noindex tag or X-Robots-Tag header if this page should be found.")
    if not info["canonical"]:
        problem(problems, "low", "No canonical URL", url, "Add <link rel=\"canonical\"> pointing to the page itself.")
    elif g.host_of(info["canonical"]) and urlparse(info["canonical"]).path.rstrip("/") != urlparse(url).path.rstrip("/"):
        problem(problems, "medium", f"Canonical points elsewhere ({info['canonical']})", url,
                "Check it is intended; a wrong canonical hides the page.")
    if info["text_chars"] < 400 and info["html_bytes"] > 15000:
        problem(problems, "high", "Almost no text without JavaScript: most AI crawlers see an empty page", url,
                "Render the content on the server (SSR or static generation).")
    elif info["words"] < 120 and not re.search(r"/(contact|nous-contacter)(/|$)", urlparse(url).path, re.I):
        problem(problems, "medium", f"Thin page: {info['words']} words of content", url,
                "Add the facts a buyer needs, or merge it with a stronger page.")


ORG_TYPES = {"organization", "corporation", "localbusiness", "store", "restaurant", "onlinestore",
             "onlinebusiness", "professionalservice", "ngo", "educationalorganization"}


def is_org_type(t):
    t = str(t).lower()
    return t in ORG_TYPES or t.endswith("business") or t.endswith("store") or t.endswith("organization")


def brand_consistency(brand, home_page, home, llms_text, about):
    """Side-by-side self-descriptions, and the obvious gaps."""
    orgs = [o for o in home_page.jsonld if any(is_org_type(t) for t in g.as_list(o.get("@type")))]
    org = orgs[0] if orgs else {}
    summary = ""
    for line in (llms_text or "").splitlines():
        if line.startswith(">"):
            summary = line.lstrip("> ").strip()
            break
    places = {
        "homepage title": home["title"],
        "homepage meta description": home["description"],
        "homepage og:description": home_page.meta.get("og:description", ""),
        "schema Organization name": str(org.get("name", "")),
        "schema Organization description": str(org.get("description", "")),
        "llms.txt summary": summary,
        "about page title": about.get("title", "") if about else "",
        "about page description": about.get("description", "") if about else "",
    }
    gaps = []
    if not org:
        gaps.append("No Organization (or LocalBusiness) schema on the homepage: AI has no structured identity card for the brand.")
    else:
        if not g.as_list(org.get("sameAs")):
            gaps.append("Organization schema has no sameAs links to the brand's profiles (LinkedIn, review sites, Wikipedia...).")
        if not org.get("description"):
            gaps.append("Organization schema has no description.")
    if brand:
        rx = g.name_regex(brand)
        for where in ("homepage title", "homepage meta description", "schema Organization name", "llms.txt summary"):
            if places[where] and not rx.search(g.fold(places[where])):
                gaps.append(f"The brand name doesn't appear in the {where}.")
    if not home["description"]:
        gaps.append("The homepage has no meta description: engines write their own summary of the brand.")
    return {"descriptions": places, "same_as": g.as_list(org.get("sameAs")), "gaps": gaps}


def llms_info(base):
    res = g.fetch(urljoin(base, "/llms.txt"))
    text = res["text"] if res["status"] == 200 else ""
    is_html = bool(re.search(r"<html|<!doctype", text[:500], re.I))
    present = res["status"] == 200 and not is_html and len(text.strip()) > 0
    return {
        "status": res["status"],
        "present": present,
        "lines": len(text.splitlines()) if present else 0,
        "links": len(re.findall(r"\]\((https?://[^)]+)\)", text)) if present else 0,
        "has_title": present and text.lstrip().startswith("# "),
        "has_summary": present and any(l.startswith(">") for l in text.splitlines()),
        "full_version": g.fetch(urljoin(base, "/llms-full.txt"))["status"] == 200 if present else False,
    }, (text if present else "")


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("domain")
    ap.add_argument("--brand", default="", help="brand name, for the consistency check")
    ap.add_argument("--crawl", type=int, default=40, help="pages to crawl from the sitemap (0 to skip)")
    ap.add_argument("--pricing", default="", help="path of the pricing page if it can't be found")
    ap.add_argument("--out", default="geo/site.json")
    ap.add_argument("--base-url", default="", help=argparse.SUPPRESS)  # tests: audit a local server
    args = ap.parse_args()

    base = args.base_url.rstrip("/") or g.base_url(args.domain)
    domain = g.host_of(args.domain)
    problems = []
    out = {"domain": domain, "checked_at": time.strftime("%Y-%m-%d"), "problems": problems}

    # Homepage, as a browser
    res = g.fetch(base + "/")
    if not res["status"]:
        print(f"Could not reach {base}: {res['error']}", file=sys.stderr)
        sys.exit(1)
    home_page, home = page_summary(res)
    out["homepage"] = home
    check_page(home, problems)

    # robots.txt
    robots = g.fetch(base + "/robots.txt")
    robots_text = robots["text"] if robots["status"] == 200 else ""
    groups, robot_sitemaps = parse_robots(robots_text)
    links = [h for h, _, _ in home_page.links if g.owned_by(g.host_of(h), domain) or h.startswith(base)]
    key_paths = ["/"] + sorted({urlparse(h).path for h in links if KEY_PAGE.search(urlparse(h).path or "")})[:8]
    access = {}
    for agent, (role, what) in AI_AGENTS.items():
        blocked = [p for p in key_paths if not is_allowed(groups, agent, p)]
        access[agent] = {"role": role, "used_by": what, "blocked_paths": blocked}
        if blocked and role in ("search", "user", "grounding"):
            sev = "high" if "/" in blocked else "medium"
            problem(problems, sev, f"robots.txt blocks {agent} ({what}) on {', '.join(blocked)}", base + "/robots.txt",
                    f"Allow {agent}, unless you really want to stay out of {what}.")
    out["robots_txt"] = {"status": robots["status"], "paths_checked": key_paths, "agents": access,
                         "training_blocked": sorted(a for a, v in access.items()
                                                    if v["role"] == "training" and "/" in v["blocked_paths"])}

    # CDN / firewall: same homepage, fetched as each crawler
    browser_ok = res["status"] == 200 and not CHALLENGE.search(res["text"][:5000])
    cdn = {}
    for agent, ua in CRAWLER_UAS.items():
        r = g.fetch(base + "/", ua=ua, tries=1)
        challenged = r["status"] in (403, 429, 503) or bool(CHALLENGE.search(r["text"][:5000]) and len(r["text"]) < 30000)
        cdn[agent] = {"status": r["status"], "challenged": challenged}
        if browser_ok and challenged:
            problem(problems, "high", f"The homepage blocks or challenges {agent} (status {r['status']}) but not a browser",
                    base + "/", "Allow verified AI crawlers in the CDN or firewall bot settings (not in robots.txt).")
    out["cdn"] = {"results": cdn, "caveat": CDN_CAVEAT}

    # llms.txt
    llms, llms_text = llms_info(base)
    out["llms_txt"] = llms
    if not llms["present"]:
        problem(problems, "low", "No llms.txt", base + "/llms.txt",
                "Add one: a short summary of the brand and links to its key pages. Cheap, helps agents; don't expect it to move rankings alone.")

    # Sitemap
    sitemap_urls = robot_sitemaps or [base + "/sitemap.xml", base + "/sitemap_index.xml"]
    # With --base-url (tests), the sitemap still names the real domain: map its URLs to the local server.
    local = (lambda u: base + urlparse(u).path) if args.base_url else (lambda u: u)
    urls, lastmods, sm_errors, sm_files = read_sitemaps(sitemap_urls, rewrite=local,
                                                        keep=lambda u: g.owned_by(g.host_of(u), domain)
                                                        or g.host_of(u) == g.host_of(base))
    urls = [local(u) for u in urls]
    distinct = sorted(set(lastmods))
    out["sitemap"] = {"files": sm_files, "errors": sm_errors, "urls": len(urls),
                      "with_lastmod": len(lastmods), "newest_lastmod": distinct[-1] if distinct else "",
                      "distinct_lastmod_dates": len(distinct)}
    if not urls:
        problem(problems, "medium", "No sitemap found, or it lists no pages", base + "/sitemap.xml",
                "Publish a sitemap and reference it in robots.txt; submit it in Google Search Console and Bing Webmaster Tools.")
    elif len(urls) > 20 and len(distinct) == 1:
        problem(problems, "low", "Every page in the sitemap has the same last-modified date", sm_files[-1],
                "Use each page's real last change date; a fake date makes freshness useless.")
    elif len(urls) > 20 and len(lastmods) < len(urls) / 2:
        problem(problems, "low", "Most sitemap pages have no last-modified date", sm_files[-1],
                "Add <lastmod> with each page's real last change date.")

    # Pricing page
    pricing_url = urljoin(base, args.pricing) if args.pricing else next(
        (u for u in urls + links if PRICING_PATH.search(urlparse(u).path + "/")), "")
    if pricing_url:
        r = g.fetch(pricing_url)
        page, info = page_summary(r)
        prices = list(dict.fromkeys(m.strip() for m in MONEY.findall(page.text)))[:20]
        out["pricing"] = {"url": r["url"], "status": r["status"], "prices_as_text": prices,
                          "text_chars": info["text_chars"]}
        if r["status"] == 200 and not prices:
            problem(problems, "high", "No price readable as text on the pricing page", r["url"],
                    "Write every price and limit as text in the HTML, not only in images, sliders or JavaScript widgets.")
    else:
        out["pricing"] = {"url": "", "note": "No pricing page found. Fine for brands that don't publish prices; "
                                             "otherwise AI quotes prices from third-party pages."}

    # Crawl key pages
    crawled = []
    order = crawl_order(urls, g.host_of(base))
    for url in order[: max(0, args.crawl)]:
        if url.rstrip("/") == base.rstrip("/"):
            continue
        r = g.fetch(url)
        _, info = page_summary(r)
        info["url"] = url
        check_page(info, problems)
        crawled.append(info)
    out["crawl"] = crawled

    # Brand consistency
    about_url = next((u for u in urls + links if re.search(r"/(about|a-propos|qui-sommes-nous|about-us|notre-histoire)(/|$)",
                                                            urlparse(u).path, re.I)), "")
    about = page_summary(g.fetch(about_url))[1] if about_url else None
    out["brand"] = brand_consistency(args.brand, home_page, home, llms_text, about)
    out["languages"] = home["hreflang"] or ([home["lang"]] if home["lang"] else [])

    order_sev = {"high": 0, "medium": 1, "low": 2}
    problems.sort(key=lambda p: order_sev[p["severity"]])
    os.makedirs(os.path.dirname(os.path.abspath(args.out)), exist_ok=True)
    g.save_json(args.out, out)

    # Summary
    print(f"\n{domain}: homepage {home['status']}, {home['words']} words readable without JavaScript")
    blocked = [a for a, v in access.items() if v["blocked_paths"] and v["role"] != "training"]
    print(f"AI crawlers blocked in robots.txt: {', '.join(blocked) or 'none'}"
          f" | training bots blocked: {', '.join(out['robots_txt']['training_blocked']) or 'none'}")
    print(f"Sitemap: {len(urls)} pages | llms.txt: {'yes' if llms['present'] else 'no'}"
          f" | pricing: {', '.join(out['pricing'].get('prices_as_text', [])[:4]) or 'no prices found'}")
    print(f"Pages crawled: {len(crawled)}")
    if out["brand"]["gaps"]:
        print("\nBrand identity gaps:")
        for gap in out["brand"]["gaps"]:
            print(f"  - {gap}")
    if problems:
        print(f"\n{len(problems)} problems, worst first:")
        for p in problems[:25]:
            print(f"  [{p['severity']}] {p['what']} — {p['where']}")
        if len(problems) > 25:
            print(f"  ... and {len(problems) - 25} more in {args.out}")
    else:
        print("\nNo problems found by the automatic checks.")
    print(f"\nSaved {args.out}\n{CDN_CAVEAT}")


if __name__ == "__main__":
    main()
