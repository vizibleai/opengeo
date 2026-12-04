# The GEO chain

Generative engine optimization starts with one question: how does an AI assistant end up recommending a brand? For the answers that search the web, which are most commercial answers on most engines, the path is always the same five links. A brand that drops out at one of them never reaches the next.

## Two kinds of answers

**Searched.** The assistant runs web searches, reads a few pages and writes from them. Its answer cites sources and changes as soon as those pages change. This is where GEO work pays off within weeks, and where the chain applies.

**From memory.** The assistant answers from what its model learned in training. There is no search, so no chain: the answer reflects how the web described the brand up to the training date, and it moves only with new models. Answers without any source are usually from memory. In Vizible AI's data, about a quarter of Gemini's answers have no source, against none of Perplexity's.

The same engine does both, depending on the question: prices, "best X this year" and anything recent trigger a search more often.

## The five links

**1. Read.** Before any answer, the engine's crawlers have fetched the brand's pages, and some engines open pages live while answering. A crawler blocked in robots.txt or by a CDN bot setting, a page that is empty without JavaScript, a noindex tag: the brand is out of every answer that engine builds from the web.

**2. Found.** The engine turns the question into one or more web searches, in its own words: often shorter, more generic, sometimes in English, sometimes with the year added. Only the pages those searches return can be used. A brand whose pages don't match the engine's queries, and who is missing from the pages that do, is never in the running.

**3. Cited.** From the results, the engine keeps a handful of sources: Perplexity around ten per answer, Gemini and AI Mode two or three. It prefers pages that answer this exact question, recent ones, and the kinds of sites it trusts in the category (lists, forums, videos, review sites, publishers). A brand page can be returned and still set aside for a more specific one.

**4. Lifted.** The engine doesn't copy pages, it takes passages: a sentence that answers, a row of a table, a price. If the passage it lifts from the brand's page doesn't say who the brand is for and why it fits, or doesn't even contain the brand's name, the citation carries nothing to the answer.

**5. Recommended.** The engine writes the answer and usually follows the weight of its sources: a brand named on several of the pages it kept is more likely to be put forward than one named on one. It also repeats what those pages say, right or wrong: an old price, a missing feature, "for bigger companies".

## Which index each engine searches

| Assistant | Searches mostly with | For link 1 |
|---|---|---|
| Google AI Overviews and AI Mode | Google's index | Googlebot; being indexed and ranking on Google is the entry ticket |
| Gemini | Google's index | Googlebot, and `Google-Extended` for Gemini's use of the site |
| Copilot | Bing's index | Bingbot; Bing Webmaster Tools, a submitted sitemap, IndexNow |
| ChatGPT | its own crawler and search partners | OAI-SearchBot and ChatGPT-User |
| Perplexity | its own crawler and index | PerplexityBot and Perplexity-User |
| Claude | Brave Search's index (Anthropic lists Brave as its web search provider) | Claude-SearchBot and Claude-User; Google Search Console and Bing Webmaster Tools don't reach it, so check the brand's pages on search.brave.com |

This changes. When in doubt, read each vendor's crawler documentation, and trust what your own audit shows.

## Why the chain is the right frame

- **It explains the loss, not just the score.** "Recommended in 3 of 30" says how bad it is. "26 of the 27 lost answers never found the brand's pages" says what to do.
- **Fixes belong to one link.** A better page fixes link 4 and does nothing for an answer that breaks at link 2. A list placement fixes link 2 and does nothing for an engine that can't read the site.
- **It shows progress before the result.** An answer that moves from "not found" to "cited and passed over" is closer, even if the brand isn't recommended yet.
- **Part of it is visible.** Claude's search trail shows link 2 directly: the queries it ran and what they returned. For other engines, their citations show links 3 to 5.

The guides in [`links/`](links/) take each link in turn: how to test it by hand, what breaks it, how to fix it.
