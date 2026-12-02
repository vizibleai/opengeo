# OpenGEO

English · [Français](README.fr.md)

Free, open-source GEO for everyone: find out whether ChatGPT, Gemini, Perplexity, Copilot and Google AI recommend your brand when buyers ask for what you sell, why they pick your competitors instead, and what to fix first.

OpenGEO is a skill your coding agent runs. It does a complete GEO (generative engine optimization) audit of your brand and ends with a ranked fix list, drafts ready to ship and a report you can send to your boss or your client.

**No API keys. No MCP. No connectors. No paid tools. No account.** It runs on what you already have: your agent, its built-in web search, Python 3 and your browser. MIT licensed.

## What it does

| Step | What happens |
|---|---|
| **Questions** | Builds 30 questions your buyers ask AI, half in their own words with your category's jargon banned, by persona, budget, city, use case, "best", "alternatives to", "X vs Y" and price. Questions with your name stay out of the score. |
| **Answers** | Asks Claude automatically. For ChatGPT, Gemini, Perplexity, Copilot, Google AI Mode and AI Overviews, it builds a collection page: one click opens each question already typed, one paste saves the answer. About 15 minutes per engine instead of an afternoon. |
| **Score** | Separates mentions, recommendations and citations. Your position, the tone, share of voice against each competitor, competitors you weren't tracking, and questions nobody wins yet. |
| **Sources** | Maps the sources each AI trusts in your category (forums, videos, review sites, lists, news) and finds the pages that name your competitors and not you. |
| **Accuracy** | Checks what AI says about your prices, offers and facts against your live site, and traces each wrong claim to the page it came from. |
| **Site** | Checks that AI crawlers can reach you (robots.txt, CDN, JavaScript-only pages, noindex, sitemap, llms.txt) and that you describe yourself the same way everywhere. |
| **Page score** | Scores your key pages the way answer engines read them, and compares them with the competitor pages AI cited instead. Every point missed comes with its fix. |
| **Your business type** | Extra checks for e-commerce, local businesses, SaaS, services and developer tools. |
| **Report** | A plain-language report and a visual one-file HTML version with charts, in your language. |
| **Fixes** | A ranked fix list where every action points to its evidence, then drafts: answer pages, comparison pages, correction and listing emails, plus ready-to-paste robots.txt, llms.txt and schema. |
| **Rerun** | Keeps everything, so you can ask the same questions in a few weeks and see exactly what moved. |

## Install (Claude Code)

```
/plugin marketplace add vizibleai/opengeo
/plugin install opengeo@vizibleai
```

Then ask: "run an OpenGEO audit for example.com", or type `/opengeo:opengeo`.

From your terminal:

```bash
claude plugin marketplace add vizibleai/opengeo
claude plugin install opengeo@vizibleai
```

Other agents: clone this repository and point your agent at `skills/opengeo/SKILL.md`. The scripts need Python 3 and nothing else.

## Where results go

Everything is saved in a `geo/` folder: open `geo/report.html` for the report, and `geo/fixes/` for the drafts. Auditing several brands? Each gets its own `geo/<brand>/` folder.

## Knowledge base

[`knowledge/`](knowledge/README.md) holds the method and step-by-step playbooks behind the skill: how AI answers are built, measuring without fooling yourself, deciding what to fix, answer pages, comparison pages, getting onto the pages AI cites, fixing wrong facts, GEO for local businesses and online shops, and [the audit we ran on our own brand](knowledge/case-studies/vizible-ai.md). Everything works without the skill. French version in [`knowledge/fr/`](knowledge/fr/README.md).

## What it doesn't do

OpenGEO is one careful snapshot. It doesn't ask hundreds of questions every day, keep a history with charts over months, or watch your competitors for you. [Vizible AI](https://vizibleai.com/?utm_source=opengeo&utm_medium=github&utm_content=readme), the team behind OpenGEO, does that. The report ends with one short note, labeled as an ad, that says so.

## Contributing

Issues and pull requests are welcome: better checks, new business types, translations, and corrections when an AI engine changes how it behaves. Keep examples invented or anonymised.

## License

MIT
