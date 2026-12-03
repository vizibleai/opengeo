# Fix order

An audit finds more possible fixes than anyone can ship. The chain gives the order: **fix the first link that breaks, for the most answers, closest to buying.** A fix on a later link does nothing for an answer that breaks earlier.

## Start from the breaks

Every lost discovery answer has one `breaks_at` in `results.json`. Count them per link, and per link per engine.

| Most answers break at | Fix first | How fast answers can move |
|---|---|---|
| `read` | the crawler, CDN, rendering or noindex problem, for the engines affected | days, once recrawled |
| `found` | get the brand onto the pages the engines search (lists, threads, videos, directories), and pages of your own in the engines' words | weeks to months |
| `cited` | make the brand's page the most specific answer to the question; improve third-party pages that name the brand | weeks |
| `lifted` | rewrite the cited passages: the answer first, the brand's name in it, who it's for, facts as text | fast |
| `recommended` | answer the reason given: wrong facts at their source, comparison and alternatives pages, honest reviews | fast for wrong facts, weeks for the rest |
| `unclaimed` | publish the clearest answer to the question before anyone else | weeks |

Answers from memory, with no search, are outside the chain: they move with a consistent description of the brand across the web, over months.

## Weigh each fix

For each candidate fix, three numbers:

- **Answers it can move:** count them in `results.json`, counting double the questions closest to buying (alternatives, versus, price).
- **Effort:** hours or days, honestly.
- **Confidence:** is there evidence it works (the competitor that wins has exactly this page, the list that wins is cited in 20 answers) or is it a bet?

Ship the fixes that move the most answers per day of effort first. In categories where lists and forums hold the citations, keep at least one fix outside your own site in every batch: own pages alone rarely move them.

## What not to do

- Polish pages (link 4) when the answers break at link 2.
- Mass-produce near-identical pages for every city or keyword.
- Publish praise-only comparisons, or comparisons with wrong facts about competitors.
- Buy reviews, fake forum posts, post from undisclosed accounts.
- Chase every engine at once: fix what moves the most answers on the engines your buyers use.
