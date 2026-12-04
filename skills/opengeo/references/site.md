# Links 1 and 4: the site, as engines read it and quote it

Link 1 is whether an engine can read the brand's pages at all. Link 4 is whether, once it reads one, it finds a passage worth taking that names the brand and says why it fits. `site_check.py` tests the first, `page_score.py` the second. Read their output with this page open.

## Link 1, Read: `site_check.py`

**robots.txt, crawler by crawler.** The script applies the rules as Google does (the longest matching rule wins, Allow wins a tie) to the homepage and the key pages linked from it. AI crawlers do four different jobs:

| Job | Crawlers | Blocking it means |
|---|---|---|
| search | OAI-SearchBot, PerplexityBot, Claude-SearchBot, Googlebot, Bingbot, DuckAssistBot, Applebot, Amazonbot | the engine can't index the pages, so its searches never return them |
| user | ChatGPT-User, Perplexity-User, Claude-User, MistralAI-User | the assistant can't open the page in the middle of an answer |
| grounding | Google-Extended | Gemini apps may not use the site, and it drops out of Gemini's sources |
| training | GPTBot, ClaudeBot, Applebot-Extended, Meta-ExternalAgent, CCBot | the site stays out of future training; a choice, not a fault |

Googlebot serves Google Search, AI Overviews and AI Mode at once: robots.txt can't keep a site in Search and out of AI Overviews. Bingbot serves Bing, Copilot and every assistant that searches with Bing.

Only search, user and grounding blocks are reported as problems; blocked training crawlers are listed apart for the user to decide. `score_answers.py` maps each engine to its crawlers, so an answer from an engine that can't read the site is diagnosed at link 1.

**The CDN or firewall.** The homepage is requested as a browser and as several AI crawlers. A 403, 429, 503 or a challenge page served only to the crawlers is a bot setting in the CDN (Cloudflare's AI bot blocking or bot fight mode, for example) overriding robots.txt. It is fixed in the CDN, not in robots.txt. The test sends the crawlers' user agents from the user's own connection, and CDNs recognise real crawlers by their IP addresses: confirm in the CDN's settings or logs before changing anything.

**Text without JavaScript.** Most AI crawlers read the HTML as the server sends it and don't run scripts. A heavy page with almost no text in its HTML is an empty page to them. The fix is rendering on the server, or static pages, for everything a buyer might ask about: marketing, product, pricing, docs.

**noindex, canonical, dead pages.** A `noindex` tag or `X-Robots-Tag` header takes the page out of search indexes, and out of the answers built on them. A canonical pointing elsewhere tells engines to use the other URL. A page that answers cite and that now returns 404 sends engines and buyers nowhere: redirect it.

**Sitemap.** How many URLs, their last-modified dates, and fake freshness (every page with the same date). Engines lean on dates to prefer recent pages; dates that lie get ignored.

**llms.txt.** Whether `/llms.txt` exists, with a title, a one-line summary and the key pages. Cheap, and useful to agents that read sites, but it doesn't make a brand recommended on its own. Don't present it as the fix.

**Prices as text.** Prices in images, sliders or scripted widgets can't be quoted, so engines quote the price some other page shows, often an old one.

**One description.** The script lines up how the brand describes itself: title, meta description, og:description, Organization schema, llms.txt summary, about page. Different categories, audiences or offers across them blur the brand for every engine. Settle one sentence ("<Brand> is a <what> for <whom> in <where>") and use it everywhere. An Organization schema with `sameAs` links to the brand's real profiles connects the site to what others write about it.

## Link 4, Lifted: `page_score.py`

An engine doesn't quote pages, it quotes passages. Each page gets a score out of 100 for what an engine can take from it. Pages and articles are scored apart: a homepage or a pricing page isn't expected to cite sources or carry a byline, an article or guide is.

| Check | Why it decides what gets lifted |
|---|---|
| Text readable without JavaScript | nothing unreadable can be quoted |
| The answer in the first sentences | engines take short, direct passages; a page that answers after three paragraphs loses to one that answers at once |
| Clear title and meta description | they tell the engine what the page is about before it reads it |
| Sections that stand alone | H2 and H3 headings, some worded as the buyer's questions, let the engine take one part without the rest |
| Lists and tables | steps, options, prices and comparisons are the passages reused most |
| Facts and figures as text | precise, checkable statements are quoted; claims without a fact aren't |
| Sources cited (articles) | a page that shows where its facts come from is treated as more reliable |
| Dated and kept current (articles) | engines prefer recent pages for anything that changes |
| A named author or team (articles) | an identified author makes a page easier to trust |
| Schema that matches the page | organization, product, offer, article and local business facts are easy to extract; FAQ schema for questions not on the page is a mismatch |
| The brand named in its own copy | a passage taken without the name carries nobody to the answer |

The last check matters most for link 4: an answer that cites the brand's page without naming the brand (`cited_not_named` in `results.json`) took a passage where the name wasn't.

The score is a checklist, not a published ranking factor. Use it to compare a brand page with the page an engine chose instead for the same question (`--compare`), and to check a draft before it ships (it reads local HTML files).

## By hand

- **Cited pages that are now dead.** Take every cited URL on the brand's domain from `results.json` and check it answers 200 (`curl -sI <url>`). Redirect each 404 to the nearest live page; `make_fixes.py` drafts the list.
- **Search indexes.** AI Overviews, AI Mode and Gemini start from Google's index; Copilot and several assistants from Bing's; Claude searches Brave's. Ask the user to confirm in Google Search Console and Bing Webmaster Tools that key pages are indexed and the sitemap is submitted to both. IndexNow brings new pages into Bing quickly. Brave has no such console: search the brand's name and key pages on search.brave.com to see what Claude can find.
- **Crawler visits in the logs.** If the user can export server logs, or read them in their host or CDN, count AI crawler visits per page. A page no crawler opens can't be found, cited or lifted. `references/measure.md` has the commands.
- **Honest dates.** Open three key pages: does the "updated" date match what the page says?
