import json
import shutil
import tempfile

import pytest

from eval.validate import ROOT, validate_benchmark
from evals.summarize import main


@pytest.fixture
def bench(tmp_path):
    folder = tmp_path / 'evals'
    for name in ('dev', 'holdout', 'holdout.sha256'):
        source = ROOT / 'evals' / name
        (shutil.copytree if source.is_dir() else shutil.copyfile)(source, folder / name)
    return folder


def test_real_benchmark():
    assert validate_benchmark(ROOT / 'evals') == 22


def test_held_back_cases_are_frozen(bench):
    prompt = bench / 'holdout/fund-returns/prompt.md'
    prompt.write_text(prompt.read_text(encoding='utf-8') + 'Hint.\n', encoding='utf-8')
    with pytest.raises(ValueError, match='Hash mismatch'):
        validate_benchmark(bench)


def test_unlisted_held_back_file(bench):
    (bench / 'holdout/fund-returns/graders/catch-extra.md').write_text('---\ntype: llm\n---\n\nX\n')
    with pytest.raises(ValueError, match='differ'):
        validate_benchmark(bench)


@pytest.mark.parametrize('change', [
    lambda case: (case / 'graders/catch-percentage-points.md').rename(case / 'graders/misc.md'),
    lambda case: shutil.rmtree(case / 'graders'),
    lambda case: (case / 'prompt.md').write_text('---\ntags: [holdout]\n---\n\nHi\n'),
])
def test_invalid_case(bench, change):
    change(bench / 'dev/churn-board-slide')
    with pytest.raises(ValueError, match='Invalid benchmark case'):
        validate_benchmark(bench)


def test_summary_counts_and_trace_collection(tmp_path, monkeypatch):
    monkeypatch.setattr(tempfile, 'gettempdir', lambda: str(tmp_path))
    sandbox = tmp_path / 'claude-eval-abc'
    (sandbox / 'out').mkdir(parents=True)
    (sandbox / 'sealed').mkdir()
    search = {'message': {'content': [{'type': 'tool_use', 'name': 'WebSearch', 'input': {}}]}}
    (sandbox / 'out/trace.jsonl').write_text(json.dumps({'model': 'm'}) + '\n' + json.dumps(search) + '\n')
    (sandbox / 'sealed').chmod(0o000)
    sandbox.chmod(0o500)
    outside = tmp_path / 'keep/out/trace.jsonl'
    outside.parent.mkdir(parents=True)
    outside.write_text(json.dumps(search) + '\n')

    def run(passed, trace, fires=None):
        graders = [
            {'name': 'catch-a', 'passed': passed, 'evidence': 'one two three'},
            {'name': 'avoid-b', 'passed': passed, 'evidence': 'one two three'},
        ]
        if fires is not None:
            graders.append({'name': 'fires-kagami', 'passed': fires})
        return {'graders': graders, 'tracePath': str(trace), 'costUsd': 0.5, 'error': None}

    results = tmp_path / 'results'
    results.mkdir()
    (results / 'aggregate-result.json').write_text(json.dumps({
        'startedAt': '2026-12-08T00:00:00Z', 'costUsd': 1.0,
        'suite': {'judgeModel': 'j', 'root': str(tmp_path), 'plugins': [{'name': 'p', 'path': str(tmp_path)}]},
        'cases': [{'name': 'x', 'dir': 'evals/dev/x', 'arms': {
            'with': [run(True, sandbox / 'out/trace.jsonl', fires=True)],
            'without': [run(False, outside)],
        }}, {'name': 'y', 'dir': 'evals/dev/y', 'arms': {
            'with': [{'graders': [{'name': 'avoid-b', 'passed': False}], 'costUsd': 0, 'error': 'exit 1: limit'}],
            'without': [{'graders': [{'name': 'avoid-b', 'passed': False, 'explanation': 'grader threw: limit'}],
                         'costUsd': 0.5, 'error': None}],
        }}],
    }))
    text = main(results)
    assert '| Issues caught (`catch`) | 1/1 (100%) | 0/1 (0%) |' in text
    assert '(`avoid` failed) | 0/1 (0%) | 1/1 (100%) |' in text
    assert '| Runs ending in an error (not scored) | 1 | 0 |' in text
    assert '| Failed judge calls (grader not scored) | 0 | 1 |' in text
    assert '| Cost per answer (mean, list price) | $0.50 | $0.50 |' in text
    assert '| x | dev | 1/1 / 0/1 | 0/1 / 1/1 | – / – | 1/1 | 3 / 3 | 1.0 / – |' in text
    assert '| y | dev | – / – | – / – | – / – | – | – / – | – / – |' in text
    assert not sandbox.exists()
    assert (results / 'traces/x--with-1.jsonl').is_file()
    assert outside.is_file()
    assert (results / 'summary.md').read_text(encoding='utf-8') == text
    raw = (results / 'aggregate-result.json').read_text(encoding='utf-8')
    assert str(tmp_path) not in raw and 'tracePath' not in raw
    assert main(results) == text
