# Pages that answer one buyer question

Most pages AI assistants quote answer one question well. Most brand sites have homepages and feature pages that answer none.

## When to write one

For each discovery question in the audit that is `open_ground` (nobody recommended) or `absent` (you weren't named), close to buying, and where you are genuinely a good answer.

## The shape

1. **Title:** the question, in the buyer's words. "How to choose coffee beans for a moka pot", not "Our premium bean selection".
2. **First two sentences:** the answer. Direct, specific, without introduction. Name your brand here only if it is part of the answer.
3. **Who it's for, and who it isn't for.** Engines and buyers trust pages that say both.
4. **The detail:** criteria, steps, options, limits, prices, as text. A list for steps and options, a table for comparisons.
5. **Proof:** your own data, tests, examples, customer cases (true and agreed), sources for every claim.
6. **The next step:** what to do now, with your product where it fits.
7. **Date and author:** a visible "updated" date and a named author or team.

## Example (invented brand)

> **How to choose coffee beans for a moka pot**
>
> For a moka pot, choose a medium to dark roast, ground a little coarser than espresso, from beans roasted 1 to 4 weeks ago: they give a sweet, full cup without the bitterness of very dark roasts.
>
> *Which roast works best? How fine should the grind be? Can I use espresso beans?* — each a short section, then a table of three tested picks with roast and price.
>
> By Camille Durand, head roaster at Nordlys · Updated 15 October 2026

Score the draft before publishing: `page_score.py draft.html --question "how to choose coffee beans for a moka pot" --brand "Nordlys"`.

## Mistakes

- Answering after 300 words of introduction.
- One page trying to answer ten questions.
- Generic claims ("the best quality") with no fact behind them.
- The same page duplicated for 50 cities with only the name changed.
- FAQ blocks of questions nobody asks, written for schema.
