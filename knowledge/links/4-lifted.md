# Link 4: Lifted

The engine cited the brand's page. What did it take from it? Engines build answers from short passages, not whole pages. A citation that lifts a definition, a statistic or a detail while the answer recommends a competitor means the page was useful, and the reason to choose the brand wasn't in a passage the engine could take. Sometimes the passage doesn't even contain the brand's name: the page is cited and the brand is never mentioned.

## What makes a passage worth lifting

- **It answers on its own.** One or two sentences that make sense out of context: who it's for, what it does, what it costs, why it fits.
- **It comes first.** The answer in the first sentences of the page or of the section, not after three paragraphs of introduction.
- **It carries the name.** "Nordlys ships beans roasted the same week to any address in France" survives being lifted; "We ship beans roasted the same week" carries nobody.
- **It holds facts.** Numbers, prices, limits, places, dates, as text. Claims with no fact ("the best quality") are skipped.
- **It sits in a structure.** A section per question, headed by the question; lists for steps and options; tables for comparisons. Engines can take one part without the rest.

## A page built to be lifted

The shape that works for one buyer question:

1. **Title:** the question, in the buyer's words. "How to choose coffee beans for a moka pot", not "Our premium selection".
2. **First two sentences:** the answer, specific and direct, with the brand named only where it really is part of the answer.
3. **Who it's for, and who it isn't for.** Buyers and engines trust pages that say both.
4. **The detail:** criteria, steps, options, limits, prices, as text, with a table for comparisons.
5. **Proof:** your own data, tests, examples, customer cases (true and agreed), a source for every claim.
6. **What to do next,** with the product where it fits.
7. **A date and an author:** a visible "updated" date and a named person or team.

Example (invented brand):

> **How to choose coffee beans for a moka pot**
>
> For a moka pot, choose a medium to dark roast, ground slightly coarser than for espresso, from beans roasted 1 to 4 weeks ago: they give a sweet, full cup without the bitterness of very dark roasts. Nordlys roasts its moka blend every Tuesday in Lyon and ships it within 48 hours.
>
> *Which roast? How fine a grind? Can espresso beans work?* — one short section each, then a table of three tested picks with roast and price per kilo.
>
> By the head roaster at Nordlys · Updated 15 October 2026

Score a draft before it goes live: `page_score.py draft.html --question "how to choose coffee beans for a moka pot" --brand "Nordlys"`.

## Mistakes

- The answer after 300 words of introduction.
- One page trying to answer ten questions.
- Claims without a fact behind them.
- The same page duplicated for fifty cities with only the name changed.
- FAQ blocks of questions nobody asks, written for schema.
- Schema that says something the page doesn't.

## How you know it worked

In the next audit, answers that cite the page name the brand, and some recommend it. Answers that broke at `lifted` move to `recommended` or are won.
