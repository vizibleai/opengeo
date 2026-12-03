#!/usr/bin/env python3
"""Compare two runs of the same audit: what moved, question by question.

Usage:
  python3 -I compare_runs.py geo [--before geo/results.json] [--after geo/results-answers-2026-12-20.json]

Default: the first run (results.json) against the most recent results-answers-<date>.json.
Prints the comparison and saves it as geo/compare-<after>.md. Both runs must have been
scored, and should use the same questions, engines and way of asking.
"""
import argparse
import collections
import glob
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import geolib as g  # noqa: E402


def states(results):
    """{(engine, id): {"n", "mentioned", "recommended" or None, "cited"}} over all samples."""
    brand = results["brand"]
    out = collections.defaultdict(lambda: {"n": 0, "mentioned": 0, "recommended": 0, "filled": 0, "cited": 0,
                                           "question": "", "type": ""})
    for row in results["answers"].values():
        if row["type"] == "branded":
            continue
        s = out[(row["engine"], row["id"])]
        s["n"] += 1
        s["question"], s["type"] = row["question"], row["type"]
        s["mentioned"] += row["brand_named"]
        s["cited"] += row["cites_brand"]
        if isinstance(row.get("recommended"), list):
            s["filled"] += 1
            s["recommended"] += brand in row["recommended"]
    return out


def level(before, after):
    """One comparable number per question, the same measure on both sides: the share of samples
    recommending the brand when both runs have recommendations filled in, else naming it."""
    if before["filled"] and after["filled"]:
        return before["recommended"] / before["filled"], after["recommended"] / after["filled"], "recommended"
    return before["mentioned"] / before["n"], after["mentioned"] / after["n"], "named"


def totals(st, engine=None):
    rows = [s for (e, _), s in st.items() if engine in (None, e)]
    n = sum(s["n"] for s in rows)
    filled = sum(s["filled"] for s in rows)
    return {"answers": n, "mentioned": sum(s["mentioned"] for s in rows), "cited": sum(s["cited"] for s in rows),
            "recommended": sum(s["recommended"] for s in rows), "filled": filled}


def rate(n, d):
    return f"{n}/{d} ({round(100 * n / d)}%)" if d else "-"


def domains(results):
    return {d["domain"]: d["answers"] for d in results.get("sources", {}).get("top_domains", [])}


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("run")
    ap.add_argument("--before", default="")
    ap.add_argument("--after", default="")
    args = ap.parse_args()

    before_path = args.before or os.path.join(args.run, "results.json")
    # Only dated runs (results-answers-2027-01-15.json): a second country's answers, scored as
    # results-answers-us.json, is another view of the same run, not a later one.
    dated = [p for p in glob.glob(os.path.join(args.run, "results-answers-*.json"))
             if re.fullmatch(r"results-answers-\d{4}-\d{2}-\d{2}\.json", os.path.basename(p))]
    after_path = args.after or (sorted(dated) or [""])[-1]
    if not after_path:
        sys.exit("No later run found: collect into geo/answers-<date>/, score it with "
                 "score_answers.py geo --answers geo/answers-<date>, then run this again.")
    before, after = g.load_json(before_path), g.load_json(after_path)
    if not before or not after:
        sys.exit(f"Could not read {before_path} or {after_path}.")
    b, a = states(before), states(after)

    lines = [f"# What moved: {before.get('generated', '?')} → {after.get('generated', '?')}", "",
             f"Before: `{before_path}`  ", f"After: `{after_path}`", ""]
    warnings = []
    eb, ea = {e for e, _ in b}, {e for e, _ in a}
    if eb != ea:
        warnings.append(f"Engines differ (before: {', '.join(sorted(eb))}; after: {', '.join(sorted(ea))}). "
                        "Only engines in both runs are compared.")
    qb, qa = {q for _, q in b}, {q for _, q in a}
    if qb != qa:
        warnings.append(f"Questions differ: {len(qb ^ qa)} are in only one run. Only questions in both are compared.")
    common = sorted(set(b) & set(a))
    if not common:
        sys.exit("The two runs have no engine and question in common.")
    for w in warnings:
        lines.append(f"> Warning: {w}")
    if warnings:
        lines.append("")

    lines += ["## Totals", "", "| Engine | Named before | Named after | Recommended before | Recommended after | "
              "Own site cited before | after |", "|---|---|---|---|---|---|---|"]
    for engine in sorted(eb & ea) + [None]:
        tb = totals({k: v for k, v in b.items() if k in common}, engine)
        ta = totals({k: v for k, v in a.items() if k in common}, engine)
        name = after.get("engines", {}).get(engine, engine) if engine else "**All**"
        lines.append(f"| {name} | {rate(tb['mentioned'], tb['answers'])} | {rate(ta['mentioned'], ta['answers'])} | "
                     f"{rate(tb['recommended'], tb['filled'])} | {rate(ta['recommended'], ta['filled'])} | "
                     f"{rate(tb['cited'], tb['answers'])} | {rate(ta['cited'], ta['answers'])} |")

    won, lost = [], []
    for key in common:
        lb, la, kind = level(b[key], a[key])
        if la > lb:
            won.append((key, lb, la, kind))
        elif la < lb:
            lost.append((key, lb, la, kind))

    def row(item):
        (engine, qid), lb, la, kind = item
        return f"| {after.get('engines', {}).get(engine, engine)} | {qid} | {a[(engine, qid)]['question']} | " \
               f"{round(100 * lb)}% → {round(100 * la)}% {kind} |"

    lines += ["", f"## Questions won or improved ({len(won)})", ""]
    if won:
        lines += ["| Engine | Id | Question | Change |", "|---|---|---|---|"] + [row(x) for x in won]
    else:
        lines.append("None.")
    lines += ["", f"## Questions lost or worse ({len(lost)})", ""]
    if lost:
        lines += ["| Engine | Id | Question | Change |", "|---|---|---|---|"] + [row(x) for x in lost]
    else:
        lines.append("None.")

    cb = before.get("summary", {}).get("all", {}).get("breaks_at") or {}
    ca = after.get("summary", {}).get("all", {}).get("breaks_at") or {}
    if cb or ca:
        lines += ["", "## Where the GEO chain breaks", "", "| Link | Before | After |", "|---|---|---|"]
        for link in ("read", "found", "cited", "lifted", "recommended", "unclaimed"):
            if cb.get(link) or ca.get(link):
                lines.append(f"| {link} | {cb.get(link, 0)} | {ca.get(link, 0)} |")
        lines.append("")
        lines.append("Answers that move from an early link (read, found) to a later one (lifted, recommended) "
                     "are progress, even before the brand is recommended.")

    sb = before.get("summary", {}).get("all", {}).get("share_of_voice", {})
    sa = after.get("summary", {}).get("all", {}).get("share_of_voice", {})
    if sb or sa:
        lines += ["", "## Share of voice", "", "| Brand | Before | After |", "|---|---|---|"]
        for brand in sorted(set(sb) | set(sa), key=lambda x: -sa.get(x, 0))[:12]:
            lines.append(f"| {brand} | {sb.get(brand, 0)}% | {sa.get(brand, 0)}% |")

    db, da = domains(before), domains(after)
    new = sorted((d for d in da if d not in db), key=lambda d: -da[d])[:10]
    gone = sorted((d for d in db if d not in da), key=lambda d: -db[d])[:10]
    lines += ["", "## Sources", "", f"Newly cited: {', '.join(new) or 'none'}  ",
              f"No longer cited: {', '.join(gone) or 'none'}"]
    lines += ["", "Answers vary from one day to the next. Treat a change on one sample as noise; "
                  "trust changes that hold across samples and engines."]

    text = "\n".join(lines) + "\n"
    stamp = after.get("generated") or "after"
    out = os.path.join(args.run, f"compare-{stamp}.md")
    with open(out, "w", encoding="utf-8") as fh:
        fh.write(text)
    print(text)
    print(f"Saved {out}")


if __name__ == "__main__":
    main()
