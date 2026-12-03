# Collecting answers and search trails

The answers have to be the ones a stranger would get: from the engines buyers use, without the user's history, memory or identity leaking in. The audit runs on Claude, asked automatically, because Claude is the one engine whose searches can be recorded. The other engines are optional and pasted by hand: offer them once, never wait for them.

## Claude, automatically

Check the size of the collection, and include it in the confirmation message of Part 1:

```bash
python3 -I <this skill's folder>/scripts/collect_claude.py geo --plan
```

Every answer is one Claude run with web search: about 55 runs for 35 questions with 3 samples on 10 money questions. They count against the user's Claude plan and its limits, or are billed to their API key if Claude Code runs on one. After the yes, start it in the background and do the research of Part 2 meanwhile:

```bash
python3 -I <this skill's folder>/scripts/collect_claude.py geo
```

How a run is isolated: each question goes to a separate `claude -p` started in a new, empty temporary folder. The only tools that exist in it are web search and web fetch, and any other request is refused without asking, so a page that tries to steer it can't touch the computer. It loads none of the user's skills, MCP servers, memory, settings, hooks or plugins, and nothing from this session. It uses the `claude` command already installed; no key is needed. Questions marked `*` get 3 answers. Saved answers are skipped, so running it again only retries what failed.

### The search trail

The runs stream their events, and the script keeps, for each answer, `geo/answers/claude/<id>.trail.json`:

```json
{"searches": [{"query": "abonnement café de spécialité", "results": ["https://…", "https://…"]}],
 "opened": [{"url": "https://…", "status": 200}]}
```

- `searches`: every query Claude typed into its web search, with the URLs each one returned, in order.
- `opened`: the pages it fetched to read in full.

This is link 2 of the chain made visible: what the engine looked for, what it was shown, and what it chose to read. `score_answers.py` reads it to tell whether the brand's site came up (`brand_retrieved`), and lists every query in `results.json` → `searches`. An answer saved without a trail (an older Claude Code, or pasted by hand) is scored normally, without link 2.

### Who Claude thinks is asking

**The account email.** Claude Code shows the model the email of the logged-in account in every run, and there is no option to hide it. A personal address is harmless; a company address tells Claude it is talking to the brand. The script stops when the email's domain is the brand's or contains its name. Ask the user to log `claude` into a personal account (`claude auth logout`, then `claude auth login`), or rerun with `--allow-known` and label the Claude column "knows the brand". Every run is also told to answer as it would for anyone.

**The probe.** Before collecting, the script asks Claude, with no tools, whether it knows who is asking. Memory, `~/.claude/CLAUDE.md`, skills or plugins can give away the user's name and company, and the answers would then be written for the brand's own team. If the reply names the brand, collection stops and says why: remove what gives it away, or rerun with `--allow-known` and label the column. The reply is saved in `geo/notes/claude-probe.md`. Read a few answers too: one that speaks to the user as the brand ("if you work at…") is biased whatever the probe said.

Label the column "Claude (Claude Code + web search)": close to the claude.ai app, not identical. To compare with the app, add the `claude-app` engine to the collection page for 5 questions.

Without the `claude` command, skip this part: the collection page adds a Claude (claude.ai) tab by itself. Never answer the questions yourself.

## The other engines, pasted

ChatGPT, Gemini, Perplexity, Copilot, Google AI Mode and AI Overviews can only be collected by hand. Offer it with the questions, and once more at the end if they weren't added. When the user wants them:

```bash
python3 -I <this skill's folder>/scripts/make_collector.py geo
python3 -I <this skill's folder>/scripts/collect_server.py geo --open
```

Leave the second running in the background. It opens the collection page in the user's browser, served by this computer only (`127.0.0.1`, with a random key in the link), and writes each pasted answer straight to `geo/answers/<engine>/<id>.md`. Each save is printed in its output, so you see answers arrive without asking. It stops after 3 hours without a paste. If the browser didn't open, give the user the printed link.

The default engines are ChatGPT, Gemini, Perplexity, Copilot, Google AI Mode and AI Overviews; change them with `--engines` (also `claude-app`, and `mistral` for Le Chat). Suggest the engine buyers use most in the market first, usually ChatGPT, then AI Overviews. One engine is already worth adding.

For each question and engine, the user:

1. **Clicks once:** the question is copied and the engine opens in a new tab. ChatGPT (temporary chat, web search on), Perplexity, Google AI Mode, AI Overviews and the Claude app open with the question already typed; Gemini, Copilot and Le Chat need a paste.
2. **Waits for the whole answer** and copies it, with the engine's copy button if it has one. A selection works too: the page keeps the source links when it is pasted.
3. **Pastes it in the box.** It is saved immediately, in the audit and in the browser.
4. For **AI Overviews**, copies only the AI Overview at the top of Google's results, or ticks "No answer shown". How often Google shows none is a finding.

These answers carry their cited links but no trail: for them, links 2 and 3 can't be told apart. Score again (Part 3) whenever answers arrive.

**Without the server.** If the page was opened as a file (`geo/collect.html`), answers stay in the browser until the user clicks **Download answers.json** and gives you the file:

```bash
python3 -I <this skill's folder>/scripts/import_answers.py geo ~/Downloads/answers.json
```

It refuses to overwrite an answer that differs, unless `--force` is given.

## Fair collection

- **No personal history.** Temporary or private chats for every engine; the page says how for each. A logged-in answer with memory is the user's answer, not a buyer's.
- **The market's country.** Collect from the country the brand sells in. For a second country, 5 questions into `geo/answers-<country>/`, reported apart.
- **Several samples on money questions.** 3 answers each, in new chats, reported as "2 of 3", with the disagreements pointed out.
- **The time it takes.** About 15 minutes per engine for 35 questions with the page, more with samples. If the user only does some engines, carry on and say which engines each number covers.

## Reruns

Collect into a dated folder so the first run stays as it was:

```bash
python3 -I <this skill's folder>/scripts/collect_claude.py geo --to geo/answers-2027-01-15
python3 -I <this skill's folder>/scripts/make_collector.py geo --round answers-2027-01-15
python3 -I <this skill's folder>/scripts/collect_server.py geo --round answers-2027-01-15 --open
```
