"""Writes the American Declaration of the Rights and Duties of Man (Bogotá, 1948) into a law repository as a
reference text, and optionally commits it.

    python -X utf8 tools/constitution/adrdm.py --src DIR [--named-by "..."] [--commit SLUG]

What it does
1. Source: the Spanish text as published by the Suprema Corte de Justicia de la Provincia de Buenos Aires
   (URL below; the Organization of American States' own pages answer automated requests with an error).
   Hyphens left from a printed edition's line ends ("corres-" / "pondencia", "pro- tección") are joined.
   It is read from DIR/adrdm_scba.htm, downloaded when missing.
2. Writes international/american-declaration-of-the-rights-and-duties-of-man/: preamble.md (the considerations,
   the resolution and the preamble), capitulo-1.md and capitulo-2.md (chapter headings) and one file per article
   (art-NNN.md, "# Artículo <roman>." then the text and the article's heading, in the order the source prints them;
   the page breaks a paragraph at each line break), plus README.md.
3. Checks that the files, read in order, equal the source blocks after whitespace normalisation ("N/N match") and
   that articles I to XXXVIII are all there. If DIR/adrdm_scjn.txt exists (pdftotext of the Inter-American
   Commission's "Documentos básicos" scan as published by the Mexican Supreme Court, URL below), also reports for
   how many articles every word of four or more letters also occurs in that copy.
4. --commit SLUG: one commit, Kind: reference. Author: the Ninth International Conference of American States,
   dated 1970-01-01 noon (adopted in Bogotá in 1948; dates before 1970 are clamped, the true date, 2 May 1948, is
   in the trailer); committer Lexifina <SLUG-law@lexifina.com>, dated now.
"""
from __future__ import annotations

import argparse
import os
import re
import subprocess
import sys
import urllib.request
from html.parser import HTMLParser
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
FOLDER = ROOT / 'international' / 'american-declaration-of-the-rights-and-duties-of-man'
URL = 'https://www.scba.gov.ar/informacion/legislacion/daddh.htm'
CHECK_URL = 'https://www.scjn.gob.mx/sites/default/files/instrumentos_internacionales/documento/2016-11/DADD_0.pdf'
TITLE = 'Declaración Americana de los Derechos y Deberes del Hombre'


class Blocks(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.blocks: list[str] = []
        self.cur: list[str] | None = None

    def flush(self):
        text = re.sub(r'\s+', ' ', ''.join(self.cur or [])).strip()
        if text:
            self.blocks.append(text)
        self.cur = None

    def handle_starttag(self, tag, attrs):
        if tag in ('p', 'h1', 'h2', 'h3', 'li', 'br'):
            if self.cur is not None:
                self.flush()
            self.cur = []

    def handle_endtag(self, tag):
        if tag in ('p', 'h1', 'h2', 'h3', 'li') and self.cur is not None:
            self.flush()

    def handle_data(self, data):
        if self.cur is not None:
            self.cur.append(data)


ROMAN = {'I': 1, 'V': 5, 'X': 10, 'L': 50}


def from_roman(s: str) -> int:
    total = 0
    for i, ch in enumerate(s):
        v = ROMAN[ch]
        total += -v if i + 1 < len(s) and ROMAN[s[i + 1]] > v else v
    return total


ART = re.compile(r'^Artículo ([IVXL]+)\.$')


def source_blocks(page: str) -> list[str]:
    # The page's HTML keeps the hyphens of a printed edition at line ends ("corres-<newline>pondencia"); a hyphen
    # at the end of an HTML source line followed by a lower-case letter is such a break and is joined.
    page = re.sub(r'([a-záéíóúñü])-[ \t]*\r?\n\s*([a-záéíóúñü])', r'\1\2', page)
    # the same breaks left inside a line, "pro- tección": a lower-case letter, hyphen, at most one space, lower-case letter ("corres-pondencia" too; the text has no real hyphenated words)
    page = re.sub(r'([a-záéíóúñü])- ?([a-záéíóúñü]|&[a-z]acute;)', r'\1\2', page)
    p = Blocks()
    p.feed(page)
    bl = p.blocks
    a = bl.index('CONSIDERANDO:')
    last = max(i for i, b in enumerate(bl) if b.startswith('Artículo XXXVIII'))
    return bl[a:last + 3]  # number, text, heading


def split(bl: list[str]) -> list[tuple[str, list[str]]]:
    units: list[tuple[str, list[str]]] = [('preamble', [])]
    chapter = 0
    for b in bl:
        m = ART.match(b)
        if b.upper().startswith('CAPITULO') or b.upper().startswith('CAPÍTULO'):
            chapter += 1
            units.append((f'capitulo-{chapter}', ['# ' + b]))
        elif m:
            units.append((f'art-{from_roman(m.group(1)):03d}', ['# ' + b]))
        else:
            units[-1][1].append(b)
    return units


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('--src', type=Path, required=True)
    ap.add_argument('--named-by', default='')
    ap.add_argument('--commit', metavar='SLUG')
    a = ap.parse_args()
    saved = a.src / 'adrdm_scba.htm'
    if not saved.exists():
        with urllib.request.urlopen(urllib.request.Request(URL, headers={'User-Agent': 'Mozilla/5.0'}), timeout=60) as r:
            saved.write_bytes(r.read())
    bl = source_blocks(saved.read_text(encoding='utf-8'))
    units = split(bl)
    FOLDER.mkdir(parents=True, exist_ok=True)
    for name, lines in units:
        (FOLDER / f'{name}.md').write_text('\n\n'.join(lines) + '\n', encoding='utf-8', newline='\n')
    named = f' The constitution names it in {a.named_by}.' if a.named_by else ''
    (FOLDER / 'README.md').write_text(
        f'# {TITLE}\n\nReference text named by the constitution.{named} Adopted by the Ninth International Conference '
        f'of American States, Bogotá, 1948.\n\nText (Spanish) as published by the Suprema Corte de Justicia de la '
        f'Provincia de Buenos Aires: {URL}; compared with the Inter-American Commission on Human Rights\' '
        f'"Documentos básicos" as published by the Suprema Corte de Justicia de la Nación of Mexico: {CHECK_URL}. '
        f'In this source each article\'s heading follows its text.\n\nFiles: preamble.md, capitulo-1.md '
        f'(rights), art-001.md to art-028.md, capitulo-2.md (duties), art-029.md to art-038.md.\n',
        encoding='utf-8', newline='\n')
    ok, got = 0, []
    for name, lines in units:
        fb = [re.sub(r'^# ', '', t) for t in (FOLDER / f'{name}.md').read_text(encoding='utf-8').strip('\n').split('\n\n')]
        ok += fb == [re.sub(r'^# ', '', l) for l in lines]
        got.extend(fb)
    arts = sorted(int(n[4:]) for n, _ in units if n.startswith('art-'))
    good = ok == len(units) and got == bl and arts == list(range(1, 39))
    print(f'files: {ok}/{len(units)} match; blocks equal: {got == bl}; articles {len(arts)}')
    chk = a.src / 'adrdm_scjn.txt'
    if chk.exists():
        other = set(re.findall(r'\w{4,}', chk.read_text(encoding='utf-8').lower()))
        full = 0
        for name, lines in units:
            if name.startswith('art-'):
                words = set(re.findall(r'\w{4,}', ' '.join(lines[1:]).lower()))
                full += words <= other
        print(f'cross-check: {full}/{len(arts)} articles with every word also in the second copy')
    if not good:
        return 1
    if a.commit:
        env = dict(os.environ, GIT_AUTHOR_NAME='Ninth International Conference of American States',
                   GIT_AUTHOR_EMAIL='american-declaration-1948@oas.org.invalid',
                   GIT_AUTHOR_DATE='1970-01-01T12:00:00+0000',
                   GIT_COMMITTER_NAME='Lexifina', GIT_COMMITTER_EMAIL=f'{a.commit}-law@lexifina.com')
        env.pop('GIT_COMMITTER_DATE', None)
        msg = (f'{TITLE}: reference text\n\n'
               f'{TITLE} (Bogotá, 1948), Spanish text as published by the Suprema Corte de Justicia de la\n'
               f'Provincia de Buenos Aires, under international/ as a reference text named by the constitution.\n\n'
               f'In-force: 1948-05-02\n'
               f'In-force-basis: adopted by the Ninth International Conference of American States on 2 May 1948; '
               f'author date clamped to 1970-01-01\n'
               f'Source: {URL}\n'
               f'Kind: reference\n')
        subprocess.run(['git', '-C', str(ROOT), 'add', '--sparse', '--', FOLDER.relative_to(ROOT).as_posix(),
                        'tools/constitution/adrdm.py'], check=True, env=env)
        subprocess.run(['git', '-C', str(ROOT), '-c', 'user.name=Lexifina', '-c',
                        f'user.email={a.commit}-law@lexifina.com', 'commit', '-q', '-F', '-'],
                       input=msg.encode('utf-8'), check=True, env=env)
    return 0


if __name__ == '__main__':
    sys.exit(main())
