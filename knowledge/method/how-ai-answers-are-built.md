# How AI answers are built

To change what an AI assistant says about a brand, it helps to know where the answer comes from. There are two sources, and most answers mix them.

## Memory and search

**From memory.** The model answers from what it learned in training: a compressed picture of how the web described the brand, the category and its competitors, up to its training date. Answers from memory have no links, or links added after the fact. They change slowly: only a new model version, trained on newer text, moves them.

**From search.** The assistant runs one or more web searches, reads a handful of pages, and writes its answer from them. These answers cite their sources, and they change as soon as the pages they read change. They are the part of GEO you can move in weeks.

How to tell them apart in an audit: an answer with cited links probably searched; an answer without links probably didn't. The same engine can do both, depending on the question (questions about prices, "best X in 2026" or anything recent trigger searches more often).

## Which index each engine searches

| Assistant | Searches mostly with | What it means |
|---|---|---|
| Google AI Overviews and AI Mode | Google's own index | being well indexed and ranked on Google is the entry ticket |
| Gemini | Google's index | same; `Google-Extended` in robots.txt controls Gemini's use of the site |
| Copilot | Bing's index | Bing Webmaster Tools, a submitted sitemap and IndexNow matter |
| ChatGPT | its own crawler (OAI-SearchBot) and search partners | the crawler must be allowed; third-party pages weigh heavily |
| Perplexity | its own crawler and index | PerplexityBot must be allowed; it cites many sources per answer |
| Claude | web search through its own tools (Claude-SearchBot, Claude-User) | the crawlers must be allowed |

These change. Check each vendor's crawler documentation when in doubt, and trust what your own audit shows: which domains each engine actually cites in your category.

## What a searched answer is made of

1. **The searches.** The assistant rewrites the question into one or several search queries, often more generic than the question, sometimes in English even when the question isn't.
2. **The pages it reads.** A few of the results, chosen for relevance and trust. Lists ("best X"), forum threads, review sites, publishers and the brands' own pages compete for those slots.
3. **The passages it keeps.** From each page, short passages that answer the question directly. A page that answers in its first sentences, with facts as text, gives the engine something to keep. A page that makes it scroll through marketing copy doesn't.
4. **The answer.** The assistant combines the passages, names the brands those passages name, and usually follows the consensus: a brand named on several of the pages it read is more likely to be recommended than one named on one.

## What follows for GEO

- **Be on the pages engines read,** not only on your own site: the lists, threads, videos and review sites cited in your category.
- **Make your own pages easy to quote:** a direct answer at the top, facts and prices as text, one question per page, structure that can be cut into pieces.
- **Say the same thing everywhere:** one clear sentence of what the brand is, for whom, where, on the site and on every profile. Consistency is how the memory side slowly changes.
- **Let the crawlers in:** a blocked crawler or a JavaScript-only page takes you out of every answer that engine builds.
- **Measure, don't guess:** the audit shows which sources each engine uses for your questions; they differ by category, country and language.
