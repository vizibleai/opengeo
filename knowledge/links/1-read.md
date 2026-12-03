# Link 1: Read

Can the engines' crawlers fetch the brand's pages and see their text? It is the cheapest link to test and the most damaging to miss: a break here takes the brand out of every answer that engine builds from the web, whatever the quality of the pages.

## Test it in ten minutes

1. **robots.txt.** Open `yoursite.com/robots.txt`. Look for `Disallow: /` under `OAI-SearchBot`, `ChatGPT-User`, `PerplexityBot`, `Perplexity-User`, `Claude-SearchBot`, `Claude-User`, `Googlebot`, `Bingbot`, or under `*` with no exception for them. Blocking training crawlers (`GPTBot`, `ClaudeBot`, `CCBot`, `Google-Extended` for training) is a separate choice and doesn't block search.
2. **The CDN.** If the site is behind Cloudflare or a similar service, look for "block AI bots", "bot fight mode" or a challenge for unknown bots. These override robots.txt.
3. **Without JavaScript.** In your browser's developer tools, disable JavaScript and reload the homepage and the pricing page. Roughly what you see is what most AI crawlers read.
4. **Indexed?** Search `site:yoursite.com` on Google and on Bing. Pages that aren't in Google's index can't reach AI Overviews or AI Mode; pages that aren't in Bing's can't reach Copilot.

The OpenGEO skill runs all four automatically (`site_check.py`), per crawler, and tells you which engines are affected.

## What breaks it

| Break | Who it hits | Fix |
|---|---|---|
| A search or user crawler disallowed in robots.txt | that engine | allow it; keep training crawlers blocked if that's your choice |
| A CDN rule blocking or challenging bots | often several engines at once | allow verified AI crawlers in the CDN's bot settings |
| Pages rendered only in the browser | most AI crawlers | render on the server, or generate static pages, for every page a buyer might ask about |
| `noindex` on key pages | search-based engines | remove it where the page should be found |
| A canonical pointing to the wrong URL | search-based engines | point it to the page itself |
| Cited pages now returning 404 | every engine that still cites them | redirect each to the closest live page |

## Good to have, not decisive

- **A sitemap with true dates,** submitted to Google Search Console and Bing Webmaster Tools. Fake dates (every page "updated today") teach engines to ignore them.
- **IndexNow,** to get new and changed pages into Bing quickly.
- **llms.txt,** a short Markdown map of the site for agents. Useful, cheap, but it doesn't make anyone recommend you.

## How you know it worked

Server logs show the crawlers coming back to the pages you opened up, within days. The next audit shows the engine's answers starting to cite or name the brand where they couldn't before.
