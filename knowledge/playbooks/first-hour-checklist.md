# The first hour: 15 checks, no tools

If you only have an hour, do these, in this order. Each needs a browser and nothing else.

## Can AI read you? (15 minutes)

1. **robots.txt.** Open `yoursite.com/robots.txt`. Look for `Disallow: /` under `OAI-SearchBot`, `ChatGPT-User`, `PerplexityBot`, `Claude-SearchBot`, `Claude-User`, `Googlebot`, `Bingbot`, or under `*`. Any of those blocks that engine from citing you.
2. **CDN bot settings.** If the site is behind Cloudflare or another CDN, check whether "block AI bots" or a bot challenge is on. It can block crawlers that robots.txt allows.
3. **Your page without JavaScript.** In Chrome, open the developer tools, disable JavaScript, reload your homepage and pricing page. What you see is roughly what most AI crawlers read.
4. **Indexed?** Search `site:yoursite.com` on Google and on Bing. Missing key pages can't feed AI Overviews, AI Mode or Copilot.

## Do they say the right things about you? (20 minutes)

5. **Ask "what is <brand>?"** in ChatGPT, Gemini and Perplexity, each in a temporary or private chat. Is it you? Is it right?
6. **Ask your price.** "How much does <brand> cost?" Compare with your pricing page. Wrong answers usually come from an old page or a third-party page: open the links it cites.
7. **Your one sentence.** Read your homepage title, meta description and about page. Do they say what you are, for whom and where, in one plain sentence? Do they say the same thing?

## Are you picked? (20 minutes)

8. **Ask three buyer questions** without your name, in the words a customer would use ("where can I buy good coffee beans online for my espresso machine"). Are you named? Who is?
9. **Ask "alternatives to <your main competitor>".** Are you in the list?
10. **Open the sources.** For the answers that didn't name you, open the cited links. Note the lists, forums and review sites that name your competitors.

## Quick wins (5 minutes each)

11. **Prices as text** on the pricing page, not only in images or sliders.
12. **One page answers one question:** pick the buyer question you lost that's closest to buying, and check you have a page that answers it in its first two sentences.
13. **Profiles:** your description on the two or three review or directory sites your category uses. Same sentence as the site? Current?
14. **"How did you hear about us?"** Add "ChatGPT or another AI assistant" as an option.
15. **Write it down:** the questions you asked and who was named. That's your baseline for next month.

For the full version, with 30 questions, six engines and a scored report, run the OpenGEO skill.
