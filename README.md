<p align="center">
  <img src="assets/banner.jpg" alt="OpenGEO by Vizible AI: find out if AI recommends your brand, and what to fix first. A free, open-source GEO audit your coding agent runs. No API keys, no MCP, no connectors, MIT licensed." width="100%">
</p>

<p align="center">
  <b>English</b> · <a href="README.fr.md">Français</a> · <a href="knowledge/README.md">Knowledge base</a> · <a href="knowledge/case-studies/vizible-ai.md">Case study</a>
</p>

# OpenGEO

Free, open-source GEO for everyone. When a buyer asks ChatGPT, Gemini, Perplexity, Copilot or Google AI for what you sell, the engine searches the web, keeps a few sources, lifts passages from them and writes its recommendation. OpenGEO follows that chain for your brand, question by question, and shows the link where you drop out. Then it fixes that link first.

OpenGEO is a skill your coding agent runs. It ends with a diagnosis per question, a fix plan ordered along the chain, drafts ready to ship, and a report you can send to your boss or your client.

**No API keys. No MCP. No connectors. No paid tools. No account.** It runs on what you already have: your agent, its built-in web search, Python 3 and your browser. MIT licensed.

## Quick start

In Claude Code:

```
/plugin marketplace add vizibleai/opengeo
/plugin install opengeo@vizibleai
```

Then ask: **"run an OpenGEO audit for example.com"**. The agent shows you the questions and asks for one yes. Then it works on its own: it asks Claude, tests each link while the answers come in, and explains the result in the chat.

You need Claude Code, Python 3.9 or later and a web browser. Nothing else.

## The GEO chain

| | Link | What OpenGEO checks |
|---|---|---|
| 1 | **Read** | Can each engine's crawlers fetch your site and see its text? robots.txt per crawler, CDN challenges, pages empty without JavaScript, noindex. A break here takes you out of every answer that engine builds. |
| 2 | **Found** | Do the engine's own web searches bring up pages that carry you? OpenGEO records the searches Claude runs behind every answer, the results they return and the pages it opens: you see the engine's queries, not just its answer. |
| 3 | **Cited** | Does the engine keep those pages as sources? Citation share per domain and per engine, pages returned but set aside, and the lists, forums, videos and review sites that hold the citations in your category. |
| 4 | **Lifted** | Does the passage it takes say why you fit? Your key pages are scored the way answer engines quote them, next to the competitor pages cited instead. |
| 5 | **Recommended** | Does the answer put you forward, with the right facts? Recommended vs merely named, position, tone, the reasons given for picking someone else, and wrong facts traced to the page they came from. |

Every lost question gets one diagnosis: the first link that broke. A fix for one link does nothing for an answer that breaks earlier, so the fix plan starts there.

## What you get

**A full audit with nothing to do by hand.** Claude is asked automatically, several times on the questions closest to buying, from a clean session that doesn't know who you are. The agent explains the result in the chat, and the report opens beside the conversation.

**The other AI engines, if you want them.** A collection page opens each question in ChatGPT, Perplexity, Google AI Mode or AI Overviews, already typed (ChatGPT in a temporary chat). One paste saves the answer straight into the audit, links to sources included. Gemini and Copilot take a paste of the question. The page is served by your own computer, and nothing goes anywhere else.

<p align="center"><img src="assets/collect.png" alt="The OpenGEO collection page: one button per question and engine, a box to paste each answer, progress per engine." width="85%"></p>

**A report you can send.** One HTML file, offline, in your language: where the chain breaks and for how many answers, recommended vs named, share of voice against each competitor, results by engine, who owns the citations, the GEO score of your pages, then the fix plan, each fix tied to its evidence.

<p align="center"><img src="assets/report.png" alt="An example OpenGEO report for an invented brand: key numbers, where the GEO chain breaks, share of voice, results by AI engine, who owns the citations." width="85%"></p>

<p align="center"><sub>Example for an invented brand. Numbers are illustrative.</sub></p>

**Drafts, link by link.** robots.txt and llms.txt ready to paste, pages written to be lifted, comparison and alternatives pages, emails to the lists and directories the engines read, corrections for wrong facts.

**A rerun.** Everything is kept, so you can ask the same questions in a few weeks and see which answers moved, and how far along the chain.

Business types get their own checks: e-commerce, local businesses, SaaS, services and developer tools.

## Install

In Claude Code, `/plugin marketplace add vizibleai/opengeo` then `/plugin install opengeo@vizibleai`, and ask for an audit or type `/opengeo:opengeo`.

From your terminal:

```bash
claude plugin marketplace add vizibleai/opengeo
claude plugin install opengeo@vizibleai
```

Other agents: clone this repository and point your agent at `skills/opengeo/SKILL.md`. The scripts need Python 3.9 or later and nothing else. The search trail is recorded only when Claude Code answers; with other engines, links 3 to 5 come from their citations.

## Where results go

Everything is saved in a `geo/` folder: open `geo/report.html` for the report, and `geo/fixes/` for the drafts, one folder per link. Auditing several brands? Each gets its own `geo/<brand>/` folder.

## Knowledge base

[`knowledge/`](knowledge/README.md) explains the method without the skill: [the GEO chain](knowledge/the-geo-chain.md), one guide per link (how to test it by hand, what breaks it, how to fix it), local businesses and online shops, a one-hour check with nothing but a browser, honest numbers, fix order, rerunning, and [the audit we ran on our own brand](knowledge/case-studies/vizible-ai.md). French version in [`knowledge/fr/`](knowledge/fr/README.md).

## What it doesn't do

OpenGEO is one careful reading. It doesn't ask hundreds of questions every day, keep months of history, or watch your competitors for you. [Vizible AI](https://vizibleai.com/?utm_source=opengeo&utm_medium=github&utm_content=readme), the team behind OpenGEO, does that. The report ends with one short line, marked as sponsored, that says so.

## Contributing

Issues and pull requests are welcome: better checks, new business types, translations, and corrections when an AI engine changes how it works. Keep examples invented or anonymised.

## License

MIT, except the AI product logos in `skills/opengeo/assets/engines/`: they are trademarks of their owners, used only to identify each product (see the `NOTICE.md` there).
