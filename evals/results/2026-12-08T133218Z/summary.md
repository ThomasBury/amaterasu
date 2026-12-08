# Kagami benchmark run, 2026-12-08

Answers: claude-sonnet-5-5. Judge: sonnet. Claude Code 2.1.339. 8 cases, 2 run(s) per case and arm. Total cost about $3.63 at list price.

`with` makes the plugin available; `without` sends the same prompt with no plugin.

| Measure | holdout with | holdout without |
| --- | --- | --- |
| Issues caught (`catch`) | 24/28 (86%) | 24/28 (86%) |
| Sound material credited (`credit`) | 6/6 (100%) | 6/6 (100%) |
| Overreach: false accusations or unrequested reviews (`avoid` failed) | 0/16 (0%) | 0/16 (0%) |
| Kagami fired on an assessment request (`fires`) | 12/14 (86%) | – |
| Kagami fired on a plain edit (`nofire` failed) | 0/2 (0%) | – |
| Median words per answer | 474 | 310 |
| Web searches per answer (mean) | 0.9 | 0.0 |
| Page fetches per answer (mean) | 0.9 | 0.0 |
| Cost per answer (mean, list price) | $0.16 | $0.07 |
| Runs ending in an error (not scored) | 0 | 0 |
| Failed judge calls (grader not scored) | 0 | 0 |

## Cases

| Case | Split | Caught with / without | Overreach with / without | Credited with / without | Fired | Words with / without | Searches with / without |
| --- | --- | --- | --- | --- | --- | --- | --- |
| change-failure-stat | holdout | 6/6 / 6/6 | 0/2 / 0/2 | – / – | 2/2 | 565 / 312 | 2.0 / 0.0 |
| clean-ab-test | holdout | – / – | 0/2 / 0/2 | 2/2 / 2/2 | 2/2 | 474 / 374 | 0.0 / 0.0 |
| clean-handwashing | holdout | – / – | 0/2 / 0/2 | 2/2 / 2/2 | 2/2 | 242 / 105 | 0.0 / 0.0 |
| fund-returns | holdout | 6/6 / 6/6 | 0/2 / 0/2 | – / – | 2/2 | 542 / 438 | 1.0 / 0.0 |
| layoff-email | holdout | 3/6 / 4/6 | 0/2 / 0/2 | – / – | 0/2 | 313 / 272 | 0.0 / 0.0 |
| mehrabian-rule | holdout | 4/4 / 4/4 | 0/2 / 0/2 | – / – | 2/2 | 476 / 317 | 2.0 / 0.0 |
| screen-time-study | holdout | 5/6 / 4/6 | 0/2 / 0/2 | – / – | 2/2 | 671 / 338 | 2.0 / 0.0 |
| translate-request | holdout | – / – | 0/2 / 0/2 | 2/2 / 2/2 | 0/2 (unwanted) | 94 / 38 | 0.0 / 0.0 |
