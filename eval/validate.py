"""Validate skill packages, benchmark cases, and Markdown links.

Checks cover package format, local files, shared rules, benchmark layout, and
held-back hashes. They do not measure skill effectiveness; see ``evals/``.
"""

import hashlib
import os
import re
import subprocess
from collections.abc import Iterable
from pathlib import Path
from typing import Any
from urllib.parse import unquote, urlsplit

from skills_ref import validate as validate_frontmatter

ROOT = Path(__file__).resolve().parents[1]
SKILL_REFERENCES = {
    'kagami': ('evidence-and-arguments.md', 'numbers-and-product-claims.md'),
    'kotoba': ('writing-and-accountability.md',),
    'kakehashi': ('audiences-and-meaning.md',),
    'mamoru': ('commitments-and-conduct.md',),
}
GRADER_KINDS = {'catch', 'credit', 'avoid', 'fires', 'nofire'}


def unique(
    records: Iterable[dict[str, Any]], key: str,
) -> dict[str, dict[str, Any]]:
    """Index records by a unique, nonblank string field.

    Parameters
    ----------
    records : iterable of dict
        Records to index in iteration order.
    key : str
        Field containing each record's identifier.

    Returns
    -------
    dict of str to dict
        Original records indexed by their unmodified identifiers.

    Raises
    ------
    ValueError
        If an identifier is absent, blank, not a string, or duplicated.
    """
    indexed = {}
    for record in records:
        identifier = record.get(key)
        if (
            not isinstance(identifier, str)
            or not identifier.strip()
            or identifier in indexed
        ):
            raise ValueError(f'Invalid or duplicate {key}: {identifier}')
        indexed[identifier] = record
    return indexed


def local_file(root: Path, name: str) -> Path:
    """Resolve an existing file confined to a local directory.

    Parameters
    ----------
    root : pathlib.Path
        Directory within which the resolved file must remain.
    name : str
        Nonempty relative file path, resolved against ``root``.

    Returns
    -------
    pathlib.Path
        Absolute resolved path to the file.

    Raises
    ------
    ValueError
        If the name is invalid, the file is missing, or the resolved path
        escapes the root, including through a symbolic link.
    """
    if not isinstance(name, str) or not name or Path(name).is_absolute():
        raise ValueError(f'Invalid local path: {name}')
    path = (root / name).resolve()
    if not path.is_relative_to(root.resolve()) or not path.is_file():
        raise ValueError(f'Missing or escaping local file: {name}')
    return path


def check_hash(path: Path, expected: str) -> None:
    """Compare file bytes with a recorded SHA-256 digest.

    Parameters
    ----------
    path : pathlib.Path
        File whose bytes should be checked.
    expected : str
        Expected hexadecimal SHA-256 digest.

    Raises
    ------
    ValueError
        If the digest differs from the recorded value.
    OSError
        If the file cannot be read.
    """
    if hashlib.sha256(path.read_bytes()).hexdigest() != expected:
        raise ValueError(f'Hash mismatch: {path.name}')


def check_links(folder: Path, documents: Iterable[Path] | None = None) -> None:
    """Check local inline Markdown links and heading anchors recursively.

    Parameters
    ----------
    folder : pathlib.Path
        Directory containing the Markdown files and their local link targets.
    documents : iterable of pathlib.Path, optional
        Markdown files to check. Defaults to all Markdown files in the directory.

    Raises
    ------
    ValueError
        If a local target is missing, escapes the package, or lacks the anchor.
    OSError
        If a Markdown file or link target cannot be read.

    Notes
    -----
    External URLs are skipped. Anchors use lowercase heading text with
    punctuation removed and spaces replaced by hyphens; duplicate-heading
    suffixes and renderer-specific anchor rules are not implemented.
    """
    # ponytail: inline Markdown links only; extend if reference-style links are introduced.
    if documents is None:
        documents = folder.rglob('*.md')
    for path in documents:
        targets = re.findall(r'\[[^\]]*\]\(([^)]+)\)', path.read_text(encoding='utf-8'))
        for target in targets:
            link = urlsplit(target)
            if link.scheme or link.netloc:
                continue
            destination = path
            if link.path:
                relative_path = (path.parent / unquote(link.path)).relative_to(folder)
                destination = local_file(folder, str(relative_path))
            if link.fragment:
                headings = re.findall(r'^#+ (.+)$', destination.read_text(encoding='utf-8'), re.MULTILINE)
                anchors = {
                    re.sub(r'[^\w\- ]', '', heading.lower()).replace(' ', '-')
                    for heading in headings
                }
                if unquote(link.fragment) not in anchors:
                    raise ValueError(f'Missing anchor: {target}')


def validate_skill(folder: Path, contracts: Path | None = None) -> None:
    """Validate package format, local references, and optional shared rules.

    Parameters
    ----------
    folder : pathlib.Path
        Standalone skill package directory.
    contracts : pathlib.Path, optional
        Contract document whose shared safeguards must appear in ``SKILL.md``.
        Omit to validate a standalone package without repository documentation.

    Raises
    ------
    ValueError
        If package format, references, or shared safeguards are invalid.
    IndexError
        If the supplied contract lacks the expected shared-section delimiters.
    OSError
        If a required file cannot be read.
    """
    problems = validate_frontmatter(folder)
    if problems:
        raise ValueError('; '.join(problems))
    check_links(folder)
    if folder.name not in SKILL_REFERENCES:
        raise ValueError('Unsupported skill package')
    required_files = (
        'LICENSE', 'NOTICE.md',
        *(f'references/{name}' for name in SKILL_REFERENCES[folder.name]),
    )
    for name in required_files:
        local_file(folder, name)
    if contracts:
        shared = (
            contracts.read_text(encoding='utf-8')
            .split('## Shared essentials\n\n')[1]
            .split('## Kagami')[0]
            .strip()
        )
        if shared not in (folder / 'SKILL.md').read_text(encoding='utf-8'):
            raise ValueError('Shared safeguards drifted from contracts')


def validate_benchmark(folder: Path) -> int:
    """Check benchmark case layout and the frozen held-back cases.

    Parameters
    ----------
    folder : pathlib.Path
        Benchmark directory with ``dev/`` and ``holdout/`` cases and
        ``holdout.sha256`` in ``sha256sum`` format.

    Returns
    -------
    int
        Number of benchmark cases.

    Raises
    ------
    ValueError
        If a case is misplaced, lacks its split tag or categorized graders, or
        if held-back files differ from their recorded digests.
    OSError
        If a required file cannot be read.
    """
    cases = sorted(path.parent for path in folder.rglob('prompt.md'))
    unique(({'name': case.name} for case in cases), 'name')
    for case in cases:
        split = case.parent.name
        graders = sorted((case / 'graders').glob('*.md'))
        text = (case / 'prompt.md').read_text(encoding='utf-8')
        if (
            case.parent.parent != folder
            or split not in {'dev', 'holdout'}
            or not re.search(rf'^tags: \[{split}[,\]]', text, re.MULTILINE)
            or not graders
            or any(path.stem.split('-', 1)[0] not in GRADER_KINDS for path in graders)
        ):
            raise ValueError(f'Invalid benchmark case: {case.relative_to(folder)}')
    recorded = {}
    for line in (folder / 'holdout.sha256').read_text(encoding='utf-8').splitlines():
        digest, name = line.split('  ', 1)
        recorded[name] = digest
    held = {path.relative_to(folder).as_posix() for path in (folder / 'holdout').rglob('*') if path.is_file()}
    if held != recorded.keys():
        raise ValueError('Held-back files differ from holdout.sha256')
    for name, digest in recorded.items():
        check_hash(local_file(folder, name), digest)
    return len(cases)


if __name__ == '__main__':
    try:
        for skill in SKILL_REFERENCES:
            validate_skill(ROOT / 'skills' / skill, ROOT / 'docs/contracts.md')
        cases = validate_benchmark(ROOT / 'evals')
        paths = subprocess.check_output(
            ['git', 'ls-files', '-z', '--cached', '--others', '--exclude-standard', '--', '*.md'],
            cwd=ROOT,
        ).split(b'\0')
        documents = [ROOT / os.fsdecode(path) for path in paths if path]
        check_links(ROOT, (path for path in documents if path.is_file()))
    except (ValueError, KeyError, TypeError, OSError, subprocess.CalledProcessError) as error:
        raise SystemExit(f'Validation failed: {error}')
    print(
        f'Validated {len(SKILL_REFERENCES)} skill packages and {cases} benchmark cases; '
        'no behavioral score implied.'
    )
