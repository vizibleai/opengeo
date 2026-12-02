# Vizible AI audits itself

We ran OpenGEO on our own brand before publishing it. The result is a useful case because it's common: a technically clean site that AI assistants still don't recommend, and one methodological trap worth knowing about.

## The setup

- **Brand:** Vizible AI, a GEO SaaS, selling to marketing teams and agencies in France and Europe.
- **Questions:** 30 French buyer questions without the brand's name (8 in category words, 22 in buyer words), plus 5 with it.
- **Engine:** Claude (Claude Code with web search), from an empty folder, 3 samples for the 10 questions closest to buying: 50 scored answers.
- **Date:** 2 December 2026. One engine, one day, one country: read the numbers as a direction, not a market share.

## What we found

**Recommended in 0 of 50 answers, and not even named.** Peec AI, Otterly, Semrush, Ahrefs and SE Ranking shared the recommendations; HubSpot, AthenaHQ and Writesonic came up too, though we weren't tracking them. All 50 answers searched the web and cited sources; vizibleai.com was never one of them.

**The site wasn't the problem.** Every AI crawler could reach it, prices were readable as text, llms.txt and the Organization schema (with 8 `sameAs` links) were in place. Key pages scored 60 to 95 on the GEO page score. A site check alone would have said "all good".

**The sources were.** Most citations went to "best GEO tools" comparison articles. The four independent French ones cited most (in 26, 16, 15 and 9 answers) each listed 5 to 21 tools, including two French competitors, and never Vizible AI. A fifth listed us only in an appendix of 398 tools.

**What AI said when asked by name came from directories, and was wrong.** Asked whether Vizible AI suits agencies, Claude said there was no agency offer and no white label, and pointed to competitors. The site has three agency plans and white-label reports. Three answers said prices weren't public; they are. The only fully accurate answer was the one that read our own site.

## The trap: a Claude that knew who was asking

The first collection was contaminated. The Claude runs, although started from empty folders, inherited the session's skills, memory and email: six answers addressed the founder directly ("if you're Louis from Vizible AI…") and mentioned the brand only because of that. A stranger asking the same questions would never have seen it.

We threw those answers away and changed the collection script: each run now starts without skills, MCP servers, auto-memory or inherited session context, and a probe question ("do you know who I am?") runs first. If Claude names the brand before any question, collection stops. Anyone with Claude memory, personal instructions or skills that mention their company should expect the same bias in any self-test, in any tool.

## What we're fixing, in order

1. Correct the directory profiles that feed the wrong answers (agency offer, public pricing, plan details).
2. Ask the four most-cited French comparison articles to consider including us, starting with corrections and facts, not pitches.
3. Publish an honest French comparison of GEO tools, with a real HTML price table that names competitors fairly.
4. Write "alternatives to" pages for the competitors that win the questions closest to buying, and a page for agencies.
5. Turn blog articles into direct answers for the how-to questions where no tool is recommended.
6. Add the brand name to the homepage meta description; use real tables on the pricing and comparison pages.

We'll rerun the same questions, the same way, after these ship and publish what moved, including if nothing did.

## Takeaways for any brand

- A clean technical audit says nothing about whether AI recommends you. Measure the answers.
- In categories full of "best X" articles, the lists decide. Check which ones the engines read, and whether you're on them.
- Directory profiles are often what AI quotes about you. Keep them as current as your own site.
- Test as a stranger. Make sure the assistant you test with doesn't know who you are.
