# The sources AI trusts

AI answers that search the web are built from a handful of pages. Most of the time, those pages are not the brand's own: lists, forums, videos, review sites and the press decide who gets named. This step finds which ones, and which of them leave the brand out.

## 1. Where answers come from

From `results.json` (`sources`):

1. **The most-cited domains**, overall and per engine. Engines differ: one may lean on forums, another on review sites, another on publishers. A brand can win one engine and be absent from another because their sources differ.
2. **Sources by type.** Check the script's guess for the 10 most-cited domains and correct it in `source_types_manual`. Then say plainly where the category's answers come from: "In your category, 40% of citations are comparison lists and 25% are forum threads; your own site is 2%."
3. **Searched or from memory.** Answers without links come from what the model already knows. If most answers on one engine have no links, new pages won't move it soon; consistent mentions across the web will, slowly.

## 2. The mention gap

The pages that name competitors and not the brand are the shortest path into answers that search the web.

1. Open the 10 most-cited third-party pages. For each, note which brands it names, where the brand is (or that it's missing), and any wrong or outdated fact about it.
2. Find more of them with your web search tool, in the market's language:
   - `best <category> <country or city>`, `top <category> <year>`
   - `<competitor> alternatives`, `<competitor> vs`
   - `site:reddit.com <category>`, and the country's forums
   - `site:youtube.com <category> review` (or the market's words for "review")
3. Keep the pages that name 2 or more competitors and not the brand. For each, record the publisher, the author if named, the date, how to reach them (contact page, update form, comments, author's profile), and whether inclusion looks paid (affiliate links, "sponsored").

Save it as a table in `geo/notes/sources.md`: page, type, competitors named, brand there or not, publisher, contact, paid or not. It becomes the outreach list in Step 9.

## 3. Why their page wins

For each lost question where an answer cited a competitor's own page:

```bash
python3 -I <this skill's folder>/scripts/page_score.py --compare <their page> <our closest page> --question "<the question>" --brand "<brand>"
```

Then read both pages and write one line per question: "Café Brasero wins q07 because its 'office coffee subscription' page answers the question in its first sentence and lists prices per kilo; we only have a general subscription page."

If the brand has no page about that question, write that down. It's usually the finding, and the fix is a page.

## 4. The brand's profiles

Engines lean on the sites that describe companies: review sites and marketplaces, business directories, maps, Wikipedia and Wikidata, LinkedIn, the registries of the category (app stores, plugin directories, package registries, agency directories), and for local businesses Google Business Profile, Apple Maps, Bing Places and the country's yellow pages.

For each one that matters in the category:

- Copy the one-line description and put them all side by side, with the site's own description from `site.json` (`brand.descriptions`). Different categories or audiences make engines describe the brand vaguely, or mix it up with another company.
- Flag outdated prices, plans, addresses, hours, products and logos.
- Note the profiles competitors have and the brand doesn't.

Some of these sites block automated reading. Use your web search tool's excerpt, or ask the user to open the page and paste the description.

Output a table: site, description today, what's wrong or missing, the fix.
