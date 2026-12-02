# Measuring results

Mentions are a means. What the user wants is visits, leads and sales. Set up what follows, easiest first, and write the starting numbers in the report so the next run can compare.

## 1. Visits from AI assistants

Visits from AI assistants carry the assistant's site as referrer: `chatgpt.com`, `chat.openai.com`, `perplexity.ai`, `gemini.google.com`, `copilot.microsoft.com`, `claude.ai`, `chat.mistral.ai`. ChatGPT also adds `utm_source=chatgpt.com` to many links. Ask which analytics tool the user has and give the steps for that one:

- **Google Analytics 4:** Admin → Data display → Channel groups → create a group, add a channel "AI assistants" with the condition *Source matches regex* `chatgpt\.com|openai|perplexity|gemini\.google|copilot\.microsoft|claude\.ai|mistral\.ai`, and place it above "Referral".
- **PostHog:** a trend of `$pageview` broken down by `$referring_domain`, filtered on the same list, saved to a dashboard.
- **Matomo, Plausible, Fathom, Umami, Shopify, Webflow or the host's analytics:** filter the source or referrer by the same domains.

Menus move: if you can't check the tool's current interface, say so.

What this misses: many AI visits arrive with no referrer (links copied from an app), and clicks from AI Overviews and AI Mode arrive as ordinary Google search. Treat the count as a floor, and measure Google's AI surfaces through the answers themselves.

## 2. Pages AI crawlers read

Server logs show which pages AI engines fetch, before any visit happens. Where the user can export them, or see them in their host or CDN dashboard:

```bash
grep -Eio "OAI-SearchBot|ChatGPT-User|PerplexityBot|Perplexity-User|Claude-SearchBot|Claude-User|bingbot|Googlebot|MistralAI-User" access.log | sort | uniq -c | sort -rn
grep -Ei "ChatGPT-User|Perplexity-User|Claude-User|MistralAI-User" access.log | awk '{print $7}' | sort | uniq -c | sort -rn | head -30
```

The second command lists the pages that assistants opened because a person asked them something: those are the pages AI answers from right now. User agents can be faked; the vendors publish IP ranges to verify them.

## 3. Ask people

Add "ChatGPT or another AI assistant" to every "How did you hear about us?" field (signup, quote, booking, checkout), with a free-text box. Shops and local businesses can ask at the counter or on the phone. Self-reported sources catch the visits analytics miss.

## 4. Leads and sales

Connect the AI channel to the conversion the user already tracks: signup, quote request, booking, order. In GA4 mark that event as a key event and compare channels; in PostHog build a funnel from an AI-referred pageview to the conversion; in Shopify compare orders by referrer.

## 5. Softer signals

Searches for the brand's name (Search Console, Bing Webmaster Tools) and direct traffic tend to rise when AI names a brand more, but other things move them too. Use them as supporting evidence only.

## In the report

A short "Measurement" section: what is tracked now, where, and the last 30 days as the baseline (AI visits, AI-sourced leads or sales, "how did you hear" answers).
