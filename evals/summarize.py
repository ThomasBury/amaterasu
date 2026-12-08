"""Summarize a Kagami benchmark run per arm: catches, overreach, firing, and tools.

Usage: ``python evals/summarize.py evals/results/<run>``

Reads the ``aggregate-result.json`` written by ``claude plugin eval``, moves each
kept run trace into ``<run>/traces/`` (deleting that run's sandbox), removes
machine-local paths from that file so it can be committed, and writes
``<run>/summary.md``. A grader's name prefix sets its category: ``catch``,
``credit``, ``avoid``, ``fires``, or ``nofire``. Runs that ended in an error and
graders whose judge call failed are counted but not scored.
"""

import json
import shutil
import statistics
import sys
import tempfile
from collections import Counter
from dataclasses import dataclass
from pathlib import Path

ARMS = ('with', 'without')


@dataclass
class Run:
    """One graded answer from one arm of one case."""

    case: str
    split: str
    arm: str
    graders: dict[str, bool]
    judge_errors: int
    words: int | None
    tools: Counter | None
    model: str | None
    cost: float
    error: str | None


def _remove_sandbox(path: Path) -> None:
    """Delete a kept eval sandbox, including its mode-000 sealed folders."""
    path.chmod(0o700)
    for child in path.iterdir():
        if child.is_dir() and not child.is_symlink():
            _remove_sandbox(child)
        else:
            child.unlink()
    path.rmdir()


def collect_trace(source: str | None, target: Path) -> Path | None:
    """Move a kept run trace to ``target`` and delete the sandbox it came from.

    Only a ``<tempdir>/claude-eval-*/out/trace.jsonl`` path is touched. Returns
    ``target`` when it holds a trace, including one collected earlier.
    """
    trace = Path(source or '')
    sandbox = trace.parent.parent
    if (
        trace.name == 'trace.jsonl'
        and trace.parent.name == 'out'
        and sandbox.name.startswith('claude-eval-')
        and sandbox.parent == Path(tempfile.gettempdir())
        and not sandbox.is_symlink()
        and trace.is_file()
    ):
        target.parent.mkdir(exist_ok=True)
        shutil.copyfile(trace, target)
        _remove_sandbox(sandbox)
    return target if target.is_file() else None


def read_trace(path: Path) -> tuple[Counter, str | None]:
    """Count tool calls by name and return the session model."""
    tools, model = Counter(), None
    for line in path.read_text(encoding='utf-8').splitlines():
        event = json.loads(line)
        model = model or event.get('model')
        content = (event.get('message') or {}).get('content')
        for block in content if isinstance(content, list) else ():
            if isinstance(block, dict) and block.get('type') == 'tool_use':
                tools[block.get('name')] += 1
    return tools, model


def load(folder: Path) -> tuple[dict, list[Run]]:
    """Read a results folder, collecting traces on the way."""
    path = folder / 'aggregate-result.json'
    data = json.loads(path.read_text(encoding='utf-8'))
    runs = []
    for case in data['cases']:
        split = Path(case['dir']).parent.name
        for arm in ARMS:
            for index, run in enumerate(case.get('arms', {}).get(arm, []), 1):
                trace = collect_trace(
                    run.pop('tracePath', None), folder / 'traces' / f"{case['name']}--{arm}-{index}.jsonl",
                )
                tools, model = read_trace(trace) if trace else (None, None)
                graders = [] if run.get('error') else run.get('graders', [])
                failed = [g for g in graders if str(g.get('explanation', '')).startswith('grader threw')]
                answers = [g['evidence'] for g in graders if g.get('evidence')]
                runs.append(Run(
                    case=case['name'], split=split, arm=arm,
                    graders={g['name']: bool(g['passed']) for g in graders if g not in failed},
                    judge_errors=len(failed),
                    words=len(answers[0].split()) if answers else None,
                    tools=tools, model=model,
                    cost=run.get('costUsd') or 0.0, error=run.get('error'),
                ))
    suite = data.get('suite') or {}
    for entry in (suite, *suite.get('plugins', [])):
        for key in ('root', 'path'):
            if key in entry:
                entry[key] = '.'
    path.write_text(json.dumps(data, indent=2, ensure_ascii=False) + '\n', encoding='utf-8', newline='\n')
    return data, runs


def tally(runs: list[Run], kind: str, passed: bool = True) -> tuple[int, int]:
    """Count graders of one category that passed (or failed), and the total."""
    results = [ok for run in runs for name, ok in run.graders.items() if name.split('-', 1)[0] == kind]
    return sum(ok == passed for ok in results), len(results)


def ratio(hits: int, total: int) -> str:
    return f'{hits}/{total} ({hits / total:.0%})' if total else '–'


def mean(values: list[float], fmt: str) -> str:
    return format(statistics.fmean(values), fmt) if values else '–'


def measures(runs: list[Run]) -> dict[str, str]:
    """Compute the summary measures for one group of runs."""
    answered = [run for run in runs if run.error is None]
    words = [run.words for run in answered if run.words is not None]
    traced = [run.tools for run in answered if run.tools is not None]
    costs = [run.cost for run in answered]
    return {
        'Issues caught (`catch`)': ratio(*tally(runs, 'catch')),
        'Sound material credited (`credit`)': ratio(*tally(runs, 'credit')),
        'Overreach: false accusations or unrequested reviews (`avoid` failed)': ratio(*tally(runs, 'avoid', False)),
        'Kagami fired on an assessment request (`fires`)': ratio(*tally(runs, 'fires')),
        'Kagami fired on a plain edit (`nofire` failed)': ratio(*tally(runs, 'nofire', False)),
        'Median words per answer': f'{statistics.median(words):.0f}' if words else '–',
        'Web searches per answer (mean)': mean([t['WebSearch'] for t in traced], '.1f'),
        'Page fetches per answer (mean)': mean([t['WebFetch'] for t in traced], '.1f'),
        'Cost per answer (mean, list price)': f'${statistics.fmean(costs):.2f}' if costs else '–',
        'Runs ending in an error (not scored)': str(len(runs) - len(answered)),
        'Failed judge calls (grader not scored)': str(sum(run.judge_errors for run in runs)),
    }


def render(data: dict, runs: list[Run]) -> str:
    """Render the run summary as Markdown."""
    splits = [s for s in ('dev', 'holdout') if any(run.split == s for run in runs)]
    groups = [(s, [run for run in runs if run.split == s]) for s in splits]
    if len(groups) > 1:
        groups.append(('all', runs))
    columns = [(f'{name} {arm}', [run for run in group if run.arm == arm]) for name, group in groups for arm in ARMS]
    table = {label: measures(group) for label, group in columns}
    suite = data.get('suite', {})
    models = sorted({run.model for run in runs if run.model}) or [suite.get('modelOverride') or 'default']
    per_case = Counter((run.case, run.arm) for run in runs)
    lines = [
        f"# Kagami benchmark run, {data.get('startedAt', '')[:10]}",
        '',
        f"Answers: {', '.join(models)}. Judge: {suite.get('judgeModel') or 'default'}. "
        f"Claude Code {data.get('claudeVersion', '?')}. {len({run.case for run in runs})} cases, "
        f"{max(per_case.values(), default=0)} run(s) per case and arm. "
        f"Total cost about ${data.get('costUsd', 0):.2f} at list price"
        f"{' (partial run: ' + str(data.get('partialReason')) + ')' if data.get('partial') else ''}.",
        '',
        '`with` makes the plugin available; `without` sends the same prompt with no plugin.',
        '',
        '| Measure | ' + ' | '.join(label for label, _ in columns) + ' |',
        '| --- |' + ' --- |' * len(columns),
    ]
    for measure in next(iter(table.values())):
        lines.append(f'| {measure} | ' + ' | '.join(table[label][measure] for label, _ in columns) + ' |')
    lines += [
        '',
        '## Cases',
        '',
        '| Case | Split | Caught with / without | Overreach with / without | Credited with / without '
        '| Fired | Words with / without | Searches with / without |',
        '| --- | --- | --- | --- | --- | --- | --- | --- |',
    ]
    for case in dict.fromkeys(run.case for run in runs):
        arms = {arm: [run for run in runs if run.case == case and run.arm == arm] for arm in ARMS}
        cells = [measures(arms[arm]) for arm in ARMS]
        fires, nofire = tally(arms['with'], 'fires'), tally(arms['with'], 'nofire', False)
        fired = (
            f'{fires[0]}/{fires[1]}' if fires[1]
            else f'{nofire[0]}/{nofire[1]} (unwanted)' if nofire[1]
            else '–'
        )
        row = [case, (arms['with'] or arms['without'])[0].split]
        for key in (
            'Issues caught (`catch`)',
            'Overreach: false accusations or unrequested reviews (`avoid` failed)',
            'Sound material credited (`credit`)',
        ):
            row.append(' / '.join(cell[key].split(' (')[0] for cell in cells))
        row.append(fired)
        row.append(' / '.join(cell['Median words per answer'] for cell in cells))
        row.append(' / '.join(cell['Web searches per answer (mean)'] for cell in cells))
        lines.append('| ' + ' | '.join(row) + ' |')
    return '\n'.join(lines) + '\n'


def main(folder: Path) -> str:
    data, runs = load(folder)
    text = render(data, runs)
    (folder / 'summary.md').write_text(text, encoding='utf-8', newline='\n')
    return text


if __name__ == '__main__':
    if len(sys.argv) != 2:
        raise SystemExit('Usage: python evals/summarize.py evals/results/<run>')
    print(main(Path(sys.argv[1])), end='')
