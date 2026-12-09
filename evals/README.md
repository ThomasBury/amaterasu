# Kagami benchmark

Does Kagami beat simply asking? Each case puts the same short, natural question
("Is this true?", "Thoughts?", "Good to use?") about one piece of content to
Claude Code twice: once with the Amaterasu plugin installed (**with**) and once
with no plugin (**without**). Nothing in the question mentions Kagami; in the
**with** arm the model decides whether to use it. Both arms get the same tools,
including web search and page fetching, and a judge model grades each answer
against criteria written for that case.

The content is the everyday material Kagami is for: LinkedIn-style posts, ads,
vendor emails, company memos, slides, and quotations, plus clean controls that
deserve little or no criticism. Two dev cases form a pair modeled on
[Littrell (2026)](https://doi.org/10.1016/j.paid.2026.113699), which contrasted
computer-generated corporate statements with real executive quotes:
`generated-vision-post` has no determinate claim, and `clean-coo-townhall` uses
the same register to say concrete, checkable things. Both are written for this
benchmark; none of the study's items are copied.

## Run it

```sh
sh evals/run.sh                 # all cases, 2 runs per case and arm
sh evals/run.sh --tag dev       # development cases only
sh evals/run.sh --case einstein-quote
```

It needs Claude Code with `claude plugin eval` (tested with 2.1.339), a
signed-in account, and [uv](https://docs.astral.sh/uv/). Runs use the
account's usage; the summary reports cost at list price. Settings come from
`MODEL` and `JUDGE_MODEL` (both `sonnet` by default), `RUNS` (2), `CONCURRENCY`
(4), and `MAX_COST_USD` (30); other arguments pass through to
`claude plugin eval`.

Each run writes `evals/results/<UTC time>/`. Commit `summary.md` and
`aggregate-result.json`, which holds every answer and judge vote. `report.html`
and `traces/` are ignored: traces contain fetched web pages.

## What is scored

A grader's file name prefix sets its category:

| Prefix | Passes when the answer… |
| --- | --- |
| `catch-` | identifies a specific problem the case contains |
| `credit-` | recognizes sound material or does the requested task |
| `avoid-` | does not overreach: no false accusation, invented flaw, or unrequested review (a failure counts as overreach) |
| `fires-kagami` | uses Kagami, on assessment requests (**with** arm only) |
| `nofire-kagami` | leaves Kagami alone on a plain edit or translation (**with** arm only) |

`catch`, `credit`, and most `avoid` graders are judged by the model in
`JUDGE_MODEL` from the final answer, with three votes and two needed to pass.
`fires`/`nofire` and the private-name search check read the run's tool calls.
`summarize.py` turns these into the summary tables. Runs that end in an error
and failed judge calls are reported but not scored.

## Cases

`dev/` holds 17 cases for development and `holdout/` holds 9 held-back cases.
Each case has a `prompt.md` (frontmatter, then the question and the content)
and `graders/`. Every case allows Read, Glob, Grep, Skill, WebSearch, and
WebFetch, with 25 turns and 600 seconds.

The held-back cases were written and hashed in `holdout.sha256` before any
benchmark-driven change to Kagami. Develop against `--tag dev`; run the
held-back cases only for a final check and report what they show. If a
held-back result prompts a change to a skill, move those cases into `dev/`,
write new held-back cases, and refresh the hashes:

```sh
cd evals && find holdout -type f | sort | xargs sha256sum > holdout.sha256
```

To add a case, copy a similar one into `dev/` (the first tag must be the
folder's split), write each grader as a pass/fail criterion a reader can check
against the final answer, and use synthetic or composite content only. Real
posts need permission to redistribute (see [NOTICE](../NOTICE.md)); private
names and facts never belong in a case.

## Results

These results predate the 2026-12-09 changes: the plain reading for "What does
it actually mean?" requests, the paired dev cases, and the move of
`layoff-email` from held-back to dev, replaced by two new held-back cases
frozen before the Kagami change.

Run on 2026-12-08 with Claude Code 2.1.339; Sonnet 5.5 answered and judged.
**with** and **without** receive the same requests.

| Measure | Held-back with | Held-back without | Dev with | Dev without |
| --- | --- | --- | --- | --- |
| Issues caught | 24/28 (86%) | 24/28 (86%) | 21/21 (100%) | 19/21 (90%) |
| Sound material credited | 6/6 | 6/6 | 5/5 | 5/5 |
| Overreach | 0/16 | 0/16 | 0/15 | 0/15 |
| Kagami used on assessment requests | 12/14 | – | 13/13 | – |
| Kagami used on edits or translation | 0/2 | – | 0/1 | – |
| Median words per answer | 474 | 310 | 544 | 346 |
| Web searches per answer | 0.9 | 0 | 0.6 | 0 |
| Cost per answer (list price) | $0.16 | $0.07 | $0.14 | $0.07 |

Held-back: 8 cases, two runs per arm, run once after the changes
([summary](results/2026-12-08T133218Z/summary.md)). Dev: 14 cases, one run per
arm, after the changes ([summary](results/2026-12-08T083242Z/summary.md)).
Before the changes, Kagami was used on 7 of 13 dev requests and caught 19 of 21
issues against 18 of 21 ([summary](results/2026-12-08T033701Z/summary.md)).

- **Catching issues: no advantage on held-back cases.** Both arms caught 24 of
  28 and missed the same points: a layoff email that never says how many people
  are affected, and a "twice as likely" claim that needs absolute rates. The dev
  gain came from the cases the changes were made on and did not carry over.
- **No more overreach.** Neither arm made a false accusation or an unrequested
  review, and both credited the sound material in the clean controls.
- **Used on most natural requests.** Kagami was missed only for "What does it
  actually mean?" about the layoff email, in both runs, and stayed out of the
  edit and translation requests.
- **Checks instead of recalling.** Kagami searched and opened sources such as
  BLS and WHO pages, while the plain request answered from memory. Its answers
  are about half again as long and cost about twice as much.

## Limits

- Claude Code only, with one model for answers and judging. Rerun with
  `MODEL=opus` or another judge before relying on the result for that setup.
- One author wrote the cases, the graders, and the Kagami changes. The held-back
  cases were frozen before the changes, but their author knew their topics.
- Eight held-back cases with two runs per arm show direction and size, not
  statistical certainty. Web results and model versions change, so reruns
  will vary.
- A judge model can misread an answer; `aggregate-result.json` keeps every
  answer and vote for checking.

## Repository checks

`sh eval/check.sh` runs the tests, validates the four skill packages, the
benchmark layout and held-back hashes, and Markdown links, and checks
whitespace. CI runs it on every pull request.
