# Building the question set

Every number in the audit is a share of these questions, so they have to be the ones real buyers put to an assistant. Two errors make a set useless: reusing the keywords the brand already tracks for Google, and slipping the brand's name into the questions.

## Where real wording comes from

Gather phrasing before writing, starting with the closest to real buyers:

1. **What the user can paste:** notes from sales calls, contact and demo forms, support tickets, "how did you hear about us" answers, chat transcripts, reviews.
2. **Threads where people ask each other for a pick:** the category on Reddit and on the market's own forums and communities. Read a few threads and keep the first message's wording, typos and context included.
3. **Reviews on marketplaces and review sites:** what the reviewer was trying to solve before buying.
4. **The related questions** your web search shows for the category.
5. **Competitors' FAQ, comparison and alternatives pages:** the questions they are trying to own.

## Two vocabularies, two sets of searches

Buyers who know the category use its name ("GEO software for agencies"). Buyers who only know their problem describe it ("our competitors come up in chatgpt and we don't, what can we do"). For an engine these are different questions: it turns each into different web searches, which land on different pages. The trail shows it: the category's name tends to lead to "best X" lists, the problem to guides, forums and how-to pages.

Tag each question `category` or `buyer` in the `words` column, and keep about half in each. Write the buyer ones with the category's jargon banned.

## The mix for 30 discovery questions

| Type | Count | What it asks | Example (invented roaster) |
|---|---|---|---|
| `best` | 6 | the best, top or recommended option, 3 in each vocabulary | "best specialty coffee subscription in France" / "where to buy good coffee beans online for my espresso machine" |
| `persona` | 5 | a profile, size, budget, place or use | "coffee beans for an office of 15 people" |
| `alternatives` | 4 | options other than a named competitor | "alternatives to Café Brasero" |
| `vs` | 3 | two competitors against each other (never the brand) | "Café Brasero or Maison Torréfia for filter coffee" |
| `price` | 4 | cheapest, worth the price, within a budget | "good coffee beans under 15 euros a kilo" |
| `howto` | 5 | a task or problem the brand is one answer to | "how to choose coffee beans for a moka pot" |
| `local` | 3 | a city, a district, near me, open now: only for `local` and services sold in one area, otherwise 3 more `persona` | "coffee roaster in Lyon that sells beans" |

For a different total, keep the proportions, at least one of each type, and at least 2 questions in the category's words.

What to add by business type:

- `ecommerce`: products with a budget or a constraint ("waterproof hiking boots for wide feet under 150 euros"), the questions that trigger shopping answers.
- `local`: the city, districts, "near me", opening hours, booking, emergencies.
- `saas` and `services`: team size, the tools already in place, compliance and data location.
- `devtool`: 3 tasks a developer would hand to a coding agent ("add SSO login to a new Next.js app"), without "this project" or "my app".

## How to write them

- Never the brand's name in a discovery question. "Is Nordlys any good?" only checks that the engine has heard of it.
- As people type: short, informal, with the real context ("we're 12 on google workspace").
- One need per question.
- In the market's language, as locals say it, not translated from English.
- Nothing nobody would type ("top 10 enterprise-grade solutions for 2026").

## The file

`geo/questions.md`, as a table the scripts read. Keep the four columns:

```markdown
| id | question | type | words |
|---|---|---|---|
| q01* | best specialty coffee subscription in France | best | category |
| q02 | where to buy good coffee beans online for my espresso machine | best | buyer |
| q03* | alternatives to Café Brasero | alternatives | buyer |
| b01 | what is Nordlys | branded | buyer |
```

- `id`: `q01` to `q30` for discovery, `b01` to `b05` for branded.
- `type`: `best`, `persona`, `alternatives`, `vs`, `price`, `howto`, `local` or `branded`.
- `words`: `category` or `buyer`.
- A `*` after the id marks a money question: one where the buyer is about to choose. Mark up to 10, `alternatives`, `vs` and `price` first, then `best`. They get 3 samples each, because a single answer to the questions that matter most isn't enough.

## The five branded questions

Kept out of every rate; they feed the facts check of link 5:

- "what is <brand>"
- "how much does <brand> cost" (or its prices, opening hours, delivery areas)
- "does <brand> <something it really does>"
- "<brand> or <main competitor>"
- "is <brand> a good choice for <its main use>"

## Before collecting

Show the table. Ask the user to strike what their buyers would never ask and add what they hear every week. It takes five minutes and decides what the whole audit is worth.
