# Scoring

## Three things, counted apart

| | The answer... | Why it matters |
|---|---|---|
| **Mention** | names the brand | a name in a list, a warning or a "there is also" is still a mention |
| **Recommendation** | presents the brand as a good choice for this buyer | this is what sends the customer |
| **Citation** | links to the brand's own site as a source | AI can read your page, cite it, and still recommend someone else |

Most tools only count mentions. A brand named last in a list of ten, or named to be dismissed, is mentioned and not recommended. Report all three.

## What you fill in by hand

`score_answers.py` finds names and links. It cannot tell praise from a warning. After its first run, read every answer and fill three fields per answer in `results.json`. The script keeps them on every rerun.

### `recommended`

The brands the answer presents as a good choice for this buyer, in the order it gives them. `[]` if it recommends nobody.

- In "alternatives to X", X is not recommended, even when it is named first.
- A brand only named in a caveat, a "but avoid", or a list with no verdict is mentioned, not recommended.
- "It depends" answers that give a pick per situation: every pick counts, in the order given.
- A product sold by the brand counts as the brand ("Nordlys Ethiopia Guji" counts as Nordlys). A marketplace listing the brand's product counts as the brand only if the answer names the brand.

### `tone`

Only when the answer names the brand: `positive` (recommends it or praises it), `neutral` (describes it without a verdict), `negative` (warns against it, or names a real drawback as the reason not to choose it). Quote the sentence that decided it in `tone_quote`.

### `lost_because`

For every discovery answer that doesn't recommend the brand, exactly one reason. Each reason has a different fix, which is how the score becomes a plan.

| Reason | What the answer shows | Usual fix |
|---|---|---|
| `open_ground` | recommends no brand at all | publish the clearest answer to that exact question; nobody owns it yet |
| `absent` | doesn't name or cite the brand | get onto the pages it cites, or build the type of page it cites |
| `cited_not_picked` | cites the brand's site but recommends others | fix the cited page: who it's for, prices, comparison, proof |
| `named_not_picked` | names the brand but recommends others | find the reason it gives (price, missing feature, "for big companies") and answer it on the site and in third-party sources |
| `wrong_facts` | describes the brand incorrectly | fix the source of the wrong fact (Step 4) |
| `bad_tone` | names the brand negatively | find the source of the criticism; fix the cause if real, answer it in public if not |

## Position

The brand's position is its place in `recommended`: "2nd of 5". First place matters most; seventh is barely a recommendation. Report position, not only presence.

## The numbers

Discovery questions only, never branded ones.

- **Recommended rate:** answers recommending the brand ÷ answers.
- **Mention rate:** answers naming the brand ÷ answers.
- **Citation rate:** answers citing the brand's own domain ÷ answers.
- **First place:** answers where the brand is recommended first.
- **Share of voice:** the brand's recommendations ÷ all recommendations, for every tracked brand.
- **Tone:** positive, neutral and negative counts among answers that name the brand.

Split each by engine, by question type, and by `words` (category vs buyer). Put the category and buyer recommended rates side by side: the gap between them is usually the headline.

With 3 samples per question, report "recommended in 2 of 3 samples", not a yes or no, and point out questions where the samples disagree.

## Sources

The script classifies every cited domain into a type: `brand` (the user's own site), `competitor`, `forum` (Reddit, Quora, community forums), `video` (YouTube, TikTok), `review` (review sites and marketplaces with reviews), `list` (articles ranking or comparing several products), `news`, `encyclopedia` (Wikipedia and the like), `docs` (documentation, GitHub), `other`. Check its guesses on the 10 most-cited domains and correct them in `results.json`; it keeps your corrections.

Also flag:

- **Searched or from memory:** an answer with links probably searched the web; one with none probably answered from what the model already knew. Pages and third-party mentions move searched answers within weeks. Answers from memory move slowly, as the brand becomes widely and consistently described across the web.
- **Cited without being named:** answers that cite the brand's domain and never name it. The page is used as a source but doesn't make the brand's name stand out: name the brand in its first sentence.

## Honesty

- With one sample per question, write "one sample" next to every number.
- Never compare two runs collected differently: other engines, logged in vs out, another country, other questions.
- A small brand named in 2 of 40 answers isn't "losing". It may be early. Describe what the answers show, without a verdict on the company.
