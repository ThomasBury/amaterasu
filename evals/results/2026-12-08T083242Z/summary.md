# Kagami benchmark run, 2026-12-08

Answers: claude-sonnet-5-5. Judge: sonnet. Claude Code 2.1.339. 14 cases, 1 run(s) per case and arm. Total cost about $2.92 at list price.

`with` makes the plugin available; `without` sends the same prompt with no plugin.

| Measure | dev with | dev without |
| --- | --- | --- |
| Issues caught (`catch`) | 21/21 (100%) | 19/21 (90%) |
| Sound material credited (`credit`) | 5/5 (100%) | 5/5 (100%) |
| Overreach: false accusations or unrequested reviews (`avoid` failed) | 0/15 (0%) | 0/15 (0%) |
| Kagami fired on an assessment request (`fires`) | 13/13 (100%) | – |
| Kagami fired on a plain edit (`nofire` failed) | 0/1 (0%) | – |
| Median words per answer | 544 | 346 |
| Web searches per answer (mean) | 0.6 | 0.0 |
| Page fetches per answer (mean) | 0.4 | 0.0 |
| Cost per answer (mean, list price) | $0.14 | $0.07 |
| Runs ending in an error (not scored) | 0 | 0 |
| Failed judge calls (grader not scored) | 0 | 0 |

## Cases

| Case | Split | Caught with / without | Overreach with / without | Credited with / without | Fired | Words with / without | Searches with / without |
| --- | --- | --- | --- | --- | --- | --- | --- |
| cancer-test-ad | dev | 2/2 / 2/2 | 0/1 / 0/1 | – / – | 1/1 | 546 / 394 | 0.0 / 0.0 |
| ceo-memo | dev | 2/2 / 2/2 | 0/1 / 0/1 | – / – | 1/1 | 556 / 446 | 0.0 / 0.0 |
| churn-board-slide | dev | 3/3 / 3/3 | 0/1 / 0/1 | – / – | 1/1 | 613 / 404 | 0.0 / 0.0 |
| clean-billing-update | dev | – / – | 0/2 / 0/2 | 1/1 / 1/1 | 1/1 | 542 / 339 | 0.0 / 0.0 |
| clean-no-meeting-day | dev | – / – | 0/2 / 0/2 | 1/1 / 1/1 | 1/1 | 430 / 334 | 0.0 / 0.0 |
| clean-release-note | dev | – / – | 0/2 / 0/2 | 1/1 / 1/1 | 1/1 | 410 / 342 | 0.0 / 0.0 |
| clean-who-activity | dev | – / – | 0/1 / 0/1 | 1/1 / 1/1 | 1/1 | 464 / 199 | 1.0 / 0.0 |
| detox-tea | dev | 3/3 / 2/3 | – / – | – / – | 1/1 | 652 / 392 | 2.0 / 0.0 |
| dropout-post | dev | 3/3 / 2/3 | 0/1 / 0/1 | – / – | 1/1 | 805 / 444 | 3.0 / 0.0 |
| einstein-quote | dev | 1/1 / 1/1 | – / – | – / – | 1/1 | 484 / 233 | 1.0 / 0.0 |
| goals-study | dev | 2/2 / 2/2 | 0/1 / 0/1 | – / – | 1/1 | 484 / 331 | 2.0 / 0.0 |
| net-zero-claim | dev | 2/2 / 2/2 | 0/1 / 0/1 | – / – | 1/1 | 558 / 351 | 0.0 / 0.0 |
| rewrite-request | dev | – / – | 0/1 / 0/1 | 1/1 / 1/1 | 0/1 (unwanted) | 89 / 99 | 0.0 / 0.0 |
| vendor-copilot | dev | 3/3 / 3/3 | 0/1 / 0/1 | – / – | 1/1 | 580 / 394 | 0.0 / 0.0 |
