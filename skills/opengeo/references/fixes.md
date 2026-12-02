# Writing the fixes

One file per fix in `geo/fixes/`, named after the action (`01-office-subscription-page.md`). Each starts with four lines: the action, the evidence it comes from (the report row), the questions it should move, and where it goes (URL or file).

## Technical fixes: generated

```bash
python3 -I <this skill's folder>/scripts/make_fixes.py geo
```

It writes `geo/fixes/technical/`, only where something needs fixing:

- **robots.txt:** the current file with AI search and user crawlers unblocked; training crawlers left as they were.
- **llms.txt:** a draft with the brand in one sentence and its key pages.
- **schema.json:** JSON-LD for the brand, with the type that fits the business (software, online store, local business, service).
- **redirects.csv:** pages cited by AI answers that are now broken, each with the closest live page.

Read each file with the user. Fill every TODO with true facts (ask when you don't know them), and never publish anything yourself.

## Pages

**A page for one buyer question.** The title is the question in the buyer's words. The first one or two sentences answer it, naming the brand only where it is genuinely an answer. Then the detail: who it's for, how it works, limits, prices, an example. Most AI-referred visits land on pages like this, not on the homepage.

**"<Brand> vs <Competitor>" and "<Competitor> alternatives".** One per competitor that wins answers. The same criteria for both, with real numbers (price at a stated quantity, limits, delivery times, supported tools). Say where the competitor is better and who should choose it. Pages that only praise the brand get skipped, or cited for the competitor. Also write "<Brand> alternatives": buyers ask for it, and owning that page lets the brand frame the comparison.

**Use-case, persona and city pages.** One per buyer profile, need or place from the questions where the brand lost ("coffee for offices of 10 to 50 people", "plumber in Lyon 3e"). The buyer's specific constraints, how the brand meets them, a real customer example if there is one. Never generate near-identical pages that only swap a city name.

**Original data.** What the brand knows that nobody publishes: prices observed across the category, a benchmark it can run, figures from its own usage, a survey of its customers. Data gets cited. Suggest the cheapest one to produce; write the method and leave the numbers to the user. Never invent them.

**Pricing and product pages.** Every price, plan, limit and option as text. What each plan or product includes. Product pages with the facts buyers compare: size, material, compatibility, delivery, returns.

**FAQ sections.** Only real questions buyers ask, answered in two or three sentences each, visible on the page. FAQ schema only for questions that are visible.

## Edits to existing pages

Run `page_score.py` on the page before and after: the draft can be a local HTML file.

- **Pages AI cites without recommending the brand:** add what a recommendation needs: who it's for, a direct answer at the top, prices, a comparison, proof.
- **Pages with wrong or outdated facts:** fix the facts. Change the "updated" date only when the content changed.
- **The brand's one-sentence description:** the same sentence in the homepage title or description, the Organization schema, llms.txt, the about page and every profile.

## Emails and posts: drafts only, never sent

- **Correction request** to a site that states a wrong fact: the wrong fact, the right one, the page that proves it, one line on why it matters to their readers. Under 100 words.
- **List inclusion request** to the author of a list that names competitors: why the brand meets the list's own criteria, one fact that sets it apart, a link. Under 100 words. Tell the user most will go unanswered or ask for payment.
- **Forum reply** in a thread AI cites, only where the brand genuinely answers the question: a useful answer first, the affiliation stated plainly ("I work at Nordlys"). Never pretend to be a customer, never use other accounts.
- **Profile texts:** the exact text to paste into each profile so the description matches everywhere.
- **Review requests:** a short, honest message the brand can send to real customers, asking for a review on the site that matters in its category. Never offer anything in exchange for a positive review.

## Checklist for every draft

- Every fact is true, checked on the live site or with the user.
- No invented numbers, customers, quotes, reviews or results.
- The first two sentences answer the question.
- Competitors are described fairly, with a source for each claim about them.
- Prices and limits are text.
- One page, one question or one comparison.
- In the market's language, written for people first.

## Shipping

If the site's code is in the working directory and the user says yes, make the changes on a new branch and show the diff. Never merge, deploy, publish, post or send. Record each shipped fix with its date in `geo/fixes/shipped.md`, so the rerun can tell which changes came before which results.
