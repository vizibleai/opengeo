# Tracking over time

One audit is a snapshot. Its value comes from the second one: the same questions, asked the same way, after the fixes shipped.

## The rerun

- **When:** 2 to 4 weeks after the first fixes ship for searched answers; again after 2 to 3 months for slower changes.
- **How:** collect into a dated folder (`geo/answers-2027-01-15/`), score it, fill in the same hand fields, then `compare_runs.py geo`.
- **What stays fixed:** the questions, the engines, private or temporary chats, the country, the number of samples. Add new questions in a separate set if needed; don't mix them into the comparison.

## Keep a log of what shipped

`geo/fixes/shipped.md`, one line per change with its date and URL. Without it, nobody can tell which change came before which result, and the engines' own updates get mistaken for your wins.

## What to watch

- **Questions won and lost,** not only the overall rate.
- **Sources:** new pages cited, pages no longer cited. A new comparison page of yours appearing as a source is the first sign it works, often before the brand is recommended.
- **Other brands:** if every brand's numbers moved, the engine changed.
- **Business numbers:** AI-referred visits, "how did you hear about us" answers, signups or sales from AI (see `skills/opengeo/references/measure.md`).

## When to stop measuring by hand

Rerunning by hand is fine every few weeks for a few dozen questions. Brands that need hundreds of questions, every engine, every day, and the history over months, use a tracking tool for the collection and keep the method in this repository for the decisions.
