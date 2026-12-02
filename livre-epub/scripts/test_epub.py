#!/usr/bin/env python3
"""Synthetic EPUB regression checks; no private book or network access."""
import argparse
import tempfile
import unittest
import struct
import zlib
import sys
from pathlib import Path
from zipfile import ZipFile

sys.dont_write_bytecode = True
import epub
import coverage as ledger


def fixture(path, ncx=False, broken=False, encrypted=False):
    path = Path(path)
    long_text = ' '.join(f'exemple-{i:04d}' for i in range(1200))
    container = '<container><rootfiles><rootfile full-path="EPUB/package.opf"/></rootfiles></container>'
    ncx_item = '<item id="nav" href="toc.ncx" media-type="application/x-dtbncx+xml"/>'
    nav_item = '<item id="nav" href="nav.xhtml" media-type="application/xhtml+xml" properties="nav"/>'
    package = '<package xmlns:dc="http://purl.org/dc/elements/1.1/"><metadata><dc:title>Apprendre par le rappel</dc:title><dc:creator>Auteur de démonstration</dc:creator><dc:language>fr</dc:language><dc:identifier>demo-1</dc:identifier></metadata><manifest>' + (ncx_item if ncx else nav_item) + '<item id="body" href="Text/body.xhtml" media-type="application/xhtml+xml"/><item id="notes" href="Text/notes.xhtml" media-type="application/xhtml+xml"/></manifest><spine><itemref idref="body"/></spine></package>'
    nav = '<html xmlns:epub="http://www.idpf.org/2007/ops"><body><nav epub:type="toc"><ol><li><a href="Text/body.xhtml#intro">Introduction</a></li><li><a href="Text/body.xhtml#ch1">1. Rappel</a></li><li><a href="Text/body.xhtml#ch2">2. Espacement</a></li><li><a href="Text/body.xhtml#fin">Conclusion</a></li></ol></nav></body></html>'
    ncx_doc = '<ncx><navMap><navPoint><navLabel><text>Rappel</text></navLabel><content src="Text/body.xhtml#ch1"/></navPoint><navPoint><navLabel><text>Espacement</text></navLabel><content src="Text/body.xhtml#ch2"/></navPoint></navMap></ncx>'
    # Authored demonstration text, not an extract from a published book.
    body = '<html><body><h1 id="intro">Introduction</h1><p>Ce livret propose deux méthodes pour apprendre. Il décrit leurs conditions, sans promettre une mémoire parfaite.</p><h1 id="ch1">1. Rappel</h1><p id="these">Essayer de retrouver une idée avant de relire permet de repérer ce qui manque. La méthode comporte trois étapes : fermer le texte, écrire un souvenir, comparer avec le passage.</p><p>Une réponse correcte isolée ne prouve pas une compréhension globale. Une note précise la portée de cette observation<a href="notes.xhtml#n1">1</a>.</p><table id="tableau"><tr><th>Situation</th><th>Action</th></tr><tr><td>Oubli</td><td>Retour au passage</td></tr></table><h2>Exemples de pratique</h2><p id="long">' + long_text + '</p><h1 id="ch2">2. Espacement</h1><p id="pratique">Revenir plus tard au même concept permet une nouvelle tentative de rappel. L’auteur ne propose pas de calendrier universel. Le lecteur choisit une application adaptée.</p><p><img src="../Images/schema.png" alt="Deux séances de rappel séparées dans le temps"/></p><h1 id="fin">Conclusion</h1><p>Rappel et espacement se complètent. La sélection des passages importants dépend de l’objectif du lecteur.</p></body></html>'
    with ZipFile(path, 'w') as archive:
        archive.writestr('mimetype', 'application/epub+zip')
        archive.writestr('META-INF/container.xml', container)
        archive.writestr('EPUB/package.opf', package)
        archive.writestr('EPUB/toc.ncx' if ncx else 'EPUB/nav.xhtml', ncx_doc if ncx else nav)
        archive.writestr('EPUB/Text/body.xhtml', '<html><body>' if broken else body)
        archive.writestr('EPUB/Text/notes.xhtml', '<html><body><aside id="n1"><p>Cette remarque concerne les réponses isolées ; le livret ne présente aucune mesure expérimentale.</p></aside></body></html>')
        # Valid transparent 1x1 PNG for export mechanics, not a substantive diagram.
        def png_chunk(kind, data):
            return struct.pack('!I', len(data)) + kind + data + struct.pack('!I', zlib.crc32(kind + data))
        png = b'\x89PNG\r\n\x1a\n'
        png += png_chunk(b'IHDR', struct.pack('!2I5B', 1, 1, 8, 6, 0, 0, 0))
        png += png_chunk(b'IDAT', zlib.compress(b'\x00\x00\x00\x00\x00'))
        png += png_chunk(b'IEND', b'')
        archive.writestr('EPUB/Images/schema.png', png)
        if encrypted:
            archive.writestr('META-INF/encryption.xml', '<encryption><EncryptedData><CipherData><CipherReference URI="EPUB/Text/body.xhtml"/></CipherData></EncryptedData></encryption>')
    return path


class ExtractionChecks(unittest.TestCase):
    def setUp(self):
        self.temporary = tempfile.TemporaryDirectory()
        self.root = Path(self.temporary.name)
        self.source = fixture(self.root / 'demo.epub')
        self.cache = self.root / 'cache'
        epub.prepare(self.source, self.cache, 1000)
        self.manifest = epub.load_json(self.cache / 'manifest.json')

    def tearDown(self):
        self.temporary.cleanup()

    def record(self, ids, state='done', analysis='analyses/demo.md', chapter='ch1', reason=None):
        args = argparse.Namespace(cache=self.cache, ids=ids, state=state, analysis=analysis, chapter=chapter, reason=reason)
        ledger.record(args)

    def test_long_blocks_have_bounded_contiguous_ranges_without_loss(self):
        for resource in self.manifest['resources']:
            blocks = epub.load_json(self.cache / resource['blocks_file'])
            for block in blocks:
                ranges = [piece for chunk in self.manifest['chunks'] for piece in chunk['ranges'] if piece['block'] == block['id']]
                self.assertEqual(ranges[0]['start'], 0)
                self.assertEqual(ranges[-1]['end'], len(block['text']))
                self.assertTrue(all(left['end'] == right['start'] for left, right in zip(ranges, ranges[1:])))
                self.assertEqual(''.join(block['text'][r['start']:r['end']] for r in ranges), block['text'])
        self.assertTrue(all(c['characters'] <= 1000 for c in self.manifest['chunks']))

    def test_spine_order_toc_boundaries_and_outside_notes(self):
        self.assertEqual(self.manifest['resources'][0]['resource'], 'EPUB/Text/body.xhtml')
        self.assertTrue(any(not r['in_spine'] and r['resource'].endswith('notes.xhtml') for r in self.manifest['resources']))
        self.assertEqual(len(self.manifest['toc']), 4)
        self.assertTrue(any(c['title'] == '2. Espacement' for c in self.manifest['chunks']))
        blocks = epub.load_json(self.cache / 'resources/r0001.json')
        self.assertTrue(any('EPUB/Text/notes.xhtml#n1' in b['text'] for b in blocks))
        self.assertTrue(any('Situation | Action' in b['text'] for b in blocks))

    def test_ncx_epub2_navigation(self):
        source = fixture(self.root / 'epub2.epub', ncx=True)
        cache = self.root / 'epub2'
        epub.prepare(source, cache, 1000)
        self.assertEqual([x['label'] for x in epub.load_json(cache / 'manifest.json')['toc']], ['Rappel', 'Espacement'])

    def test_legacy_html_entities_without_fetching_a_dtd(self):
        source = self.root / 'entities.epub'
        with ZipFile(source, 'w') as archive:
            archive.writestr('Text/test.xhtml', '<html><body><p>M&eacute;moire&nbsp;et rappel &amp; pratique.</p></body></html>')
        book = epub.Book(source)
        try:
            blocks = list(epub.parse_blocks(book.xml('Text/test.xhtml'), 'Text/test.xhtml'))
            self.assertEqual(blocks[0]['text'], 'Mémoire et rappel & pratique.')
        finally:
            book.close()

    def test_resume_preserves_ledger_but_rejects_modified_chunks(self):
        (self.cache / 'analyses/demo.md').write_text('Passages lus et analysés.', encoding='utf-8')
        first = self.manifest['chunks'][0]['id']
        self.record([first])
        before = (self.cache / 'coverage.json').read_bytes()
        epub.prepare(self.source, self.cache, 1000)
        self.assertEqual(before, (self.cache / 'coverage.json').read_bytes())
        (self.cache / self.manifest['chunks'][0]['file']).write_text('altéré', encoding='utf-8')
        with self.assertRaises(ValueError):
            epub.prepare(self.source, self.cache, 1000)
        self.assertEqual(ledger.status(self.cache)['state'], 'partial')

    def test_done_requires_analysis_and_a_chapter(self):
        first = self.manifest['chunks'][0]['id']
        with self.assertRaises(ValueError):
            self.record([first])
        (self.cache / 'analyses/demo.md').write_text('Analyse.', encoding='utf-8')
        with self.assertRaises(ValueError):
            self.record([first], chapter=None)
        with self.assertRaises(ValueError):
            self.record(['absent'])
        with self.assertRaises(ValueError):
            self.record([first], state='excluded', reason=' ')

    def test_visuals_block_completion_and_changed_analysis_invalidates_it(self):
        (self.cache / 'analyses/demo.md').write_text('Analyse et vérification.', encoding='utf-8')
        self.record([c['id'] for c in self.manifest['chunks']])
        self.assertEqual(ledger.status(self.cache)['state'], 'partial')
        self.record([v['id'] for v in self.manifest['visuals']])
        self.assertEqual(ledger.status(self.cache)['state'], 'complete')
        (self.cache / 'analyses/demo.md').write_text('Analyse modifiée.', encoding='utf-8')
        self.assertEqual(ledger.status(self.cache)['state'], 'partial')

    def test_manifest_and_source_changes_are_detected(self):
        manifest = self.cache / 'manifest.json'
        original = manifest.read_bytes()
        manifest.write_bytes(original + b' ')
        with self.assertRaises(ValueError):
            ledger.status(self.cache)
        manifest.write_bytes(original)
        self.source.write_bytes(self.source.read_bytes() + b'changed')
        self.assertIn('Preserved EPUB missing or changed', ledger.status(self.cache)['problems'])

    def test_malformed_and_encrypted_resources_are_explicit_errors(self):
        for mode in ('broken', 'encrypted'):
            source = fixture(self.root / f'{mode}.epub', **{mode: True})
            cache = self.root / mode
            epub.prepare(source, cache, 1000)
            result = ledger.status(cache)
            self.assertEqual(result['state'], 'partial')
            self.assertTrue(any('extraction error' in error for error in result['problems']))

    def test_local_export_and_path_escape_rejection(self):
        epub.export(self.cache, 'EPUB/Images/schema.png')
        self.assertEqual(len(list((self.cache / 'assets').glob('*.png'))), 1)
        for member in ('../../outside', '/absolute', 'https://example.com/a.png'):
            with self.assertRaises((ValueError, KeyError)):
                epub.export(self.cache, member)


if __name__ == '__main__':
    unittest.main()
