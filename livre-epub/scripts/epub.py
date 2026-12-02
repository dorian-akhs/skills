#!/usr/bin/env python3
"""Prepare bounded EPUB reading units; no network or third-party dependency."""
import argparse
import hashlib
import html.entities
import json
import os
import posixpath
import re
import tempfile
import xml.etree.ElementTree as ET
from pathlib import Path
from urllib.parse import unquote, urlsplit
from zipfile import BadZipFile, ZipFile

VERSION = 1
TEXT_TYPES = {'application/xhtml+xml', 'text/html'}
HEADINGS = {'h1', 'h2', 'h3', 'h4', 'h5', 'h6'}
BLOCKS = HEADINGS | {'p', 'div', 'section', 'article', 'aside', 'li', 'ul', 'ol',
                     'blockquote', 'pre', 'table', 'figure', 'figcaption', 'dt', 'dd'}
SKIP = {'head', 'script', 'style'}
VISUALS = {'img', 'svg', 'math', 'table', 'object', 'audio', 'video'}
EPUB_TYPE = '{http://www.idpf.org/2007/ops}type'
MAX_MEMBER = 32 * 1024 * 1024
MAX_TOTAL = 512 * 1024 * 1024


def tag(element):
    return element.tag.rsplit('}', 1)[-1] if isinstance(element.tag, str) else ''


def clean(value):
    return re.sub(r'\s+', ' ', value).strip().replace(chr(0x2014), ' - ')


def digest(path):
    with Path(path).open('rb') as stream:
        return hashlib.file_digest(stream, 'sha256').hexdigest() if hasattr(hashlib, 'file_digest') else hashlib.sha256(stream.read()).hexdigest()


def save_json(path, value):
    """Atomic replacement keeps an interrupted ledger write recoverable."""
    path = Path(path)
    with tempfile.NamedTemporaryFile('w', encoding='utf-8', dir=path.parent,
                                     prefix='.' + path.name, delete=False) as stream:
        temporary = Path(stream.name)
        json.dump(value, stream, ensure_ascii=False, indent=2)
        stream.write('\n')
    os.replace(temporary, path)


def load_json(path):
    return json.loads(Path(path).read_text(encoding='utf-8'))


def resolve(base, href):
    parsed = urlsplit(href)
    if parsed.scheme or parsed.netloc:
        return href
    name = posixpath.normpath(posixpath.join(posixpath.dirname(base), unquote(parsed.path))) if parsed.path else base
    if name in {'.', '..'} or name.startswith(('../', '/')) or '\\' in name:
        raise ValueError('Resource outside EPUB container')
    return name + ('#' + unquote(parsed.fragment) if parsed.fragment else '')


class Book:
    def __init__(self, path):
        self.archive = ZipFile(path)
        if sum(item.file_size for item in self.archive.infolist()) > MAX_TOTAL:
            self.archive.close()
            raise ValueError('EPUB exceeds 512 MiB uncompressed; inspect separately')

    def read(self, member):
        if urlsplit(member).scheme or urlsplit(member).netloc:
            raise ValueError('Remote resources are not fetched')
        resolve('', member)
        info = self.archive.getinfo(member)
        if info.file_size > MAX_MEMBER:
            raise ValueError('Resource exceeds 32 MiB; inspect separately')
        return self.archive.read(member)

    def xml(self, member):
        data = self.read(member)
        # Reject custom entities, including declarations in UTF-16/32 XML.
        if b'<!ENTITY' in data.replace(b'\x00', b'').upper():
            raise ValueError('XML entity declarations unsupported')
        # Older XHTML often uses standard HTML entities supplied by its DTD.
        # Expand known names numerically without loading any external DTD.
        def standard_entity(match):
            name = match.group(1).decode('ascii')
            value = html.entities.html5.get(name + ';')
            if name in {'amp', 'lt', 'gt', 'quot', 'apos'} or value is None:
                return match.group(0)
            return ''.join(f'&#{ord(character)};' for character in value).encode('ascii')
        data = re.sub(rb'&([A-Za-z][A-Za-z0-9]+);', standard_entity, data)
        return ET.fromstring(data)

    def close(self):
        self.archive.close()


def inline(element, resource):
    kind = tag(element)
    if kind in SKIP:
        return ''
    if kind == 'img':
        return '[Image: ' + element.get('alt', '') + '; ' + resolve(resource, element.get('src', '')) + ']'
    if kind == 'br':
        return ' '
    value = element.text or ''
    for child in element:
        text = inline(child, resource)
        if tag(child) == 'a' and child.get('href'):
            text = '[' + text + '](' + resolve(resource, child.get('href')) + ')'
        value += text + (child.tail or '')
    return value


def parse_blocks(element, resource, ancestors=()):
    """Retain text once, including inline text around nested block containers."""
    kind = tag(element)
    if kind in SKIP:
        return
    anchor = element.get('id') or element.get('name')
    anchors = ancestors + ((anchor,) if anchor else ())
    nested = any(tag(child) in BLOCKS for child in element.iter() if child is not element)
    if kind == 'table' or not nested:
        if kind == 'table':
            value = '\n'.join('| ' + ' | '.join(clean(inline(cell, resource)) for cell in row
                             if tag(cell) in {'th', 'td'}) + ' |'
                             for row in element.iter() if tag(row) == 'tr')
            value = value or clean(inline(element, resource))
        else:
            value = clean(inline(element, resource))
        if value:
            ids = [node.get('id') for node in element.iter() if node.get('id')]
            yield {'kind': kind, 'anchors': list(dict.fromkeys(anchors + tuple(ids))), 'text': value}
        return
    buffer = element.text or ''
    for child in element:
        child_block = tag(child) in BLOCKS or any(tag(node) in BLOCKS for node in child.iter())
        if child_block:
            if clean(buffer):
                yield {'kind': 'text', 'anchors': list(anchors), 'text': clean(buffer)}
            buffer = ''
            yield from parse_blocks(child, resource, anchors)
        else:
            buffer += inline(child, resource)
        buffer += child.tail or ''
    if clean(buffer):
        yield {'kind': 'text', 'anchors': list(anchors), 'text': clean(buffer)}


def navigation(book, package_path, items, warnings):
    candidates = sorted(items.values(), key=lambda item: 'nav' not in item.get('properties', '').split())
    for item in candidates:
        is_nav = 'nav' in item.get('properties', '').split()
        if not is_nav and item.get('media-type') != 'application/x-dtbncx+xml':
            continue
        try:
            resource = resolve(package_path, item['href']).split('#')[0]
            tree = book.xml(resource)
            toc = []
            def visit(node, depth):
                kind = tag(node)
                if is_nav and kind == 'a' and node.get('href'):
                    toc.append({'label': clean(''.join(node.itertext())),
                                'target': resolve(resource, node.get('href')), 'depth': depth})
                if not is_nav and kind == 'navPoint':
                    label = next((clean(''.join(n.itertext())) for n in node if tag(n) == 'navLabel'), '')
                    target = next((n.get('src') for n in node if tag(n) == 'content'), None)
                    if target:
                        toc.append({'label': label, 'target': resolve(resource, target), 'depth': depth})
                for child in node:
                    visit(child, depth + (1 if kind in {'li', 'navPoint'} else 0))
            if is_nav:
                for nav in tree.iter():
                    if tag(nav) == 'nav' and 'toc' in nav.get(EPUB_TYPE, '').split():
                        visit(nav, 0)
            else:
                visit(tree, 0)
            if toc:
                return toc
        except (KeyError, ValueError, ET.ParseError) as error:
            warnings.append(f'Navigation: {error}')
    warnings.append('No usable TOC: editorial chapter mapping requires inspection')
    return []


def slices(text, limit):
    start = 0
    while start < len(text):
        end = min(start + limit, len(text))
        if end < len(text):
            boundary = text.rfind(' ', start + limit // 2, end)
            if boundary > start:
                end = boundary + 1
        yield start, end
        start = end


def write_chunks(output, entry, blocks, limit, toc):
    chunks, batch, size, title = [], [], 0, entry['resource']
    boundary_titles = {row['target'].split('#', 1)[1]: row['label'] for row in toc
                       if '#' in row['target'] and row['target'].split('#')[0] == entry['resource']}
    seen_anchors = set()
    def flush():
        nonlocal batch, size
        if not batch:
            return
        chunk_id = f"{entry['id']}-c{len(chunks) + 1:03d}"
        path = f'chunks/{chunk_id}.md'
        lines = [f'# {title}', f"EPUB: {entry['resource']}", '']
        for piece in batch:
            reference = f"{piece['block']}@{piece['start']}:{piece['end']}"
            anchor = '#' + piece['anchor'] if piece['anchor'] else ''
            lines.extend([f"[{reference}] {entry['resource']}{anchor}", piece['text'], ''])
        (output / path).write_text('\n'.join(lines), encoding='utf-8')
        chunks.append({'id': chunk_id, 'resource_id': entry['id'], 'file': path,
                       'title': title, 'characters': size,
                       'ranges': [{k: v for k, v in piece.items() if k != 'text'} for piece in batch]})
        batch, size = [], 0
    for block in blocks:
        new_anchors = [a for a in block['anchors'] if a not in seen_anchors]
        label = next((boundary_titles[a] for a in new_anchors if a in boundary_titles), None)
        seen_anchors.update(block['anchors'])
        if block['kind'] in HEADINGS or label:
            flush()
            title = label or block['text']
        for start, end in slices(block['text'], limit):
            if batch and size + end - start > limit:
                flush()
            batch.append({'block': block['id'], 'start': start, 'end': end,
                          'anchor': block['anchors'][-1] if block['anchors'] else '',
                          'text': block['text'][start:end]})
            size += end - start
    flush()
    return chunks


def extract(source, output, limit):
    book = Book(source)
    try:
        container = book.xml('META-INF/container.xml')
        roots = [n.get('full-path') for n in container.iter() if tag(n) == 'rootfile']
        if not roots:
            raise ValueError('No package document')
        package_path = resolve('', roots[0])
        package = book.xml(package_path)
        metadata_node = next(n for n in package if tag(n) == 'metadata')
        metadata = {field: [clean(''.join(n.itertext())) for n in metadata_node if tag(n) == field]
                    for field in ('title', 'creator', 'language', 'identifier', 'publisher', 'date', 'source')}
        manifest_node = next(n for n in package if tag(n) == 'manifest')
        items = {n.get('id'): dict(n.attrib) for n in manifest_node if tag(n) == 'item'}
        spine = next(n for n in package if tag(n) == 'spine')
        warnings = []
        if len(roots) > 1:
            warnings.append('Multiple renditions: only the first package was selected')
        encrypted = set()
        if 'META-INF/encryption.xml' in book.archive.namelist():
            encryption = book.xml('META-INF/encryption.xml')
            encrypted = {resolve('', n.get('URI', '')).split('#')[0] for n in encryption.iter() if tag(n) == 'CipherReference'}
            warnings.append('Encryption declared; font obfuscation alone does not imply protected text')
        toc = navigation(book, package_path, items, warnings)
        ordered = [(ref.get('idref'), ref.get('linear', 'yes'), True) for ref in spine if tag(ref) == 'itemref']
        in_spine = {item_id for item_id, _, _ in ordered}
        ordered.extend((key, 'no', False) for key, item in items.items()
                       if key not in in_spine and item.get('media-type') in TEXT_TYPES)
        resources, chunks, visuals = [], [], []
        for number, (item_id, linear, in_reading_order) in enumerate(ordered, 1):
            entry = {'id': f'r{number:04d}', 'idref': item_id, 'linear': linear,
                     'in_spine': in_reading_order, 'status': 'error'}
            resources.append(entry)
            try:
                item = items[item_id]
                resource = resolve(package_path, item['href']).split('#')[0]
                entry.update(resource=resource, media_type=item.get('media-type'),
                             navigation='nav' in item.get('properties', '').split())
                if resource in encrypted:
                    raise ValueError('Encrypted resource: no decryption attempted')
                if item.get('media-type') not in TEXT_TYPES:
                    raise ValueError('Non-text spine resource requires separate handling')
                tree = book.xml(resource)
                body = next((n for n in tree.iter() if tag(n) == 'body'), tree)
                for node in body.iter():
                    if tag(node) in VISUALS:
                        target = node.get('src') or node.get('data')
                        visual = {'id': f"{entry['id']}-v{sum(v['resource_id'] == entry['id'] for v in visuals) + 1:03d}",
                                  'resource_id': entry['id'], 'kind': tag(node), 'resource': resource,
                                  'anchor': node.get('id'), 'alt': clean(node.get('alt', '')),
                                  'target': resolve(resource, target) if target else resource}
                        visuals.append(visual)
                blocks = list(parse_blocks(body, resource))
                for index, block in enumerate(blocks, 1):
                    block['id'] = f"{entry['id']}-b{index:05d}"
                if not blocks and not any(v['resource_id'] == entry['id'] for v in visuals):
                    raise ValueError('No readable text or supported visual inventory')
                relative = f"resources/{entry['id']}.json"
                save_json(output / relative, blocks)
                entry.update(status='extracted', blocks_file=relative, block_count=len(blocks))
                chunks.extend(write_chunks(output, entry, blocks, limit, toc))
            except (KeyError, ValueError, ET.ParseError, RuntimeError) as error:
                entry['error'] = str(error)
        if not resources:
            raise ValueError('No reading resources found')
        manifest = {'version': VERSION, 'source': str(source), 'sha256': digest(source),
                    'chunk_chars': limit, 'metadata': metadata, 'package': package_path,
                    'toc': toc, 'warnings': warnings, 'resources': resources,
                    'chunks': chunks, 'visuals': visuals,
                    'normalization': 'Whitespace normalized; U+2014 replaced. Verify quotations in original XHTML.'}
        files = [c['file'] for c in chunks] + [r['blocks_file'] for r in resources if r.get('blocks_file')]
        manifest['files'] = {name: digest(output / name) for name in files}
        save_json(output / 'manifest.json', manifest)
        entries = {item['id']: {'state': 'pending'} for item in chunks + visuals}
        save_json(output / 'coverage.json', {'version': VERSION, 'sha256': manifest['sha256'],
                                           'manifest_sha256': digest(output / 'manifest.json'), 'entries': entries})
        return manifest
    finally:
        book.close()


def integrity(output, manifest):
    problems = []
    for name, expected in manifest['files'].items():
        path = (output / name).resolve()
        if not path.is_relative_to(output.resolve()) or not path.is_file() or digest(path) != expected:
            problems.append(f'Extraction missing or changed: {name}')
    source = Path(manifest['source'])
    if not source.is_file() or digest(source) != manifest['sha256']:
        problems.append('Preserved EPUB missing or changed')
    return problems


def prepare(source, output, limit):
    source = source.expanduser().resolve(strict=True)
    if source.suffix.lower() != '.epub':
        raise ValueError('EPUB only')
    fingerprint = digest(source)
    cache = Path(os.environ.get('XDG_CACHE_HOME', Path.home() / '.cache'))
    output = (output or cache / 'livre-epub' / fingerprint / f'v{VERSION}-{limit}').expanduser().resolve()
    if output.exists():
        old = load_json(output / 'manifest.json')
        if (old.get('version'), old.get('sha256'), old.get('chunk_chars')) != (VERSION, fingerprint, limit):
            raise ValueError('Output exists with different source or parameters; choose another --output')
        problems = integrity(output, old)
        if problems:
            raise ValueError('; '.join(problems) + '; choose another --output')
        print(output)
        print('Existing extraction verified; coverage not overwritten')
        return
    output.parent.mkdir(parents=True, exist_ok=True)
    staging = Path(tempfile.mkdtemp(prefix='.epub-prepare-', dir=output.parent))
    for name in ('resources', 'chunks', 'analyses', 'assets'):
        (staging / name).mkdir(mode=0o700)
    # Failed staging directories are retained for diagnosis, never reused as valid caches.
    manifest = extract(source, staging, limit)
    staging.rename(output)
    print(output)
    print(json.dumps({'chunks': len(manifest['chunks']), 'visuals': len(manifest['visuals']),
                      'resource_errors': sum(r['status'] == 'error' for r in manifest['resources'])}))


def export(output, member):
    output = output.expanduser().resolve(strict=True)
    manifest = load_json(output / 'manifest.json')
    if integrity(output, manifest):
        raise ValueError('Source or extraction changed; run coverage.py status first')
    member = resolve('', member).split('#')[0]
    book = Book(manifest['source'])
    try:
        data = book.read(member)
    finally:
        book.close()
    filename = hashlib.sha256(member.encode()).hexdigest()[:12] + '-' + Path(member).name
    target = output / 'assets' / filename
    if target.exists():
        if target.read_bytes() != data:
            raise ValueError('Export already exists with different content')
    else:
        with target.open('xb') as stream:
            stream.write(data)
    print(target)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest='command', required=True)
    prep = commands.add_parser('prepare')
    prep.add_argument('source', type=Path)
    prep.add_argument('--output', type=Path)
    prep.add_argument('--chunk-chars', type=int, default=16000)
    exp = commands.add_parser('export')
    exp.add_argument('cache', type=Path)
    exp.add_argument('member')
    args = parser.parse_args()
    try:
        if args.command == 'prepare':
            if args.chunk_chars < 512:
                raise ValueError('--chunk-chars must be at least 512')
            prepare(args.source, args.output, args.chunk_chars)
        else:
            export(args.cache, args.member)
    except (OSError, ValueError, KeyError, StopIteration, ET.ParseError, BadZipFile, RuntimeError) as error:
        parser.exit(2, f'Error: {error}\n')


if __name__ == '__main__':
    main()
