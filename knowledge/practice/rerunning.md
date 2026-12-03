# Rerunning

One audit is a picture. Its value comes from the second one: the same questions, asked the same way, after the fixes shipped.

## When and how

- **When:** 2 to 4 weeks after the first fixes ship for searched answers; again after 2 to 3 months for slower changes.
- **How:** collect into a dated folder (`geo/answers-2027-01-15/`), score it, fill in the same hand fields, then `compare_runs.py geo`.
- **What stays fixed:** the questions, the engines, private or temporary chats, the country, the number of samples. New questions go in a separate set; don't mix them into the comparison.

## Keep a log of what shipped

`geo/fixes/shipped.md`, one line per change with its date, its link and its URL. Without it, nobody can tell which change came before which result, and the engines' own updates get mistaken for your wins.

## Watch the chain move

Being recommended is the last thing to change. The links before it move first, and they tell you whether you're on the right track:

- **Breaks move later.** Answers that broke at `found` now break at `cited` or `lifted`: the engines see the brand now, and the next fix is a better page, not more outreach. `compare_runs.py` shows the breaks before and after.
- **The trail.** In Claude's search trail, the brand's domain or pages naming it start appearing in the results.
- **Citation share.** The brand's domain, or pages that name it, gain share among the citations, per engine.
- **Other brands.** If every brand's numbers moved, the engine changed, not you.
- **Business numbers.** AI-referred visits, "how did you hear about us" answers, signups or sales from AI (see `skills/opengeo/references/measure.md`).

## When doing it by hand stops making sense

Rerunning by hand is fine every few weeks for a few dozen questions. Brands that need hundreds of questions, every engine, every day, and months of history use a tracking tool for the collection, and keep the method here for the decisions.
