# Deciding what to fix

An audit produces more possible fixes than anyone can ship. Order them by how many buyer questions each can move, how close those questions are to buying, and how long the fix takes.

## Start from why each question was lost

Every discovery question the brand didn't win has one reason (`lost_because` in `results.json`). The biggest group is usually the first thing to fix.

| Reason | First fix | How fast it can move answers |
|---|---|---|
| `wrong_facts` | correct the source page (often your own, sometimes a competitor's comparison) | fast for searched answers |
| crawl problems (from the site check) | unblock crawlers, render pages on the server, fix noindex and broken pages | fast once recrawled |
| `cited_not_picked` | rewrite the cited page: who it's for, the answer first, prices, comparison | fast |
| `open_ground` | publish the clearest page for that exact question | weeks |
| `absent` | get onto the third-party pages cited, or build the page type cited | weeks to months |
| `named_not_picked` | answer the stated reason (price, missing feature, "for big companies") on the site and on third-party pages | weeks to months |
| `bad_tone` | find the source of the criticism; fix the cause or answer it in public | slow |
| answers from memory only | consistent description across the web over time | months |

## Score each fix

For each candidate fix, write three numbers:

- **Questions it can move:** count them in `results.json`, weighting questions close to buying (alternatives, vs, price) double.
- **Effort:** hours or days, honestly.
- **Confidence:** is there evidence it will work (the competitor that wins has exactly this page) or is it a bet?

Ship the fixes with the most questions per day of effort first, and keep at least one fix that works on third-party sources: own pages alone rarely move a category where lists and forums dominate the citations.

## A sensible default order

1. Wrong facts, on your pages and on the pages that cite you.
2. Crawl and indexing problems.
3. One sentence describing the brand, used everywhere (site, schema, llms.txt, profiles).
4. Pages for the open-ground questions closest to buying.
5. Comparison and alternatives pages for the competitors that win.
6. Third-party lists, threads and videos: corrections, inclusion requests, genuine contributions.
7. Original data people will cite.

## What not to do

- Mass-produce near-identical pages for every city or keyword.
- Publish praise-only comparisons, or comparisons with wrong facts about competitors.
- Buy reviews, fake forum posts or post from undisclosed accounts.
- Chase every engine at once: fix what moves the most questions on the engines your buyers use.
