# The one-hour check

No skill, no tools: a browser and an hour, one link of the chain at a time. It won't give you numbers, but it will tell you roughly where your chain breaks.

## Link 1, Read (10 minutes)

1. **robots.txt.** Open `yoursite.com/robots.txt`. Any `Disallow: /` under `OAI-SearchBot`, `ChatGPT-User`, `PerplexityBot`, `Claude-SearchBot`, `Claude-User`, `Googlebot`, `Bingbot`, or under `*`, takes the brand out of that engine's answers.
2. **The CDN.** Behind Cloudflare or another CDN, check that "block AI bots" or a bot challenge isn't on.
3. **Without JavaScript.** Disable JavaScript in your browser's developer tools, reload the homepage and the pricing page. Roughly what you see is what most AI crawlers read.

## Link 2, Found (15 minutes)

4. **Three buyer questions,** without your name, in a customer's words ("where can I buy good coffee beans online for my espresso machine"), in ChatGPT, Gemini and Perplexity, each in a temporary or private chat. Note who is named.
5. **The engine's searches.** For the same questions, search the short version on Google and Bing ("best coffee beans espresso machine online 2026"). Is your site in the first ten results? Are you on the lists that are?
6. **Indexed?** Search `site:yoursite.com` on Google and on Bing. Missing key pages can't feed AI Overviews, AI Mode or Copilot.

## Link 3, Cited (10 minutes)

7. **Open the sources** of the answers that didn't name you. Note the lists, forums, videos and review sites, and whether they name you.
8. **Compare one page.** Put your best page for one lost question next to the page the engine cited. Which answers the question more directly, with more facts?

## Link 4, Lifted (10 minutes)

9. **The first two sentences** of that page: do they answer the question, with your brand's name in them?
10. **Prices as text** on the pricing page, not only in images or sliders.

## Link 5, Recommended (15 minutes)

11. **"What is <brand>?" and "how much does <brand> cost?"** in each engine. Is it right? Wrong answers usually come from an old page or a third-party profile: open the links it cites.
12. **"Alternatives to <your main competitor>".** Are you in the list? If you're named but not picked, note the reason given.
13. **Your profiles** on the two or three review or directory sites of your category: same description as the site? Current?

## Before you close the tab

14. **"How did you hear about us?"** Add "ChatGPT or another AI assistant" as an option.
15. **Write it down:** the questions, who was named, where it seemed to break. That's your baseline for next month.

For the full version, with 30 questions, six engines, Claude's search trail and a diagnosis per answer, run the OpenGEO skill.
