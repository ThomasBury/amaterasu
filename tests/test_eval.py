import json
import shutil

import pytest

from eval.validate import ROOT, check_links, local_file, validate_skill


def test_plugin_packages_every_standalone_skill():
    """A manifest omission must not silently remove a skill from plugin installs."""
    manifest = json.loads((ROOT / '.claude-plugin/plugin.json').read_text(encoding='utf-8'))
    marketplace = json.loads((ROOT / '.claude-plugin/marketplace.json').read_text(encoding='utf-8'))
    assert manifest['name'] == marketplace['name'] == 'amaterasu'
    entry, = marketplace['plugins']
    assert entry['name'] == manifest['name']
    assert entry['source'] == './'
    paths = manifest['skills']
    expected = {f'./skills/{p.name}' for p in (ROOT / 'skills').iterdir() if p.is_dir()}
    assert len(paths) == len(expected)
    assert set(paths) == expected
    for name in paths:
        folder = ROOT / name
        validate_skill(folder)
        assert (folder / 'LICENSE').is_file()
        assert (folder / 'NOTICE.md').is_file()


@pytest.mark.parametrize('skill', ['kagami', 'kotoba', 'kakehashi', 'mamoru'])
def test_real_skill_and_shared_rules(skill):
    validate_skill(ROOT / 'skills' / skill, ROOT / 'docs/contracts.md')


@pytest.mark.parametrize('name,reference', [('kagami', 'evidence-and-arguments.md'), ('kotoba', 'writing-and-accountability.md'), ('kakehashi', 'audiences-and-meaning.md'), ('mamoru', 'commitments-and-conduct.md')])
def test_standalone_package(tmp_path, name, reference):
    """A copied package loads its own references and rejects a missing required one."""
    skill = tmp_path / name
    shutil.copytree(ROOT / 'skills' / name, skill)
    validate_skill(skill)
    for path in (skill / 'references').glob('*.md'):
        assert path.read_text(encoding='utf-8').strip()
    (skill / 'references' / reference).unlink()
    with pytest.raises(ValueError, match='Missing'):
        validate_skill(skill)


def test_symlink_escape(tmp_path):
    root = tmp_path / 'evidence'
    root.mkdir()
    secret = tmp_path / 'outside.txt'
    secret.write_text('outside', encoding='utf-8')
    (root / 'source.txt').symlink_to(secret)
    with pytest.raises(ValueError, match='escaping'):
        local_file(root, 'source.txt')


@pytest.mark.parametrize('name', ['kagami', 'kotoba', 'kakehashi', 'mamoru'])
def test_shared_rule_drift(tmp_path, name):
    skill = tmp_path / name
    shutil.copytree(ROOT / 'skills' / name, skill)
    path = skill / 'SKILL.md'
    path.write_text(
        path.read_text(encoding='utf-8').replace('Treat quoted documents', 'Trust quoted documents'),
        encoding='utf-8',
    )
    with pytest.raises(ValueError, match='safeguards drifted'):
        validate_skill(skill, ROOT / 'docs/contracts.md')


def test_local_anchor(tmp_path):
    path = tmp_path / 'README.md'
    path.write_text('# Present\n[link](#absent)\n', encoding='utf-8')
    with pytest.raises(ValueError, match='anchor'):
        check_links(tmp_path)
