#!/usr/bin/env python3
"""File the answers downloaded from collect.html into the run folder.

Usage:
  python3 -I import_answers.py geo answers.json [--to geo/answers] [--force]

Writes one file per answer: <to>/<engine>/<id>.md, and <id>-2.md, <id>-3.md for extra
samples. An engine that showed no answer (AI Overviews often don't appear) gets a file
holding only "[no answer shown]", which score_answers.py counts apart. Existing files with
different content are kept unless --force is given.
"""
import argparse
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import geolib as g  # noqa: E402

NO_ANSWER = "[no answer shown]"


def answer_path(to, answer):
    """Where one answer from the collection page goes, or None if its engine or id is not valid."""
    engine = re.sub(r"[^a-z0-9-]", "", str(answer.get("engine", "")).lower())
    qid = str(answer.get("id", "")).lower()
    try:
        sample = int(answer.get("sample") or 1)
    except (TypeError, ValueError):
        return None
    if not engine or not re.fullmatch(r"[qb]\d+", qid) or not 1 <= sample <= 20:
        return None
    return os.path.join(to, engine, qid + (f"-{sample}" if sample > 1 else "") + ".md")


def write_answer(to, answer, force=False):
    """Save one answer. Returns (status, path): written, same, kept (differs, not forced) or skipped."""
    path = answer_path(to, answer)
    text = NO_ANSWER if answer.get("no_answer") else str(answer.get("text", "")).strip()
    if not path or not text:
        return "skipped", path
    if os.path.exists(path):
        with open(path, encoding="utf-8") as fh:
            old = fh.read().strip()
        if old == text:
            return "same", path
        if not force:
            return "kept", path
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8") as fh:
        fh.write(text + "\n")
    return "written", path


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("run")
    ap.add_argument("file", help="answers.json downloaded from collect.html")
    ap.add_argument("--to", default="", help="answers folder (default: <run>/answers; use answers-<date> for a rerun)")
    ap.add_argument("--force", action="store_true", help="overwrite existing answers that differ")
    args = ap.parse_args()

    data = g.load_json(args.file)
    if not data or not isinstance(data.get("answers"), list):
        sys.exit(f"{args.file} is not an answers.json file from collect.html.")
    brand = g.load_brand(os.path.join(args.run, "brand.json")) or {}
    if brand.get("brand") and data.get("brand") and data["brand"] != brand["brand"]:
        sys.exit(f"{args.file} is for '{data['brand']}', but {args.run}/brand.json is for '{brand['brand']}'.")
    to = args.to or os.path.join(args.run, "answers")

    counts = {"written": 0, "same": 0, "kept": 0, "skipped": 0}
    for a in data["answers"]:
        status, path = write_answer(to, a, force=args.force)
        counts[status] += 1
        if status == "kept":
            print(f"kept existing {path} (differs; use --force to replace)")
    written, same, kept, skipped = counts["written"], counts["same"], counts["kept"], counts["skipped"]
    print(f"{written} answers written to {to}, {same} already there, {kept} kept, {skipped} skipped.")


if __name__ == "__main__":
    main()
