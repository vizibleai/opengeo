# Measuring without fooling yourself

AI answers are noisy. The same question asked twice, minutes apart, can name different brands. Most wrong conclusions in GEO come from treating one answer as a fact.

## Sources of noise

- **Sampling.** Assistants don't give the same answer twice. Ask the questions closest to buying three times each, in fresh chats, and report "named in 2 of 3".
- **Personalisation.** Logged-in assistants use history and memory. A founder asking about their own category gets an answer shaped by everything they asked before. Use temporary or private chats.
- **Location and language.** Answers change with the country and the language of the question. Collect from the market's country, in its language.
- **App vs API.** Tools built on API calls get answers that can differ from what people see in the apps (other settings, often no web search). OpenGEO collects from the consumer apps for that reason.
- **Time.** Engines update models and search systems often. A change between two runs can come from the engine, not from your work.

## Rules that keep numbers honest

1. **Same questions, same engines, same way of asking** between runs, or don't compare.
2. **Say how many answers every number rests on.** "Recommended in 3 of 30 answers, one sample each, Claude and ChatGPT, 2 December 2026."
3. **Separate mentions, recommendations and citations.** A brand named in a "brands to avoid" line is mentioned, not winning.
4. **Keep questions with the brand's name out of the score.** They measure whether the engine knows you, not whether it picks you.
5. **Don't read small differences.** With 30 answers, 3 vs 4 recommendations is noise. A move from 2 to 12, holding across engines, is a result.
6. **Look at the answers, not only the totals.** One tidy chart can hide that every win comes from one engine or one question type.

## Common false conclusions

| Conclusion | Why it's wrong | What to check |
|---|---|---|
| "We're invisible on AI" | measured on keywords or branded questions only | buyer-words questions, without the brand's name |
| "llms.txt got us cited" | correlation with other changes, or noise | rerun the same questions; look at which pages are cited |
| "AI hates us" | one negative answer | how many answers, which source the criticism comes from |
| "We won ChatGPT" | logged-in test by the founder | temporary chat, several samples, another person |
| "Visibility dropped after our redesign" | engine update in the same week | other brands' numbers moved too? |

## What a good audit says about itself

At the top: brand, market, language, engines, number of questions, samples per question, date. At the bottom: what it didn't measure (engines skipped, countries, the questions buyers might ask that weren't in the set). A reader should be able to rerun it the same way.
