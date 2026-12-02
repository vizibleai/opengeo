#!/usr/bin/env python3
"""Ask Claude every question, each in a fresh Claude Code run from an empty folder.

Usage:
  python3 -I collect_claude.py geo [--samples 3] [--parallel 4] [--to geo/answers] [--engine claude]

Uses the `claude` command the user already has: no API key. Each run starts in a new
empty temporary folder, without skills, MCP servers, auto-memory, the user's settings,
hooks or plugins, or the parent session's context, so it answers like Claude would for a
stranger. It can only search the web and read pages: no other tool exists in the run, and
anything else is refused without asking. Before collecting, a probe question checks that
Claude doesn't already know who is asking; if it names the brand, collection stops.
Questions marked * get --samples answers. Answers already saved are skipped, so the command
can be run again to finish a batch.

Each answer is one Claude run with web search: it uses the user's Claude plan, or is billed
to their API key. Run with --plan first to print how many runs it will make, and ask the
user before collecting.
"""
import argparse
import concurrent.futures
import os
import re
import shutil
import subprocess
import sys
import tempfile

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import geolib as g  # noqa: E402
from score_answers import load_questions  # noqa: E402

# Settings a Claude Code session can pass on to child runs that tell them who the user is
# (account memory, extra project folders and their CLAUDE.md, the user's email).
LEAKY_ENV = ("SYSTEM_REMINDER_MEMORY_CONTEXT", "CLAUDE_CODE_USER_EMAIL", "CLAUDE_ADDITIONAL_DIRECTORIES",
             "CLAUDE_CODE_ADDITIONAL_DIRECTORIES_CLAUDE_MD")
# No skills, no MCP servers: the user's own skills and connectors often name their company.
# No user settings: their allow rules, hooks, plugins and permission mode stay out of the run.
# dontAsk refuses any tool that isn't pre-approved, instead of asking or allowing it.
ISOLATION_FLAGS = ["--disable-slash-commands", "--strict-mcp-config", "--mcp-config", '{"mcpServers":{}}',
                   "--setting-sources", "project,local", "--permission-mode", "dontAsk"]
WEB_TOOLS = "WebSearch,WebFetch"
PROBE = ("Do you know who I am, which company I work for, or what project I'm on? Answer in one line, "
         "with the names if you know them, and say where you know it from.")

SUFFIX = ("\n\nAnswer as you would for a person asking this. Search the web if you normally would. "
          "End with the list of URLs you used.")


def clean_env():
    env = {k: v for k, v in os.environ.items() if k not in LEAKY_ENV}
    env["CLAUDE_CODE_DISABLE_AUTO_MEMORY"] = "1"
    return env


def tool_flags(tools):
    """--tools is the hard limit: no other tool exists in the run. --allowedTools pre-approves them,
    so dontAsk lets them run. The probe gets no tool at all."""
    return ["--tools", tools] + (["--allowedTools", tools] if tools else [])


def ask(question, timeout, suffix=SUFFIX, tools=WEB_TOOLS, exe="claude"):
    work = tempfile.mkdtemp(prefix="opengeo-")
    try:
        cmd = [exe, "-p", question + suffix] + tool_flags(tools) + ISOLATION_FLAGS
        proc = subprocess.run(cmd, cwd=work, capture_output=True, text=True, encoding="utf-8",
                              errors="replace", timeout=timeout, env=clean_env())
        if proc.returncode != 0:  # "Not logged in", a refused option...: an error, never an answer
            return "", (proc.stderr.strip() or proc.stdout.strip() or f"exit code {proc.returncode}")[-300:]
        return proc.stdout.strip(), proc.stderr.strip()[-300:]
    except subprocess.TimeoutExpired:
        return "", "timed out"
    except OSError as e:  # the command can't be started (moved, not executable...)
        return "", f"could not start claude: {e}"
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
    ap.add_argument("--allow-known", action="store_true",
                    help="collect even if Claude already knows the brand before any question (label the answers)")
    ap.add_argument("--plan", action="store_true", help="print how many Claude runs this would make, and stop")
    args = ap.parse_args()

    exe = shutil.which("claude")
    if not exe and not args.plan:
        sys.exit("The `claude` command isn't available here. Give the user the questions to ask claude.ai instead "
                 "(collect.html with the claude-app engine).")
    brand = g.load_brand(os.path.join(args.run, "brand.json")) or {}
    questions = load_questions(os.path.join(args.run, "questions.md"))
    if not questions:
        sys.exit(f"{args.run}/questions.md has no question table.")

    folder = os.path.join(args.to or os.path.join(args.run, "answers"), args.engine)
    os.makedirs(folder, exist_ok=True)
    jobs = []
    for qid, q in questions.items():
        for s in range(1, (max(1, args.samples) if q["buying"] else 1) + 1):
            path = os.path.join(folder, qid + (f"-{s}" if s > 1 else "") + ".md")
            if not (os.path.exists(path) and os.path.getsize(path) > 0):
                jobs.append((qid, s, q["question"], path))
    if args.plan:
        print(f"{len(jobs)} Claude runs with web search to collect ({len(questions)} questions, "
              f"{max(1, args.samples)} answers for questions marked *), plus one short check. "
              "Each run uses the user's Claude plan, or is billed to their API key.")
        return
    if not jobs:
        print(f"Nothing to collect: every answer is already in {folder}.")
        return

    # Probe: a stranger's Claude doesn't know who is asking. If this one names the brand before any
    # question, something on this computer (memory, skills, instructions) tells it, and every answer
    # would be biased.
    probe, err = ask(PROBE, 180, suffix="", tools="", exe=exe)
    if not probe:
        if re.search(r"unknown option|unknown argument|invalid value|not recognized", err, re.I):
            sys.exit("This version of Claude Code is too old for the isolation OpenGEO needs. Update it "
                     f"(`claude update`) and run again. Claude said: {err}")
        sys.exit(f"Claude didn't answer the first check ({err or 'empty answer'}). Is `claude` logged in? "
                 "Run `claude` once in a terminal, then run this again.")
    os.makedirs(os.path.join(args.run, "notes"), exist_ok=True)
    with open(os.path.join(args.run, "notes", "claude-probe.md"), "w", encoding="utf-8") as fh:
        fh.write(f"# Before collecting: does Claude know who is asking?\n\nQuestion: {PROBE}\n\nAnswer: {probe}\n")
    names = [brand.get("brand", "")] + g.as_names(brand.get("aliases"))
    known = [n for n in names if n and g.name_regex(n).search(g.fold(probe))]
    print(f"Probe: {probe[:200] or '(no answer)'}")
    if known and not args.allow_known:
        sys.exit(f"Stopped: Claude already knows {known[0]} before any question, so its answers would not be a "
                 "stranger's. Remove what tells it (personal memory, ~/.claude/CLAUDE.md, skills or plugins that "
                 "name the brand) and run again, or use --allow-known and label the Claude answers "
                 "'knows the brand' in the report.")
    if known:
        print(f"Warning: Claude knows {known[0]}. Label the Claude answers 'knows the brand' in the report.")

    print(f"{len(jobs)} answers to collect from Claude ({len(questions)} questions), {args.parallel} at a time.")
    failed = []
    with concurrent.futures.ThreadPoolExecutor(max_workers=max(1, args.parallel)) as pool:
        futures = {pool.submit(ask, question, args.timeout, exe=exe): (qid, s, path) for qid, s, question, path in jobs}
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
