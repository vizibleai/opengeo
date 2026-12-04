# The GEO chain

An answer that searches the web is assembled in a fixed order. The engine has to be able to read the brand's pages, its searches have to bring up pages that carry the brand, it has to choose some of those pages as sources, it has to take passages from them that name the brand, and then it has to put the brand forward. A brand can drop out at any of these points, and each point has its own fixes. This page defines the five links, how each one is tested, and how an answer is diagnosed.

## The five links

| Link | It holds when… | Tested with | Typical break |
|---|---|---|---|
| **1. Read** | the engine's crawlers can fetch the brand's pages and see their text | `site_check.py` (robots.txt per crawler, CDN, text without JavaScript, noindex) | a crawler blocked in robots.txt or by a bot setting, pages empty without JavaScript |
| **2. Found** | the searches the engine runs for the question return pages that carry the brand: its own, or third-party pages that name it | Claude's search trail (`<id>.trail.json`), your own searches with the same queries | the engine searches in words the brand's pages don't use; the lists it lands on don't name the brand |
| **3. Cited** | the engine picks pages that carry the brand as sources for its answer | the links in each answer, `results.json` → `sources` | retrieved and set aside: a weaker, older or less specific page than the one it chose |
| **4. Lifted** | the passage taken from the brand's page says why the brand fits the buyer | `page_score.py` on the cited page, read against the question | the page is cited for a definition or a detail, and the reason to choose the brand isn't in a quotable sentence |
| **5. Recommended** | the answer presents the brand as a good choice, with correct facts | your reading of every answer (`recommended`, `tone`), the branded questions | named and passed over (price, fit, "for bigger teams"), or described wrongly |

Answers from memory (no search, no links) skip links 1 to 4: the model writes from what it learned. They move only as the web's description of the brand becomes consistent and as new models are trained on it. Report how many answers had no source at all, per engine.

## What the script works out

`score_answers.py` fills these per answer, from the answer text, the trail and `site.json`:

- `named`: tracked brands in order of first mention. A brand named only inside a link counts as cited, not named.
- `cited_urls` and `cites_brand`: the links in the answer, and whether one is on the brand's domain.
- `trail`, `searches`, `retrieved_urls`, `brand_retrieved`: for Claude's answers, the queries it ran and every URL its searches returned or it opened; whether one is on the brand's domain. For engines collected by hand there is no trail: `brand_retrieved` is `null`.
- `unreadable`: why this engine can't read the site, from `site.json` (the crawlers each engine uses are mapped in the script).

## What you fill in

Read every discovery answer and fill two fields in `results.json`. The script keeps them on every rerun.

**`recommended`**: the brands the answer puts forward as a good choice for this buyer, in the answer's order. `[]` when it puts nobody forward.

- A brand named to be set aside ("X is expensive", "avoid Y for small teams") is not recommended.
- In "alternatives to X", X is the starting point, not a recommendation.
- A list with no verdict ("brands include A, B and C") recommends nobody; one that says "good options are A, B and C" recommends all three, in that order.
- A product of the brand counts as the brand. A marketplace page counts as the brand only when the answer names the brand.

**`tone`**: only when the answer names the brand: `positive`, `neutral` or `negative`, with the deciding sentence in `tone_quote`.

## The diagnosis: `breaks_at`

Run the script again once `recommended` is filled. For every discovery answer that doesn't recommend the brand, it sets `breaks_at` to the first link that failed:

| `breaks_at` | Rule, checked in this order | What it tells you |
|---|---|---|
| `unclaimed` | the answer recommends nobody | nobody owns this question yet: the cheapest win in the audit |
| `lifted` | the brand's own page is cited, others are recommended | the engine used the page and didn't find the reason to pick the brand in it |
| `recommended` | the brand is named, its site isn't cited, others are recommended | the engine knows the brand and chose against it: find the reason it gives |
| `read` | the brand is absent, and this engine's crawlers can't read the site | nothing else matters until this is fixed |
| `cited` | the brand is absent, and its pages came up in the engine's searches | found and set aside: compare its page with the one that was cited |
| `found` | the brand is absent, and its pages never came up (or, without a trail, never appear in the sources) | the engine's searches land elsewhere: get onto those pages, or publish one that matches the query |

Overrule it when your reading says otherwise, by editing `breaks_at`; the script keeps a value you changed (`breaks_at_manual: true`). Common reasons to overrule:

- A third-party page that names the brand was retrieved or cited, but the answer still left the brand out: `cited` or `lifted`, not `found`.
- The answer describes the brand with wrong facts or a negative reason that comes from a source: `recommended`, and record the fact in `geo/notes/accuracy.md`.
- A namesake was named, not the brand: check `named` against the sentence.

Without a trail (ChatGPT, Gemini, Perplexity, Copilot and Google, pasted by hand), `found` and `cited` can't be told apart: both mean "not in the sources". Say so next to those numbers.

## The numbers

Discovery questions only; branded questions stay out of every rate.

- **Recommended:** answers recommending the brand ÷ answers with `recommended` filled. **First place:** answers where it comes first. **Position:** its average rank when recommended.
- **Named:** answers naming it ÷ answers.
- **Own site cited:** answers citing the brand's domain ÷ answers.
- **Found:** answers whose search trail contains the brand's domain ÷ answers with a trail.
- **Where the chain breaks:** the count of each `breaks_at`. The headline of the report.
- **Share of voice:** the brand's recommendations ÷ all recommendations, for every brand.
- **Citation share:** each domain's citations ÷ all citations (`sources.top_domains[].share`): who owns the sources in the category.
- **Retrieved, not cited:** domains that come up in the searches and are rarely kept (`sources.retrieved`): what the engine reads and doesn't trust.

Split by engine and by question type. The `words` column (category or buyer vocabulary) changes the searches the engine runs: compare the queries in the trail for both kinds, and the break they lead to.

With several samples of one question, report "recommended in 2 of 3" and point out the questions where samples disagree.

## Source types

Every cited or retrieved domain gets a type: `brand`, `competitor`, `forum`, `video`, `review`, `list` (pages ranking or comparing several products), `news`, `encyclopedia`, `docs`, `social`, `directory` (event calendars, company and supplier directories), `other`. Check the guesses for the 10 most-cited domains and correct them in `source_types_manual`; corrections are kept.

## Reading the numbers honestly

- One sample per question is one draw: write "one sample" next to the number.
- Compare two runs only when they were collected the same way: engines, questions, country, logged out or temporary chats.
- A young brand absent from most answers isn't failing; the chain shows where to start. Describe what the answers show, not the company.
