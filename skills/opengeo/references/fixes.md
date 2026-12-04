# The fix plan and the drafts

## Ranking the fixes

Work along the chain. An answer that breaks at `read` will never reach `lifted`, so a better page does nothing for it; an answer that breaks at `found` won't move with a rewrite of a page the engine never sees. The ranking follows from that:

1. **Count the breaks.** `results.json` → `summary.all.breaks_at` gives the number of lost answers at each link. Money questions (`*`) count double.
2. **Start at the earliest link with a real count.** A link 1 problem that affects one engine your buyers use comes first even with a small count: it is cheap and it gates everything after it.
3. **Then the biggest group,** with the fix for that link from the table below.
4. **Unclaimed questions** close to buying come next: nobody holds them yet.
5. **Keep one fix outside the brand's own site** in the top five. In categories where lists and forums hold most of the citations, the brand's pages alone rarely move links 2 and 3.

**Say which engines a fix can move.** Google Search Console helps AI Overviews, AI Mode and Gemini; Bing Webmaster Tools and IndexNow help Copilot and ChatGPT; neither reaches Claude, which searches Brave's index. When the audit asked only Claude, an indexing fix for Google or Bing won't show in the Claude rerun: write that next to the fix, and for Claude's `found` breaks check the brand's pages on search.brave.com and rely on the third-party pages its searches already return.

For each action, write three things in the plan: the answers it should move (by id), the effort in hours or days, and the evidence that it can work (the page the engine cited instead already does exactly this).

| Break | What fixes it | How quickly answers can move |
|---|---|---|
| `read` | unblock the crawler (robots.txt or CDN), render pages on the server, lift noindex, redirect dead pages | as soon as the pages are crawled again |
| `found` | get onto the pages the engine's searches return; publish a page in the words of the engine's queries | weeks for new pages, longer for third-party placements |
| `cited` | make the brand's page more specific and more current than the page chosen instead; correct or improve the third-party page that carries the brand | weeks |
| `lifted` | put who it's for and why it fits in the first sentences of the cited page, with facts as text and the brand's name | as soon as the page is read again |
| `recommended` | answer the reason the answers give (price, missing feature, "for larger teams") on the site and in third-party sources; correct the wrong facts at their source | weeks to months |
| `unclaimed` | publish the clearest answer to that exact question | weeks |
| no source (memory) | one description of the brand, used everywhere, kept current | months |

## Writing the drafts

One folder per link in `geo/fixes/` (`1-read/`, `2-found/`, `3-cited/`, `4-lifted/`, `5-recommended/`), one file per action, named after it (`2-found/office-subscription-page.md`). Each file opens with: the action, the answers it targets, the evidence behind it, and where it goes (URL or file).

### Link 1: generated files

```bash
python3 -I <this skill's folder>/scripts/make_fixes.py geo
```

It writes to `geo/fixes/technical/`, only what needs changing: robots.txt with AI search and user crawlers unblocked (training crawlers untouched, the user's other rules kept), an llms.txt draft, the JSON-LD the site lacks for its business type, and `redirects.csv` for dead pages that answers still cite. Go through each file with the user, replace every TODO with true facts, and publish nothing yourself.

### Link 2: pages the searches can land on

- **A page in the engine's words.** When the trail shows the engine searching "<query>" and the brand has no page that matches it, the draft is that page: the query's wording in the title, the answer in its first two sentences, then who it's for, how it works, limits and prices as text, and an example.
- **Use, profile and place pages.** One per buyer situation the brand lost ("coffee for offices of 10 to 50 people", "plumber in Lyon 3e"), with that buyer's constraints and how the brand meets them. Never near-copies that only swap a city.
- **Third-party placements.** For each page in the citation gap the engine's searches return: the request to its author (below).

### Link 3: pages worth choosing

- **Against the page that won.** Use the `--compare` output: the cited page answers sooner, is more specific, newer, has the price, the table, the date? The draft closes each gap with true facts.
- **Original data.** What the brand knows that nobody publishes (prices observed across the category, a test it can run, figures from its own use, a customer survey) gets cited. Propose the cheapest to produce, write the method, and leave the numbers to the user. Never make them up.

### Link 4: passages worth lifting

Edit the cited page, before and after through `page_score.py` (it scores a local HTML file):

- the first two sentences say what the brand is, who it is for and why it fits the question, with the brand's name;
- prices, plans, limits and options as text;
- a short comparison where the buyer is choosing;
- one section per question, headed by the question;
- the "updated" date changed only when the content changed.

### Link 5: reasons to recommend, and correct facts

- **"<Brand> vs <Competitor>" and "<Competitor> alternatives"**, for the competitors the answers recommend instead. Same criteria for both, in a table, with real figures and the date checked; say where the competitor wins and for whom. A page that only praises the brand is ignored, or quoted in the competitor's favour. Also "<Brand> alternatives": people ask it, and owning the page frames the comparison honestly.
- **The objection.** When answers give a reason ("too expensive for freelancers"), answer it where engines look: the pricing page, the FAQ, the profiles, the lists.
- **Wrong facts.** Fix the brand's own pages first, then send corrections (below) to the pages the answers cited for them.
- **Pricing and product pages** with every fact buyers compare, as text.

### Messages: drafted, never sent

- **Correction to a site with a wrong fact:** the claim, the correct fact, the page that shows it, one sentence on why their readers benefit. Under 100 words.
- **Request to the author of a list** that names competitors: how the brand meets the list's own criteria, one fact that sets it apart, the link. Under 100 words. Tell the user most will go unanswered or ask for payment, and that paid placements are disclosed advertising.
- **Reply in a thread the engines cite,** only where the brand truly answers the question: the useful answer first, the affiliation stated ("I work at Nordlys"). Never a fake customer, never other accounts.
- **Profile texts:** the exact description to paste into each profile, identical to the site's.
- **Review requests:** a short, honest message to real customers for the site that matters in the category, with nothing offered for a good rating.

## Checking every draft

- Every fact checked on the live site or with the user.
- No invented figures, customers, quotes, reviews or results.
- The first two sentences answer the question, with the brand's name where it is part of the answer.
- Competitors described fairly, each claim about them with a source.
- Prices and limits as text.
- One page, one question or one comparison.
- In the market's language, written for the buyer.

## Shipping

With the site's code in the working directory and the user's yes, make the changes on a new branch and show the diff. Never merge, deploy, publish, post or send. Log each shipped change with its date and URL in `geo/fixes/shipped.md`: the rerun needs it to tell which change came before which result.
