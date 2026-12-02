#!/usr/bin/env python3
"""Ask Claude every question, each in a fresh Claude Code run from an empty folder.

Usage:
  python3 -I collect_claude.py geo [--samples 3] [--parallel 4] [--to geo/answers] [--engine claude]

Uses the `claude` command the user already has: no API key. Each run starts in a new
empty temporary folder, so no project files or project instructions reach it; it may
search the web, as Claude does for a person. Questions marked * get --samples answers.
Answers already saved are skipped, so the command can be run again to finish a batch.
"""
import argparse
import concurrent.futures
import os
import shutil
import subprocess
import sys
import tempfile

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import geolib as g  # noqa: E402
from score_answers import load_questions  # noqa: E402

SUFFIX = ("\n\nAnswer as you would for a person asking this. Search the web if you normally would. "
          "End with the list of URLs you used.")


def ask(question, timeout):
    work = tempfile.mkdtemp(prefix="opengeo-")
    try:
        proc = subprocess.run(["claude", "-p", question + SUFFIX, "--allowedTools", "WebSearch,WebFetch"],
                              cwd=work, capture_output=True, text=True, timeout=timeout)
        return proc.stdout.strip(), proc.stderr.strip()[-300:]
    except subprocess.TimeoutExpired:
        return "", "timed out"
    finally:
        shutil.rmtree(work, ignore_errors=True)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("run")
    ap.add_argument("--samples", type=int, default=3, help="answers for questions marked * (close to buying)")
    ap.add_argument("--parallel", type=int, default=4)
    ap.add_argument("--timeout", type=int, default=420, help="seconds per answer")
    ap.add_argument("--to", default="", help="answers folder (default: <run>/answers)")
    ap.add_argument("--engine", default="claude", help="folder name for these answers")
    args = ap.parse_args()

    if not shutil.which("claude"):
        sys.exit("The `claude` command isn't available here. Give the user the questions to ask claude.ai instead "
                 "(collect.html with the claude-app engine).")
    brand = g.load_json(os.path.join(args.run, "brand.json"), {}) or {}
    questions = load_questions(os.path.join(args.run, "questions.md"))
    if not questions:
        sys.exit(f"{args.run}/questions.md has no question table.")

    # The user's own Claude Code instructions load in every folder. If they name the brand, the answers
    # are not those of a stranger: say so in the report.
    user_md = os.path.expanduser("~/.claude/CLAUDE.md")
    if brand.get("brand") and os.path.exists(user_md):
        with open(user_md, encoding="utf-8", errors="replace") as fh:
            if g.name_regex(brand["brand"]).search(g.fold(fh.read())):
                print(f"Warning: {user_md} mentions {brand['brand']}. Claude reads it in every run, so label the "
                      "Claude answers 'may know the brand' in the report.")

    folder = os.path.join(args.to or os.path.join(args.run, "answers"), args.engine)
    os.makedirs(folder, exist_ok=True)
    jobs = []
    for qid, q in questions.items():
        for s in range(1, (max(1, args.samples) if q["buying"] else 1) + 1):
            path = os.path.join(folder, qid + (f"-{s}" if s > 1 else "") + ".md")
            if not (os.path.exists(path) and os.path.getsize(path) > 0):
                jobs.append((qid, s, q["question"], path))
    print(f"{len(jobs)} answers to collect from Claude ({len(questions)} questions), {args.parallel} at a time.")

    failed = []
    with concurrent.futures.ThreadPoolExecutor(max_workers=max(1, args.parallel)) as pool:
        futures = {pool.submit(ask, question, args.timeout): (qid, s, path) for qid, s, question, path in jobs}
        for future in concurrent.futures.as_completed(futures):
            qid, s, path = futures[future]
            text, err = future.result()
            label = qid + (f"-{s}" if s > 1 else "")
            if text:
                with open(path, "w", encoding="utf-8") as fh:
                    fh.write(text + "\n")
                print(f"  {label}: {len(text)} characters")
            else:
                failed.append(label)
                print(f"  {label}: no answer ({err or 'empty'})")
    print(f"Done. Answers in {folder}." + (f" Failed: {', '.join(failed)}; run again to retry." if failed else ""))


if __name__ == "__main__":
    main()
