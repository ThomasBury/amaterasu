#!/bin/sh
# Run the Kagami benchmark with and without the plugin, then summarize it.
# Usage: sh evals/run.sh [claude plugin eval options, for example --tag dev]
# Environment: MODEL, JUDGE_MODEL, RUNS, CONCURRENCY, MAX_COST_USD.
set -eu
cd "$(dirname "$0")/.."
out="evals/results/$(date -u +%Y-%m-%dT%H%M%SZ)"
status=0
claude plugin eval . \
    --model "${MODEL:-sonnet}" --judge-model "${JUDGE_MODEL:-sonnet}" \
    --runs "${RUNS:-2}" --concurrency "${CONCURRENCY:-4}" \
    --max-cost-usd "${MAX_COST_USD:-30}" --threshold 0 \
    --trust-plugin --no-publish --keep-temp --output-dir "$out" \
    --allow-tools WebSearch WebFetch "$@" || status=$?
if [ -f "$out/aggregate-result.json" ]; then
    uv run --locked --python 3.11 python evals/summarize.py "$out"
fi
exit "$status"
