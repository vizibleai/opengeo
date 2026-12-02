# Collecting the answers

Answers are the raw material. Collect them so they look like what a buyer sees: in the consumer apps, not through an API, without the user's own history or memory leaking in.

The audit runs on Claude's answers, collected automatically. The other engines are optional: offer them once, and never make the audit wait for them.

## Claude, automatically

First see how many runs it will make, and ask the user before collecting:

```bash
python3 -I <this skill's folder>/scripts/collect_claude.py geo --plan
```

Each answer is one Claude run with web search: about 55 runs for 35 questions with 3 samples on the 10 closest to buying. They use the user's Claude plan (and its usage limits), or are billed to their API key if Claude Code runs on one. Say the number and this in the same message as the questions (SKILL.md, Step 1), and wait for a yes. Then start it in the background and do the research of Step 2 while it runs:

```bash
python3 -I <this skill's folder>/scripts/collect_claude.py geo
```

Each question goes to a fresh `claude -p` run started in a new empty temporary folder. Web search and web fetch are the only tools that exist in the run, and anything else is refused without asking, so a page that tries to give it instructions can't make it touch the user's computer. It loads no skills, MCP servers, auto-memory, user settings, hooks or plugins, and none of the parent session's context. It uses the `claude` command the user already has; no key is needed. Questions marked `*` get 3 answers. Answers already saved are skipped: run it again to retry the ones that failed.

**The account email.** Claude Code shows the model the email of the account `claude` is logged in with, in every run, and no option removes it. A personal address doesn't matter; a company address tells Claude who is asking. The script stops if the email's domain is the brand's or contains its name: ask the user to log `claude` into a personal account (`claude auth logout`, then `claude auth login`), or rerun with `--allow-known` and label the Claude column "knows the brand". Each run is also told to answer as it would for anyone, without using what it knows about the account.

**The probe.** Before collecting, the script asks Claude whether it knows who is asking. A user's personal memory, `~/.claude/CLAUDE.md`, skills or plugins can tell it the user's name and company; its answers would then be written for the brand's own team, not for a buyer. If the probe answer names the brand, collection stops and says why. Ask the user to remove what gives it away, or rerun with `--allow-known` and label the Claude column "knows the brand". The probe's answer is saved in `geo/notes/claude-probe.md`. Also read a few answers: one that talks to the user as the brand's team ("if you work at…") is biased, whatever the probe said.

One limit to state in the report: this is Claude Code with web search, close to but not the same as the claude.ai app. Label the column "Claude (Claude Code + web search)". To compare with the app, add the `claude-app` engine to the collection page for 5 questions.

If the `claude` command isn't available, skip this: the collection page then includes a Claude (claude.ai) tab by itself. Never answer the questions yourself: you already know the brand, so your answers measure nothing.

## The other engines, if the user wants them

ChatGPT, Gemini, Perplexity, Copilot, Google AI Mode and AI Overviews can only be collected by hand. Offer it once, when you show the questions, and again in the wrap-up if they weren't added. When the user asks:

```bash
python3 -I <this skill's folder>/scripts/make_collector.py geo
python3 -I <this skill's folder>/scripts/collect_server.py geo --open
```

Run the second command in the background and leave it running. It opens the collection page in the user's browser, served from this computer only (`127.0.0.1`, with a random key in the link), and saves each pasted answer straight into `geo/answers/<engine>/<id>.md`. It prints a line for each saved answer, so you see them arrive; there is nothing to download, send back or import. It stops by itself after 3 hours without a paste. If the browser didn't open, give the user the link it printed.

Default engines: ChatGPT, Gemini, Perplexity, Copilot, Google AI Mode, AI Overviews. Claude isn't one of them, because `collect_claude.py` asks it automatically; when the `claude` command isn't installed, the page adds a Claude (claude.ai) tab instead. Change the engines with `--engines` (also available: `claude-app`, `mistral` for Le Chat). Suggest the user start with the engine buyers use most in the market, usually ChatGPT then AI Overviews; one engine is already worth it.

How it works, for each question and engine:

1. **One click** copies the question and opens the engine in a new tab. ChatGPT, Perplexity, Google AI Mode, AI Overviews and the Claude app open with the question already typed (ChatGPT in a temporary chat with web search). Gemini, Copilot and Le Chat open empty: paste the question with Ctrl+V / Cmd+V.
2. **Wait for the full answer**, then copy it: the engine's own copy button is best. Selecting the answer and copying it works too: the page keeps the links of the sources when it is pasted.
3. **Paste it in the box.** It's saved at once, into the audit and in the browser; closing the tab loses nothing.
4. For **AI Overviews**, copy only the AI Overview at the top of Google's results. If Google shows none, tick "No answer shown": how often Google shows one is a finding too.

When new answers arrive, score again (Step 3) and update the report: every number says which engines it rests on.

**Without the server.** If the page was opened as a file (double-click on `geo/collect.html`), answers stay in the browser until the user clicks **Download answers.json** at the top of the page and gives you the file:

```bash
python3 -I <this skill's folder>/scripts/import_answers.py geo ~/Downloads/answers.json
```

It never overwrites an existing answer that differs, unless `--force` is given.

## Keeping answers honest

- **Private or temporary chats.** The page tells the user how for each engine. Logged-in answers with memory on are the user's answers, not a buyer's.
- **One country.** Collect from the market's country. If the brand sells in several, collect 5 questions from a second country (a colleague there, or a VPN) into `geo/answers-<country>/`, and report them apart.
- **Samples.** Questions marked `*` (the 10 closest to buying) get 3 answers per engine, each in a new chat. Report them as "2 of 3", and call out questions where samples disagree.
- **Time.** About 15 minutes per engine for 35 questions with the page, more with samples. Say it plainly when the user asks for it. If they only do some engines, carry on: every number then says which engines it covers.

## Reruns

For a rerun, collect into a dated folder so the first run stays untouched:

```bash
python3 -I <this skill's folder>/scripts/collect_claude.py geo --to geo/answers-2027-01-15
python3 -I <this skill's folder>/scripts/make_collector.py geo --round answers-2027-01-15
python3 -I <this skill's folder>/scripts/collect_server.py geo --round answers-2027-01-15 --open
```
