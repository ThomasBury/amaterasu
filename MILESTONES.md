# Make Amaterasu useful from the first review

Kagami is the main experience: supply a URL or text and receive a concise, fair
assessment of empty language, unsupported claims, misleading reasoning, and
promises. Keep all four skill names; Kotoba, Kakehashi, and Mamoru are optional
companions. Useful findings, traceable evidence, honest access limits, and user
feedback guide further work.

Implement one independently reviewable phase per session. Preserve branding,
dependencies, and tests. Dated verification records for Phases 1–6, the retired
study plans, and the 90 synthetic pilot cases are in the git history at commit
`5686069`. Publishing and personal host configuration changes
are outside this work.

## Completed

- **Phase 1 — Everyday workflow (2026-11-04).** Kagami accepts URLs, pasted
  posts, articles, and papers; retrieves supplied material before searching;
  reports complete, partial, or unavailable access; researches up to three
  claims with two searches each; checks promises without invoking Mamoru; and
  answers with a short verdict and up to five findings.
- **Phase 2 — Shorter instructions (2026-11-04).** Every skill embeds a compact
  shared core, kept identical by a repository check.
- **Phase 3 — Installation and first use (2026-11-05).** The README leads with
  purpose, an example, installation, and a first review, with plugin routes for
  Claude Code and Codex and skill routes for OpenCode and Pi.
- **Phase 4 — Optional coverage comparison (2026-11-17).** Supplied sources come
  first; requested discovery fits within the six-search budget; findings end
  with Overlap, Added, and Unchecked.
- **Phase 5 — Search allocation and chronology (2026-11-17).** Discovery slots
  are reserved, reused, and released; overlap wording respects source dates.
- **Phase 6 — Automated checks and installation (2026-11-18).** One fail-fast
  command runs in CI; fixtures are pinned to LF; installation and updates were
  tested on the hosts available.

## Phase 7 — Benchmark Kagami against a naive prompt

Completed 2026-12-08. This replaces the blinded eight-pair review and the
effectiveness and consolidation plans. The blinded review never received
judgments, so no result is claimed from it.

- [x] Put the benchmark in `evals/`, runnable with one command, with clean
  controls and held-back cases frozen by hash.
- [x] Compare Kagami with the same natural request made without the plugin:
  issues caught, sound material credited, overreach, firing, tool use, length,
  and cost.
- [x] Make Kagami fire on casual assessment requests but not on edits or
  translations, and tell it when to search, open sources, and calculate within
  its privacy boundary.
- [x] Cut the evaluation documents to one README plus results.

On the eight held-back cases, Kagami caught as many issues as the plain request
(24 of 28 each), with no false accusations in either arm. It was used on 12 of
14 assessment requests and checked public claims on the web, but its answers
were about half again as long and cost about twice as much. See the
[results](evals/README.md#results).

## Phase 8 — Plain reading and corporate-language pairs

Started 2026-12-09.

- [x] Move `layoff-email` (missed "What does it actually mean?") into `dev/`
  and freeze two new held-back cases, `reorg-memo` and `clean-spend-freeze`,
  before changing Kagami. The skill author wrote them.
- [x] Add a dev pair modeled on Littrell (2026): generated-style empty statements
  (`generated-vision-post`) and concrete corporate speech (`clean-coo-townhall`).
- [x] Kagami fires on requests about what corporate wording means and leads with
  a plain reading: euphemisms restated only when context fixes their meaning,
  empty wording marked with what it leaves unsaid.
- [ ] Run `sh evals/run.sh --tag dev`, then the held-back cases separately, and
  update the results.

## Next

- [ ] Decide whether Kagami's sourcing justifies longer and costlier answers, or
  simplify it under the decision rule in [docs/evidence.md](docs/evidence.md).
- [ ] Before changing Kagami for the remaining held-back misses (relative
  risk), move those cases into `evals/dev/` and freeze a new held-back set,
  ideally written by someone other than the skill author.
- [ ] Rerun with a second answer model and judge.

## Verification and limits

For every change, run `sh eval/check.sh`. When Kagami's instructions change,
also run `sh evals/run.sh --tag dev`; keep the held-back cases for a final check.

Amaterasu remains experimental. Results depend on the host model and source
access, and the benchmark covers Claude Code only.
