# The site, as answer engines read it

Two scripts, then a few checks by hand. Read their output with this page open: what each result means, how bad it is, and what the scripts can't see.

## site_check.py: can AI reach the site?

**robots.txt, per crawler.** The script reads the rules the way Google does (the longest matching rule wins, Allow wins a tie) for the homepage and the key pages it finds linked from it. Crawlers come in four kinds:

| Kind | Crawlers | Blocking it means |
|---|---|---|
| search | OAI-SearchBot, PerplexityBot, Claude-SearchBot, Googlebot, Bingbot, DuckAssistBot, Applebot, Amazonbot | that engine can't index the pages, so it can't cite them |
| user | ChatGPT-User, Perplexity-User, Claude-User, MistralAI-User | the assistant can't open the page when a person asks it to |
| grounding | Google-Extended | Gemini apps may not use the site; it can drop out of Gemini's citations |
| training | GPTBot, ClaudeBot, Applebot-Extended, Meta-ExternalAgent, CCBot | stays out of future model training; a choice, not an error |

Googlebot feeds Google Search, AI Overviews and AI Mode together: there is no way to stay in Search and out of AI Overviews with robots.txt. Bingbot feeds Copilot and every assistant that searches with Bing.

The script only reports search, user and grounding blocks as problems. It lists blocked training bots separately: mention them, and let the user decide.

**CDN and firewall.** The homepage is fetched as a browser and as several AI crawlers. A 403, 429, 503 or a challenge page for the crawlers only means a bot setting in the CDN (often Cloudflare's "Block AI bots" or "Bot fight mode") is blocking them even when robots.txt allows them. The fix is in the CDN settings, not robots.txt. The test uses fake user agents from the user's own IP, and CDNs check real crawlers by IP: confirm in the CDN's logs or bot settings before changing anything.

**Text without JavaScript.** Most AI crawlers read the HTML the server sends and never run JavaScript. A page with a large HTML file and almost no text is a page they see as empty. The fix is server-side rendering or static generation for every marketing, product, pricing and docs page.

**noindex, canonicals, broken pages.** A `noindex` tag or `X-Robots-Tag` header removes a page from search engines, and from the AI answers built on them. A canonical pointing to another URL tells engines to use that one instead. A page cited by AI that now answers 404 sends the engine, and the buyer, nowhere: redirect it.

**Sitemap.** Count, last-modified dates, and fake freshness (every page with the same date). Engines use the dates to choose recent pages; fake dates teach them to ignore yours.

**llms.txt.** Whether `/llms.txt` exists, has a title and a one-line summary, and lists key pages. It is cheap and useful for agents that read sites, but on its own it doesn't make a brand recommended. Don't sell it as a fix for visibility.

**Prices as text.** Prices inside images, sliders or JavaScript widgets can't be quoted. Engines then quote whatever price a third-party page shows, often an old one.

**Brand consistency.** The script puts side by side how the brand describes itself: homepage title, meta description, og:description, Organization schema, llms.txt summary, about page. Read them together. If they give different categories, audiences or offers, engines blend them, or describe the brand vaguely. Write one clear sentence ("<Brand> is a <what> for <whom> in <where>") and use it in all of them. An Organization schema with `sameAs` links to the brand's real profiles helps engines connect the brand to what others say about it.

## page_score.py: can AI use the pages?

Each page gets a score out of 100. Pages and articles are scored differently: a homepage or a pricing page isn't expected to cite sources or carry a byline, an article or guide is.

| Check | Why answer engines care |
|---|---|
| Content readable without JavaScript | they can only quote what they can read |
| Answers the question in the first sentences | engines lift short, direct passages; a page that answers after three paragraphs of introduction loses to one that answers at once |
| Clear title and meta description | they decide whether the page is about the question |
| Structure | H2 and H3 sections, some phrased as the buyer's questions, let engines take one answer without the rest |
| Lists and tables | steps, options, prices and comparisons are what engines reuse most often |
| Facts and numbers as text | precise, checkable facts get quoted; vague claims don't |
| Cites its sources (articles) | pages that show where their facts come from are treated as more reliable |
| Dated and recently updated (articles) | engines prefer recent pages for anything that changes |
| Says who wrote it (articles) | an identified author or team makes the page easier to trust |
| Schema that matches the page | structured facts (organization, product, offer, article, local business) are easy to extract; FAQ schema for questions that aren't visible is a mismatch |
| Names the brand where engines look | an engine quoting the page should quote the name with it |

The score is a checklist, not a ranking factor published by any engine. Use it to compare a page with the competitor page that won the same question (`--compare`), and to check a draft before it ships (it reads local HTML files too).

## Checks by hand

- **Dead pages AI still cites.** In `results.json`, take every cited URL on the brand's domain and check it answers 200 (`curl -sI <url>`). Redirect each 404 to the closest live page.
- **Google and Bing indexes.** AI Overviews and AI Mode start from Google's index; Copilot and several assistants from Bing's. Ask the user to check that the key pages are indexed in Google Search Console and Bing Webmaster Tools, and that the sitemap is submitted to both. IndexNow gets new pages into Bing quickly.
- **Server logs.** If the user can export them (or see them in their host or CDN), count visits from AI crawlers per page. Pages no crawler ever opens can't be cited.

```bash
grep -Eio "OAI-SearchBot|ChatGPT-User|GPTBot|PerplexityBot|Perplexity-User|Claude-SearchBot|Claude-User|ClaudeBot|bingbot|Googlebot|MistralAI-User" access.log | sort | uniq -c | sort -rn
```

- **Dates that tell the truth.** Open three key pages: does the "last updated" date match what the page says?
