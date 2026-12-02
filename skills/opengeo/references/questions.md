# The questions

The questions decide what the whole audit measures. A score built on the wrong questions is precise and useless. The two classic mistakes: testing keywords the brand already ranks for on Google, and testing questions that contain the brand's name.

## Where to find how buyers really ask

Collect real phrasing before writing anything, in this order:

1. **The user's own material**, if they can paste some: sales call notes, contact and demo forms, support tickets, "how did you hear about us" answers, chat logs, reviews they received.
2. **Forums and communities** where people ask for a recommendation: search `site:reddit.com <category> recommend`, the forums of the market's country and language, Quora, specialist communities. Open 3 to 5 threads and copy how the question is phrased.
3. **Review sites and marketplaces:** what reviewers say they were trying to solve before they bought.
4. **"People also ask" style questions** returned by your web search for the category.
5. **Competitors' comparison, "alternatives" and FAQ pages:** the questions they are trying to win.

## Category words and buyer words

Write the core questions twice:

- **Category words:** how someone who already knows the category asks. "best GEO software for agencies".
- **Buyer words:** how someone with the problem asks, with the category's jargon banned. "my competitors show up when people ask chatgpt and we don't, what do I do".

Brands that win on category words often disappear on buyer words, because the buyer doesn't know the category's name yet. That gap is often the most useful finding of the audit. Aim for half the discovery questions in buyer words.

## The mix (30 discovery questions)

| Type | Count | What it covers | Example (invented coffee roaster) |
|---|---|---|---|
| `best` | 6 | best / top / recommended, 3 in category words and 3 in buyer words | "best specialty coffee subscription in France" / "where to buy good coffee beans online for my espresso machine" |
| `persona` | 5 | a buyer profile, size, budget, country, city or use case | "coffee beans for a small office of 15 people" |
| `alternatives` | 4 | alternatives to a competitor | "alternatives to Café Brasero" |
| `vs` | 3 | competitor vs competitor (never the brand) | "Café Brasero or Maison Torréfia for filter coffee" |
| `price` | 4 | cheapest, worth it, under a budget | "good coffee beans under 15 euros per kilo" |
| `howto` | 5 | a problem or task where the brand is one possible answer | "how to choose coffee beans for a moka pot" |
| `local` | 3 | near me, in a city, open now (only for `local`, or services sold in one area; otherwise give these 3 to `persona`) | "coffee roaster in Lyon that sells beans" |

For another total, keep the proportions, with at least one of each type and at least 2 questions in category words.

By business type:

- `ecommerce`: include product questions with a budget or a constraint ("waterproof hiking boots for wide feet under 150 euros"). That is where AI shopping answers list products.
- `local`: include the city, the neighbourhood, "near me", opening hours, booking.
- `saas` and `services`: include team size, the stack or tools they already use, compliance or country constraints.
- `devtool`: include 3 tasks a developer would give a coding agent ("add login with SSO to a new Next.js app"), never "this app" or "my project".

## Writing rules

- Never name the brand in a discovery question. "Is Nordlys good?" only measures whether AI knows the name.
- Write like people type: short, lowercase is fine, with real context ("we're 12 people on google workspace").
- One question per line, one need per question.
- Use the language of the market, the way locals say it. A French buyer doesn't type a translated English query.
- Don't write questions nobody types: "top 10 enterprise-grade solutions for 2026".

## The file

Write `geo/questions.md` as a table. The scripts read it, so keep the columns:

```markdown
| id | question | type | words |
|---|---|---|---|
| q01 | best specialty coffee subscription in France | best | category |
| q02 | where to buy good coffee beans online for my espresso machine | best | buyer |
| q03 | alternatives to Café Brasero | alternatives | buyer |
| b01 | what is Nordlys | branded | buyer |
```

- `id`: `q01` to `q30` for discovery, `b01` to `b05` for branded.
- `type`: `best`, `persona`, `alternatives`, `vs`, `price`, `howto`, `local`, or `branded`.
- `words`: `category` or `buyer`.

Mark the 10 questions closest to buying (`alternatives`, `vs`, `price`, then `best`) by adding `*` after their id (`q03*`). They get 3 samples per engine in Step 2.

## Branded questions (diagnostic only)

Five questions, `b01` to `b05`, never counted in the visibility score. They only feed the accuracy check (Step 4):

- "what is <brand>"
- "how much does <brand> cost" (or "what are <brand>'s prices / opening hours / delivery areas")
- "does <brand> <do a thing it really does>"
- "<brand> or <main competitor>"
- "is <brand> good for <its main use case>"

## Before you collect

Show the table to the user. Ask them to delete what their buyers would never ask and add what they hear every week. Five minutes here saves the whole audit.
