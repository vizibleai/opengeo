#!/usr/bin/env python3
"""Generate the technical fixes, ready to review and paste. Python standard library only.

Usage:
  python3 -I make_fixes.py geo [--out geo/fixes/technical]

Reads geo/brand.json and geo/site.json (run site_check.py first), and geo/results.json
when present. Writes, only where something needs fixing:
  robots.txt       the site's robots.txt with AI search crawlers unblocked (training bots untouched)
  llms.txt         a draft llms.txt: the brand in one sentence and its key pages
  schema.json      JSON-LD for the brand (Organization, plus the type that fits the business)
  redirects.csv    pages cited by AI answers that are now broken, with the closest live page
  README.md        what each file changes and why
Nothing is published. Every file is a draft for the user to check; values the script can't
know are marked TODO.
"""
import argparse
import csv
import difflib
import json
import os
import re
import sys
from urllib.parse import urlparse

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import geolib as g  # noqa: E402
import site_check as sc  # noqa: E402

SCHEMA_BY_TYPE = {
    "saas": "SoftwareApplication",
    "devtool": "SoftwareApplication",
    "ecommerce": "OnlineStore",
    "local": "LocalBusiness",
    "services": "ProfessionalService",
}


# ---------------------------------------------------------------- robots.txt

def robots_groups(lines):
    """[(agents, user-agent line indexes, rule line indexes)] for each group of a robots.txt, by line."""
    groups, current, last_was_agent = [], None, False
    for i, line in enumerate(lines):
        bare = line.split("#", 1)[0].strip()
        if ":" not in bare:
            continue
        key, value = (part.strip() for part in bare.split(":", 1))
        key = key.lower()
        if key == "user-agent":
            if current is None or not last_was_agent:
                current = ([], [], [])
                groups.append(current)
            current[0].append(value.lower())
            current[1].append(i)
            last_was_agent = True
        elif key == "sitemap":
            continue  # applies to the whole file, not to a group
        elif current is not None:
            current[2].append(i)
            last_was_agent = False
    return groups


def fix_robots(text, blocked_agents, key_paths, sitemap_url):
    """Returns (new robots.txt, list of changes). Only search, user and grounding agents are unblocked.

    The file is edited, not rewritten: every other line, comment and directive (Crawl-delay,
    Content-Signal, Host...) stays as it was. A group that only served a blocked agent is turned into
    comments, and the agent gets a group of its own at the end.
    """
    lines = (text or "").splitlines()
    groups = robots_groups(lines)
    parsed, sitemaps = sc.parse_robots(text)
    star_rules = [r for agents, rules in parsed if "*" in agents for r in rules]
    # Directives other than Allow and Disallow in the * group (Content-Signal, Crawl-delay...) are
    # copied into each new group, so the agent keeps the same terms as everyone else.
    star_extra = [lines[i].strip() for agents, _, rule_lines in groups if "*" in agents for i in rule_lines
                  if lines[i].split(":", 1)[0].strip().lower() not in ("allow", "disallow")]
    canonical = {a.lower(): a for a in sc.AI_AGENTS}
    changes, commented, added = [], set(), []
    for agent in blocked_agents:
        low = agent.lower()
        named = [grp for grp in groups if low in grp[0]]
        for agents, agent_lines, rule_lines in named:
            if all(a == low for a in agents):
                commented.update(agent_lines + rule_lines)
            else:
                commented.update(i for i, a in zip(agent_lines, agents) if a == low)
        # The same rules as everyone else, minus any rule that blocks a key page.
        keep = [(allow, p) for allow, p in star_rules
                if allow or not any(sc._pattern_regex(p).match(k) for k in key_paths if p)]
        if named:
            changes.append(f"{agent}: had its own rules blocking key pages; now follows the same rules as other "
                           "crawlers (its old lines are kept as comments).")
        else:
            changes.append(f"{agent}: the rules for all crawlers (*) blocked key pages; {agent} now gets its own group "
                           "that keeps your other rules but allows those pages.")
        added += ["", f"# Added by OpenGEO: lets {canonical.get(low, agent)} read your key pages.",
                  f"User-agent: {canonical.get(low, agent)}"]
        added += [f"{'Allow' if allow else 'Disallow'}: {pattern}" for allow, pattern in keep or [(True, "/")]]
        added += star_extra
    out = [("# " + line if i in commented and line.strip() else line) for i, line in enumerate(lines)]
    if commented:
        out = ["# Reviewed with OpenGEO: lines starting with \"# \" below were turned off. Check every change "
               "before publishing.", ""] + out
    else:
        out = ["# Reviewed with OpenGEO. Check every change before publishing.", ""] + out
    out += added
    if sitemap_url and not sitemaps:
        out += ["", f"Sitemap: {sitemap_url}"]
        changes.append(f"Added the sitemap: {sitemap_url}")
    return "\n".join(out).rstrip() + "\n", changes


# ---------------------------------------------------------------- llms.txt

def make_llms(brand, site):
    name = brand.get("brand", "")
    summary = brand.get("description") or f"{name} sells {brand.get('sells', 'TODO: what the brand sells')}."
    lines = [f"# {name}", "", f"> {summary}", ""]
    details = []
    if brand.get("sells"):
        details.append(f"- What it sells: {brand['sells']}")
    if brand.get("buyers"):
        details.append(f"- For: {brand['buyers']}")
    if brand.get("location") or brand.get("market"):
        details.append(f"- Where: {brand.get('location') or brand.get('market')}")
    if details:
        lines += details + [""]
    pages = [p for p in site.get("crawl", []) if p.get("status") == 200 and not p.get("noindex") and p.get("title")]
    key = [p for p in pages if sc.KEY_PAGE.search(urlparse(p["url"]).path or "")][:15] or pages[:15]
    lines.append("## Key pages")
    lines.append("")
    home = site.get("homepage", {})
    if home.get("url"):
        lines.append(f"- [{home.get('title') or name}]({home['url']}): TODO one line on what this page answers")
    for p in key:
        lines.append(f"- [{p['title']}]({p['url']}): TODO one line on what this page answers")
    lines += ["", "## Contact", "", "- TODO: contact page URL or email", ""]
    return "\n".join(lines)


# ---------------------------------------------------------------- schema

def make_schema(brand, site):
    base = (site.get("homepage", {}).get("url") or g.base_url(brand.get("domain", ""))).rstrip("/") + "/"
    same_as = site.get("brand", {}).get("same_as") or []
    org = {
        "@type": "Organization",
        "@id": base + "#organization",
        "name": brand.get("brand", ""),
        "url": base,
        "logo": "TODO: URL of a square logo, at least 112 x 112 px",
        "description": brand.get("description") or "TODO: one sentence: what the brand is, for whom, where",
        "sameAs": same_as or ["TODO: LinkedIn page URL", "TODO: main review site profile URL",
                              "TODO: Wikipedia or Wikidata URL, if there is one"],
    }
    graph = [org, {"@type": "WebSite", "@id": base + "#website", "url": base, "name": brand.get("brand", ""),
                   "publisher": {"@id": base + "#organization"}}]
    kind = SCHEMA_BY_TYPE.get(brand.get("type", ""))
    prices = site.get("pricing", {}).get("prices_as_text", [])
    if kind == "SoftwareApplication":
        graph.append({"@type": "SoftwareApplication", "name": brand.get("brand", ""),
                      "applicationCategory": "BusinessApplication", "operatingSystem": "Web",
                      "publisher": {"@id": base + "#organization"},
                      "offers": {"@type": "Offer", "price": "TODO (lowest plan, number only)",
                                 "priceCurrency": "TODO (EUR, USD...)",
                                 "url": site.get("pricing", {}).get("url") or "TODO: pricing page URL"},
                      "description": "TODO: what the product does, in one sentence"})
    elif kind == "LocalBusiness" or brand.get("type") == "local":
        graph.append({"@type": "LocalBusiness", "name": brand.get("brand", ""), "url": base,
                      "parentOrganization": {"@id": base + "#organization"},
                      "address": {"@type": "PostalAddress", "streetAddress": "TODO", "postalCode": "TODO",
                                  "addressLocality": brand.get("location") or "TODO", "addressCountry": brand.get("market") or "TODO"},
                      "telephone": "TODO (same format as on the site and Google Business Profile)",
                      "openingHoursSpecification": [{"@type": "OpeningHoursSpecification",
                                                     "dayOfWeek": ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday"],
                                                     "opens": "TODO 09:00", "closes": "TODO 18:00"}],
                      "geo": {"@type": "GeoCoordinates", "latitude": "TODO", "longitude": "TODO"}})
    elif kind == "OnlineStore":
        org["@type"] = ["Organization", "OnlineStore"]
        graph.append({"@type": "Product", "name": "TODO: one product (repeat on each product page)",
                      "brand": {"@id": base + "#organization"}, "image": "TODO", "description": "TODO",
                      "sku": "TODO", "offers": {"@type": "Offer", "price": "TODO", "priceCurrency": "TODO",
                                                "availability": "https://schema.org/InStock", "url": "TODO"},
                      "_note": "Put this block on each product page with that product's facts, not on the homepage."})
    elif kind == "ProfessionalService":
        graph.append({"@type": "Service", "name": "TODO: main service", "provider": {"@id": base + "#organization"},
                      "areaServed": brand.get("location") or brand.get("market") or "TODO",
                      "description": "TODO: what the service includes, for whom"})
    return {"@context": "https://schema.org", "@graph": graph}, prices


# ---------------------------------------------------------------- redirects

def broken_citations(brand, results, site, base, rewrite):
    if not results:
        return []
    urls = sorted({u for row in results.get("answers", {}).values() for u in row.get("cited_urls", [])
                   if g.owned_by(g.host_of(u), brand.get("domain", ""))})
    live = [p["url"] for p in site.get("crawl", []) if p.get("status") == 200]
    live_paths = [urlparse(u).path for u in live]
    out = []
    for url in urls[:60]:
        res = g.fetch(rewrite(url), tries=2)
        if res["status"] in (404, 410):  # a network error (status 0) proves nothing about the page
            path = urlparse(url).path
            match = difflib.get_close_matches(path, live_paths, n=1, cutoff=0.3)
            target = live[live_paths.index(match[0])] if match else base + "/"
            out.append((url, res["status"], target))
    return out


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("run")
    ap.add_argument("--out", default="")
    ap.add_argument("--base-url", default="", help=argparse.SUPPRESS)  # tests
    args = ap.parse_args()

    brand = g.load_brand(os.path.join(args.run, "brand.json"))
    site = g.load_json(os.path.join(args.run, "site.json"))
    if not brand or not site:
        sys.exit(f"Needs {args.run}/brand.json and {args.run}/site.json: run site_check.py first.")
    results = g.load_json(os.path.join(args.run, "results.json"))
    out = args.out or os.path.join(args.run, "fixes", "technical")
    os.makedirs(out, exist_ok=True)
    base = args.base_url.rstrip("/") or g.base_url(brand.get("domain") or site.get("domain", ""))
    rewrite = (lambda u: base + urlparse(u).path) if args.base_url else (lambda u: u)
    readme = ["# Technical fixes", "",
              "Drafts generated by OpenGEO from this audit. Check each one, fill in every TODO, then publish it "
              "yourself or give it to whoever runs the site.", ""]
    made = []

    # robots.txt
    agents = site.get("robots_txt", {}).get("agents", {})
    # Google-Extended covers Gemini's training as well as its answers: unblocking it is the user's call.
    blocked = [a for a, v in agents.items() if v.get("blocked_paths") and v.get("role") in ("search", "user", "grounding")
               and a != "Google-Extended"]
    extended_blocked = bool((agents.get("Google-Extended") or {}).get("blocked_paths"))
    if blocked:
        current = g.fetch(base + "/robots.txt")
        text = current["text"] if current["status"] == 200 else ""
        sitemap = (site.get("sitemap", {}).get("files") or [""])[0]
        new, changes = fix_robots(text, blocked, site["robots_txt"].get("paths_checked", ["/"]), sitemap)
        with open(os.path.join(out, "robots.txt"), "w", encoding="utf-8") as fh:
            fh.write(new)
        made.append("robots.txt")
        readme += ["## robots.txt", "", "Unblocks the AI crawlers that answer questions or fetch pages for people. "
                   "Crawlers that only collect training data are left as they were: blocking them is your choice.", ""]
        readme += [f"- {c}" for c in changes] + [""]
        training = site["robots_txt"].get("training_blocked", [])
        if training:
            readme += [f"Still blocked (training only): {', '.join(training)}.", ""]
    if extended_blocked:
        if "robots.txt" not in made:
            readme += ["## robots.txt", ""]
        readme += ["Google-Extended is blocked. It controls both whether Gemini trains on your pages and whether "
                   "Gemini apps use them in answers, so it stays as it is: unblock it yourself if being in Gemini's "
                   "answers matters more to you than keeping your pages out of its training.", ""]

    # llms.txt
    llms = site.get("llms_txt", {})
    if not llms.get("present") or not llms.get("has_summary"):
        with open(os.path.join(out, "llms.txt"), "w", encoding="utf-8") as fh:
            fh.write(make_llms(brand, site))
        made.append("llms.txt")
        readme += ["## llms.txt", "", "A short file at the root of the site (`/llms.txt`) that says what the brand is "
                   "and lists its key pages, for AI agents that read sites. Replace each TODO with one line saying what "
                   "the page answers. It's cheap; don't expect it to change rankings on its own.", ""]

    # schema
    gaps = " ".join(site.get("brand", {}).get("gaps", []))
    have = {str(t).lower() for t in site.get("homepage", {}).get("schema_types", [])}
    wanted = SCHEMA_BY_TYPE.get(brand.get("type", ""), "").lower()
    missing_type = bool(wanted) and wanted not in have and not (wanted == "onlinestore" and "store" in have)
    if "Organization" in gaps or "sameAs" in gaps or "schema has no description" in gaps or missing_type:
        schema, prices = make_schema(brand, site)
        with open(os.path.join(out, "schema.json"), "w", encoding="utf-8") as fh:
            json.dump(schema, fh, ensure_ascii=False, indent=2)
            fh.write("\n")
        made.append("schema.json")
        readme += ["## schema.json", "", "JSON-LD describing the brand. Put it in the homepage's HTML inside "
                   "`<script type=\"application/ld+json\">...</script>`, after filling every TODO with true facts. "
                   "`sameAs` should list the brand's real profiles: it is how engines connect the site to what others "
                   "say about the brand.", ""]
        if prices:
            readme += [f"Prices found on the pricing page, for the offer: {', '.join(prices[:6])}.", ""]
        readme += ["Check it with Google's Rich Results Test or the Schema.org validator before publishing.", ""]

    # redirects
    broken = broken_citations(brand, results, site, base, rewrite)
    if broken:
        with open(os.path.join(out, "redirects.csv"), "w", encoding="utf-8", newline="") as fh:
            writer = csv.writer(fh)
            writer.writerow(["cited_url", "status", "redirect_to"])
            writer.writerows(broken)
        made.append("redirects.csv")
        readme += ["## redirects.csv", "", f"{len(broken)} pages of the site that AI answers cite are broken. Redirect "
                   "each (301) to the page in `redirect_to`, after checking it is the closest match.", ""]

    if not made:
        readme += ["Nothing technical to fix: crawlers can reach the site, llms.txt and the brand schema are in place.", ""]
    with open(os.path.join(out, "README.md"), "w", encoding="utf-8") as fh:
        fh.write("\n".join(readme))
    print(f"Saved in {out}: {', '.join(made + ['README.md'])}")
    for line in readme[4:]:
        if line.startswith("- "):
            print(" ", line)


if __name__ == "__main__":
    main()
