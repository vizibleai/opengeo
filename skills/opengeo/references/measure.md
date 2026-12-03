# Measuring what the chain brings

The audit measures answers. The user cares about what those answers send: visits, leads, orders. Set up the three measures below with the user, write today's figures in the report as the starting point, and the rerun can show more than mentions.

## 1. Are the crawlers reading? (link 1, from the server)

Server logs show the engines at work before any visitor arrives: which pages their crawlers fetch, and which pages assistants open in the middle of an answer. If the user can export the logs, or see them in their host or CDN dashboard, count them per crawler, then list the pages opened for a person:

```bash
awk 'BEGIN{IGNORECASE=1} /OAI-SearchBot|ChatGPT-User|PerplexityBot|Perplexity-User|Claude-SearchBot|Claude-User|Googlebot|bingbot|MistralAI-User/ {match($0,/OAI-SearchBot|ChatGPT-User|PerplexityBot|Perplexity-User|Claude-SearchBot|Claude-User|Googlebot|bingbot|MistralAI-User/); n[substr($0,RSTART,RLENGTH)]++} END{for (c in n) print n[c], c}' access.log | sort -rn
awk 'BEGIN{IGNORECASE=1} /ChatGPT-User|Perplexity-User|Claude-User|MistralAI-User/ {n[$7]++} END{for (p in n) print n[p], p}' access.log | sort -rn | head -25
```

The second list is the pages assistants read for real people right now: the pages to keep accurate first. User agents can be faked; each vendor publishes the IP ranges of its crawlers to check them. A key page that no crawler fetches in a month can't be found, cited or lifted.

## 2. Visits from AI assistants

A click from an assistant usually carries its site as referrer: `chatgpt.com` (and the older `chat.openai.com`), `perplexity.ai`, `gemini.google.com`, `copilot.microsoft.com`, `claude.ai`, `chat.mistral.ai`. ChatGPT also adds `utm_source=chatgpt.com` to many links. Ask which analytics tool the user has and give the steps for that one only:

- **Google Analytics 4:** create a custom channel group (Admin, then Data display, then Channel groups) with a channel named "AI assistants", defined by source matching `chatgpt\.com|openai\.com|perplexity\.ai|gemini\.google\.com|copilot\.microsoft\.com|claude\.ai|mistral\.ai`, and move it above Referral so those visits aren't counted there.
- **PostHog:** an insight on pageviews, broken down by referring domain and filtered on the same domains, pinned to a dashboard.
- **Matomo, Plausible, Fathom, Umami, Shopify, Webflow or the host's own analytics:** a filter or segment on source or referrer with the same domains.

Interfaces change; if you can't see the tool's current menus, say so rather than guess.

The count is a floor. Links copied out of an app arrive with no referrer, and clicks from AI Overviews and AI Mode arrive as ordinary Google traffic. Google's AI surfaces are measured through the answers themselves.

## 3. Leads and sales

- **Ask.** Add "ChatGPT or another AI assistant" to every "how did you hear about us?" field (signup, quote, booking, checkout), with a free-text box. Shops and local businesses can ask at the counter or on the phone. It catches what analytics miss.
- **Connect the channel to the conversion** the user already counts: in GA4, compare channels on the key event (signup, quote request, booking, purchase); in PostHog, a funnel from an AI-referred pageview to that event; in Shopify, orders by referrer.
- **Softer signs.** Searches for the brand's name (Search Console, Bing Webmaster Tools) and direct visits tend to rise when engines name the brand more, but much else moves them. Supporting evidence only.

## In the report

A short "Measurement" part: what is tracked, where, and the last 30 days as the baseline (crawler visits to key pages, AI-referred visits, leads or sales from AI, "how did you hear" answers).
