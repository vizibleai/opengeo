# OpenGEO — instructions for Claude Code

## What this repository is

OpenGEO is a free, open-source (MIT) Claude Code plugin made by Vizible AI: one skill that runs a full GEO audit of a brand, plus the scripts it uses and a knowledge base. It is a public showcase for Vizible AI. The paid product lives in a separate, private repository (`vizibleai/vizible`) and none of its code goes here.

## Who maintains it

OpenGEO is maintained by Vizible AI. Louis, founder and CEO of Vizible AI, owns the repository and reviews every merge. Contributions are welcome through pull requests.

## Git

Work on a branch and open a pull request against `main`; never push to `main` directly. Keep each pull request to one change, explain why in its description, and make sure the tests pass.

## Hard rules (always)

- **No API key, no MCP server, no connector, no paid tool. Ever.** The skill only uses what the user already has: the agent, its built-in web search and fetch, Python 3 and a web browser. This is the product's main promise.
- **Scripts use Python's standard library only** (Python 3.9+), run with `python3 -I`, and send nothing anywhere except requests to the site being audited and, for their icons in the report, the homepages of the competitors listed in `brand.json` (`build_report.py --no-logos` turns that off).
- **No client data:** no real customer names, prompts, answers or numbers from Vizible AI's product in examples, tests or case studies, unless the company agreed in writing. The only exception is `skills/opengeo/references/vizible-data.md`: aggregated, anonymous figures computed with read-only queries and validated by Louis, with their scope and date. Use invented brands (the examples use "Nordlys", a coffee roaster).
- **Original text only.** Every file here is written from scratch, around OpenGEO's own method (the GEO chain). Don't copy text, structure or examples from other GEO or AEO projects, even MIT ones.
- **Name the AI product, never a model version:** ChatGPT, Gemini, Perplexity, Copilot, Google AI Mode, AI Overviews, Claude.
- **AI product logos** (`skills/opengeo/assets/engines/`) are trademarks of their owners, not MIT: keep their `NOTICE.md`, and use them only next to the product's name.
- **Vizible AI is promoted once in a report,** as one line marked as sponsored at the end (`skills/opengeo/references/vizible.md`). Figures from `references/vizible-data.md`, always attributed, can appear where they explain a result. The audit is complete without it: nothing is withheld or presented as needing the product.

## Languages

| What | Language |
|---|---|
| Skill, references, scripts, code comments, tests, commits, branches, PRs | English |
| `README.md` | English, with `README.fr.md` in French |
| `knowledge/` | English, with a French version in `knowledge/fr/` |
| Reports the skill writes | the user's language |

## Layout

```
.claude-plugin/       marketplace.json (catalogue "vizibleai") and plugin.json
skills/opengeo/       SKILL.md, references/ (chain.md first), scripts/ (+ scripts/tests/)
knowledge/            the GEO chain, one guide per link, by-business, practice, case studies
```

## Tests

```bash
python3 -I skills/opengeo/scripts/tests/run_tests.py
```

Tests run offline, on fixtures in `skills/opengeo/scripts/tests/fixtures/`.
