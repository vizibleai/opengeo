# Links 2 and 3: what the engines search, and what they cite

A searched answer rests on a few pages, and most of them aren't the brands' own: lists, threads, videos, review sites and the press decide which names reach the answer. Link 2 is whether those pages come up when the engine searches; link 3 is whether it keeps them. This guide covers both, then the brand's profiles, which feed both.

## Part 1: the searches (link 2)

**Read the queries.** `results.json` → `searches` lists every query Claude ran, by answer. Look for:

- **How it rewrites the question.** Often shorter and more generic than what the buyer typed, sometimes in English for a question asked in another language, sometimes with the current year added.
- **How many searches per answer.** One search means one set of results decided everything; several mean the engine compared.
- **The vocabulary.** Compare the queries behind `category` and `buyer` questions. The brand may own the category's name and be absent from the problem's wording, or the reverse.

**Replay them.** For every question the brand lost at `found`, run the engine's exact queries with your web search tool, in the market's language. Note where the brand's own pages appear, the first five results, and whether each of those names the brand. A brand page on page two of a query the engine runs is a page the engine doesn't see.

**What came back.** `sources.retrieved` lists the domains Claude's searches returned, how often, and how often they were then cited. The domains that come up most are the shelf the engine shops from in this category.

Write it up in `geo/notes/searches.md`: the queries that matter, what ranks for them, and the brand's position.

## Part 2: the citations (link 3)

From `results.json` → `sources`:

1. **Citation share.** `top_domains` gives each domain's share of all citations, overall and per engine (`by_engine`). Say it plainly: "In this category, comparison lists hold 35% of the citations and forums 22%; the brand's site holds 3%." Engines differ: one leans on forums, another on publishers, so a brand can be cited by one and absent from another.
2. **Source types.** Check the script's type for the 10 most-cited domains and fix the wrong ones in `source_types_manual`.
3. **Retrieved and passed over.** Domains with many `retrieved` and few `cited` are pages the engine reads and doesn't trust for this question. When the brand's own domain is one of them, the break is at link 3: compare its page with the page the engine cited for the same answer:

   ```bash
   python3 -I <this skill's folder>/scripts/page_score.py --compare <cited page> <brand page> --question "<the question>" --brand "<brand>"
   ```

   Then read both and write one line per question: "q07: the cited page answers 'office coffee subscription' in its first sentence with prices per kilo; ours is a general subscription page that never says 'office'." If the brand has no page for the question, that is the finding.
4. **Answers with no source.** Count them per engine. They come from the model's memory and move slowly; new pages won't change them soon, a consistent description across the web will, over months.

## Part 3: the citation gap

The cited pages that name competitors and not the brand are the shortest way into searched answers.

1. Open the 10 most-cited third-party pages. For each: the brands it names, whether the brand is there, any wrong or old fact about it.
2. Find more with your web search tool, in the market's language: `best <category> <country or city>`, `top <category> <year>`, `<competitor> alternatives`, `<competitor> vs`, `site:reddit.com <category>` and the country's forums, `site:youtube.com <category>` with the market's word for review.
3. Keep the pages naming 2 or more competitors and not the brand. For each, record who publishes it, the author if named, the date, how to reach them (contact page, update form, comments, author profile), and whether placements look paid (affiliate links, "sponsored").

Add the table to `geo/notes/sources.md`, one row per page: URL, type, answers citing it, competitors named, brand present, publisher, contact, paid. It becomes the outreach list of the fix plan.

## Part 4: the brand's profiles

Engines describe companies from the sites that describe companies: review sites and marketplaces, business directories, maps, Wikipedia and Wikidata, LinkedIn, the category's own registries (app stores, plugin directories, package registries, agency directories) and, for local businesses, Google Business Profile, Apple Maps, Bing Places and the country's directories. These pages are found and cited too.

For the ones that matter in the category:

- Line up each profile's one-line description with the site's own (`site.json` → `brand.descriptions`). Different categories or audiences produce vague answers, or answers that mix the brand up with someone else.
- Mark old prices, plans, addresses, hours, products and logos.
- Note the profiles competitors have and the brand lacks.

Some of these sites refuse automated reading: use the excerpt your web search shows, or ask the user to paste the description.

Record it as one row per profile: the site, its current description, the problem, the correction to make.
