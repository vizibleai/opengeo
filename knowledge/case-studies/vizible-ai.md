# Vizible AI audits itself

We ran OpenGEO on our own brand before publishing it. The result is a common case: a technically clean site that AI assistants almost never recommend, because the chain breaks before they ever see it. It also shows one trap worth knowing about when you test your own brand.

## The setup

- **Brand:** Vizible AI, a GEO software, selling to marketing teams and agencies in France and Europe.
- **Questions:** 30 French buyer questions without the brand's name (15 in the category's words, 15 in the buyer's), plus 5 with it, kept out of the score.
- **Engines:** Claude (Claude Code with web search, from an empty folder) on all 30 questions, 3 samples for the 10 closest to buying: 50 answers. ChatGPT, Perplexity, Gemini, Google AI Mode and AI Overviews on 3 "best tool" questions, collected by hand: 15 answers. Copilot wasn't collected.
- **Date:** 2 December 2026. One country, one day, few samples outside Claude: read the numbers as a direction, not a market share.

## The verdict

**Recommended in 2 of 65 answers, both by ChatGPT.** Claude never recommended, named or cited Vizible AI in 50 answers. On the 3 questions asked to the six engines, ChatGPT recommended it twice; Perplexity, Gemini, AI Mode and AI Overviews never did. Two tools, Otterly.AI and Peec AI, led almost everywhere.

## Where the chain broke

| Link | Answers that broke there | What we saw |
|---|---|---|
| 1. Read | 0 | no crawler blocked in robots.txt or by the CDN, 1,827 words readable without JavaScript, prices as text, a sitemap with true dates |
| 2. Found / 3. Cited | 58 | the brand's pages and the pages naming it were missing from what the engines searched and kept |
| 4. Lifted | 0 | |
| 5. Recommended | 0 | |
| Nobody recommended | 5 | Claude's answers to "how to" questions, such as getting a company recommended by ChatGPT |

This run came before OpenGEO recorded Claude's search trail, so we can't say for each answer whether the brand's pages were never returned (link 2) or returned and set aside (link 3). Everything we could check points to link 2:

- **Not on the shelf.** For two of the questions closest to buying, no page of vizibleai.com was in the first 15 web results, while several small competitors were, with their own page.
- **Not on the lists either.** Of the 17 pages Claude cited most, only one named Vizible AI. The most cited, a French software directory's "GEO tools" comparison (24 of 50 answers), lists 12 tools and not Vizible AI, although Vizible AI has a profile on the same site.
- **Quality wasn't the issue.** Vizible AI's comparison pages scored 100 on the page score; the pages cited in their place scored 75 to 89.

**And when the chain held, it worked.** In both answers where ChatGPT recommended Vizible AI, it had just read a French consultant's list that names it, or vizibleai.com itself. No answer cited the brand's page or named the brand and then recommended someone else: nothing broke at links 4 or 5. The problem is upstream.

## What the engines said when asked by name

Asked about Vizible AI directly, Claude described the site correctly when it read it, and got things wrong when it read third-party profiles:

- the engines tracked, listed as "Claude, DeepSeek, Mistral" (review site profiles, out of date);
- "from 45 dollars", with no other plan found (a directory showing only one plan);
- "based in Paris" (it's Suresnes), and a business database with a typo in the domain name;
- for agencies, "choose a competitor", with white label presented as that competitor's strength alone; Vizible AI has it.

The objection that came back every time: "no reviews on G2", "a recent tool".

## The trap: an assistant that knows who is asking

Our first collection was contaminated. Although started from empty folders, the Claude runs inherited the session's skills, memory and email: six answers addressed the founder directly and mentioned the brand only because of that. A stranger asking the same questions would never have seen it.

We threw those answers away and changed the collection script: each run now starts without skills, MCP servers, auto-memory or inherited context, and a probe question ("do you know who I am?") runs first. If Claude names the brand before any question, collection stops. Anyone whose Claude memory, instructions or skills mention their company should expect the same bias in any self-test, with any tool.

## What we're fixing, link by link

1. **Link 2, the lists:** ask the comparison pages the engines search most to include Vizible AI, starting with the directory where we already have a profile; corrections and facts, not pitches.
2. **Link 2, our pages:** make sure our comparison and "alternatives" pages can be found for the engines' queries (indexing, internal links, wording of the queries).
3. **Link 5, wrong facts:** correct the review site and directory profiles (engines tracked, plans and prices, address, domain), and ask customers for honest reviews.
4. **The questions nobody wins:** a direct answer page for "how to get my company recommended by ChatGPT", and for the other how-to questions.

We'll rerun the same questions, the same way, with the search trail on, once these ship, and publish what moved, including if nothing did.

## Takeaways for any brand

- A clean site check says link 1 holds, nothing more. Measure the answers.
- In categories full of "best X" pages, link 2 decides: if the lists the engines search don't name you, no page of yours will be read.
- Directory and review profiles are what engines quote about you when asked by name. Keep them as current as your own site.
- Test as a stranger: make sure the assistant you test with doesn't know who you are.
