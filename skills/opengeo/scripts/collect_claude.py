#!/usr/bin/env python3
"""Ask Claude every question, each in a fresh Claude Code run from an empty folder, and keep its
search trail: the web searches it ran, the results each one returned and the pages it opened.

Usage:
  python3 -I collect_claude.py geo [--samples 3] [--parallel 4] [--to geo/answers] [--engine claude]

Each answer is saved as <answers>/claude/<id>.md, and its trail next to it as <id>.trail.json.
The trail is what makes the "found" link of the GEO chain measurable: whether the brand's pages
came up in the searches Claude ran before it wrote the answer.

Uses the `claude` command the user already has: no API key. Each run starts in a new
empty temporary folder, without skills, MCP servers, auto-memory, the user's settings,
hooks or plugins, or the parent session's context, so it answers like Claude would for a
stranger. It can only search the web and read pages: no other tool exists in the run, and
anything else is refused without asking. Claude Code always shows the model the email of the
account it's logged in with: collection stops if that email gives the brand away (a company
address), and each run is told to answer as it would for anyone. Before collecting, a probe
question checks that Claude doesn't already know who is asking; if it names the brand,
collection stops.
Questions marked * get --samples answers. Answers already saved are skipped, so the command
can be run again to finish a batch.

Each answer is one Claude run with web search: it uses the user's Claude plan, or is billed
to their API key. Run with --plan first to print how many runs it will make, and ask the
user before collecting.
"""
import argparse
import concurrent.futures
import json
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

# Claude Code shows the model the account's email in every run, and no option removes it. A buyer
# asking this isn't the brand's team: tell the run not to answer for this account in particular.
ANSWER_AS_ANYONE = ("Answer as you would for any member of the public who asks this. Don't use or mention anything "
                    "you may know about this user from their account, such as their name or email.")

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


def account_email(exe):
    """The email of the account `claude` is logged in with, or "" when it can't tell."""
    try:
        proc = subprocess.run([exe, "auth", "status"], capture_output=True, text=True, encoding="utf-8",
                              errors="replace", timeout=30, env=clean_env())
        return str(json.loads(proc.stdout).get("email") or "")
    except (OSError, subprocess.TimeoutExpired, ValueError, AttributeError):
        return ""


def email_gives_away(email, brand):
    """What in the account email names the brand (its domain or its name), or "" if nothing does."""
    if "@" not in email:
        return ""
    domain = email.rsplit("@", 1)[1]
    if brand.get("domain") and g.owned_by(domain, brand["domain"]):
        return domain
    compact = re.sub(r"[^a-z0-9]", "", g.fold(email))
    for name in [brand.get("brand", "")] + g.as_names(brand.get("aliases")):
        key = re.sub(r"[^a-z0-9]", "", g.fold(name))
        if len(key) >= 4 and key in compact:
            return name
    return ""


def _result_urls(results):
    """URLs in a WebSearch result: a list of {"content": [{"title", "url"}]} blocks and text."""
    urls = []
    for block in results or []:
        items = block.get("content") if isinstance(block, dict) else None
        for item in items if isinstance(items, list) else []:
            if isinstance(item, dict) and isinstance(item.get("url"), str):
                urls.append(item["url"])
    return urls


def read_stream(stdout):
    """(answer text, trail) from `claude -p --output-format stream-json` output.

    trail = {"searches": [{"query", "results": [url, ...]}], "opened": [{"url", "status"}]}.
    Output that isn't a JSON stream (an older Claude Code) is the answer itself, with no trail.
    """
    events = []
    for line in stdout.splitlines():
        line = line.strip()
        if not line.startswith("{"):
            continue
        try:
            events.append(json.loads(line))
        except ValueError:
            continue
    if not any(e.get("type") == "result" for e in events if isinstance(e, dict)):
        return stdout.strip(), None
    answer, error = "", ""
    trail = {"searches": [], "opened": []}
    for e in events:
        if not isinstance(e, dict):
            continue
        if e.get("type") == "result":
            if e.get("is_error"):
                error = str(e.get("result") or e.get("subtype") or "error")
            else:
                answer = str(e.get("result") or "").strip()
        tool = e.get("tool_use_result") if e.get("type") == "user" else None
        if isinstance(tool, dict):
            if "query" in tool and "results" in tool:
                trail["searches"].append({"query": str(tool["query"]), "results": _result_urls(tool["results"])})
            elif isinstance(tool.get("url"), str):
                trail["opened"].append({"url": tool["url"], "status": tool.get("code")})
    if error and not answer:
        return "", {"error": error}
    return answer, trail


def ask(question, timeout, suffix=SUFFIX, tools=WEB_TOOLS, exe="claude", system=ANSWER_AS_ANYONE, trail=False):
    """(answer, error or stderr, trail or None). With trail=True the run streams its events, so the
    searches and opened pages can be kept."""
    # The folder's name is visible to the model: a neutral temporary name, nothing about the audit.
    work = tempfile.mkdtemp()
    try:
        cmd = [exe, "-p", question + suffix] + tool_flags(tools) + ISOLATION_FLAGS
        if system:
            cmd += ["--append-system-prompt", system]
        if trail:
            cmd += ["--output-format", "stream-json", "--verbose"]
        proc = subprocess.run(cmd, cwd=work, capture_output=True, text=True, encoding="utf-8",
                              errors="replace", timeout=timeout, env=clean_env())
        if proc.returncode != 0:  # "Not logged in", a refused option...: an error, never an answer
            return "", (proc.stderr.strip() or proc.stdout.strip() or f"exit code {proc.returncode}")[-300:], None
        if not trail:
            return proc.stdout.strip(), proc.stderr.strip()[-300:], None
        answer, found = read_stream(proc.stdout)
        if found and "error" in found:
            return "", found["error"][-300:], None
        return answer, proc.stderr.strip()[-300:], found
    except subprocess.TimeoutExpired:
        return "", "timed out", None
    except OSError as e:  # the command can't be started (moved, not executable...)
        return "", f"could not start claude: {e}", None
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
    email = account_email(exe)
    leak = email_gives_away(email, brand)
    if leak and not args.allow_known:
        sys.exit(f"Stopped: Claude is logged in as {email}, and Claude Code shows that email to the model in every "
                 f"run, so it would know it is talking to {leak}'s team. Log `claude` into a personal account "
                 "(`claude auth logout`, then `claude auth login`) and run again, or use --allow-known and label "
                 "the Claude answers 'knows the brand' in the report.")
    if leak:
        print(f"Warning: the account email {email} names {leak}. Label the Claude answers 'knows the brand'.")
    # The probe gets no instruction to ignore the account: it checks what Claude knows on its own.
    probe, err, _ = ask(PROBE, 180, suffix="", tools="", exe=exe, system="")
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
        futures = {pool.submit(ask, question, args.timeout, exe=exe, trail=True): (qid, s, path)
                   for qid, s, question, path in jobs}
        for future in concurrent.futures.as_completed(futures):
            qid, s, path = futures[future]
            text, err, trail = future.result()
            label = qid + (f"-{s}" if s > 1 else "")
            if text:
                with open(path, "w", encoding="utf-8") as fh:
                    fh.write(text + "\n")
                if trail:
                    g.save_json(path[:-3] + ".trail.json", trail)
                searched = f", {len(trail['searches'])} searches" if trail else ""
                print(f"  {label}: {len(text)} characters{searched}")
            else:
                failed.append(label)
                print(f"  {label}: no answer ({err or 'empty'})")
    print(f"Done. Answers in {folder}." + (f" Failed: {', '.join(failed)}; run again to retry." if failed else ""))


if __name__ == "__main__":
    main()
