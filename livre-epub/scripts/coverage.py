#!/usr/bin/env python3
"""Record reviewed reading units and verify source, extraction and analysis integrity."""
import argparse
import sys
from collections import Counter
from pathlib import Path

sys.dont_write_bytecode = True
from epub import VERSION, digest, integrity, load_json, save_json


def load(cache):
    cache = cache.expanduser().resolve(strict=True)
    manifest = load_json(cache / 'manifest.json')
    ledger = load_json(cache / 'coverage.json')
    if manifest.get('version') != VERSION or ledger.get('version') != VERSION:
        raise ValueError('Unsupported extraction or coverage version')
    if ledger.get('sha256') != manifest['sha256'] or ledger.get('manifest_sha256') != digest(cache / 'manifest.json'):
        raise ValueError('Coverage does not match this extraction manifest')
    expected = {item['id'] for item in manifest['chunks'] + manifest['visuals']}
    if set(ledger['entries']) != expected:
        raise ValueError('Coverage inventory differs from manifest')
    return cache, manifest, ledger


def analysis_file(cache, name):
    path = (cache / name).resolve()
    if not path.is_relative_to((cache / 'analyses').resolve()):
        raise ValueError('Analysis must be inside this cache analyses/ directory')
    if not path.is_file() or not path.read_text(encoding='utf-8').strip():
        raise ValueError('Analysis missing or empty')
    return path


def record(args):
    cache, manifest, ledger = load(args.cache)
    problems = integrity(cache, manifest)
    if problems:
        raise ValueError('; '.join(problems))
    unknown = set(args.ids) - set(ledger['entries'])
    if unknown:
        raise ValueError('Unknown IDs: ' + ', '.join(sorted(unknown)))
    value = {'state': args.state}
    if args.state == 'done':
        if not args.analysis:
            raise ValueError('done requires --analysis')
        chunk_ids = {c['id'] for c in manifest['chunks']}
        if any(key in chunk_ids for key in args.ids) and not args.chapter:
            raise ValueError('Text units require --chapter for done')
        path = analysis_file(cache, args.analysis)
        value.update(analysis=str(path.relative_to(cache)), analysis_sha256=digest(path))
        if args.chapter:
            value['chapter'] = args.chapter
    if args.state in {'excluded', 'blocked'}:
        if not args.reason or not args.reason.strip():
            raise ValueError('excluded/blocked requires a nonempty --reason')
        value['reason'] = args.reason.strip()
    for key in args.ids:
        ledger['entries'][key] = value.copy()
    save_json(cache / 'coverage.json', ledger)


def status(cache):
    cache, manifest, ledger = load(cache)
    problems = integrity(cache, manifest)
    counts = Counter()
    text_ids = {item['id'] for item in manifest['chunks']}
    for key, entry in ledger['entries'].items():
        state = entry.get('state', 'pending')
        if state not in {'pending', 'done', 'excluded', 'blocked'}:
            problems.append(f'{key}: invalid state')
        counts[state] += 1
        if state == 'done':
            if key in text_ids and not entry.get('chapter'):
                problems.append(f'{key}: missing chapter assignment')
            try:
                if digest(analysis_file(cache, entry['analysis'])) != entry.get('analysis_sha256'):
                    problems.append(f'{key}: analysis changed since review')
            except (KeyError, OSError, ValueError) as error:
                problems.append(f'{key}: {error}')
        if state in {'excluded', 'blocked'} and not entry.get('reason', '').strip():
            problems.append(f'{key}: missing reason')
    for resource in manifest['resources']:
        if resource['status'] == 'error':
            problems.append(f"{resource['id']}: extraction error: {resource['error']}")
    if len(ledger['entries']) == 0:
        problems.append('No extracted units')
    complete = not problems and not counts['pending'] and not counts['blocked']
    state = ('complete_with_exclusions' if counts['excluded'] else 'complete') if complete else 'partial'
    return {'state': state, 'counts': dict(counts), 'problems': problems,
            'exclusions': {k: v['reason'] for k, v in ledger['entries'].items() if v['state'] == 'excluded'},
            'note': 'Integrity and declared coverage only; editorial quality and chapter notes require review.'}


def main():
    import json
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest='command', required=True)
    check = commands.add_parser('status')
    check.add_argument('cache', type=Path)
    update = commands.add_parser('record')
    update.add_argument('cache', type=Path)
    update.add_argument('ids', nargs='+')
    update.add_argument('--state', choices=['pending', 'done', 'excluded', 'blocked'], required=True)
    update.add_argument('--chapter')
    update.add_argument('--analysis')
    update.add_argument('--reason')
    args = parser.parse_args()
    try:
        if args.command == 'record':
            record(args)
            print('Coverage updated')
        else:
            result = status(args.cache)
            print(json.dumps(result, ensure_ascii=False, indent=2))
            return 0 if result['state'].startswith('complete') else 1
    except (OSError, ValueError, KeyError) as error:
        parser.exit(2, f'Error: {error}\n')
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
