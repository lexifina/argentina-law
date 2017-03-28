"""Writes constitucion/notes.json (status of provisions and official notes on the text) and adds one line about it
to constitucion/README.md, then optionally commits.

    python -X utf8 tools/constitution/notes.py --src DIR [--commit]

Sources (read from DIR, downloaded when missing):
- infoleg804.htm: the official text as InfoLEG publishes it, inside Ley 24.430
  (https://servicios.infoleg.gob.ar/infolegInternet/anexos/0-4999/804/norma.htm): the law's title, dates and
  article 2 (the second part of article 77 included in the official text) are quoted as notes.
- csjn25386.html: the Supreme Court's press note of 28 March 2017 on «Schiffrin»
  (https://www.csjn.gov.ar/archivo-cij/nota-25386-...): quoted for the 1999 «Fayt» nullity of article 99(4),
  third paragraph, and its reversal.
Every quotation is cut from the source text by its first and last words; the script fails if one is not found.
--commit: one commit (Kind: documentation), author the Corte Suprema de Justicia de la Nación at an address that
cannot exist, dated noon in Buenos Aires on 2017-03-28 (the latest decision recorded); committer Lexifina, now.
"""
from __future__ import annotations

import argparse
import html
import json
import os
import re
import subprocess
import sys
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
C = ROOT / 'constitucion'
INFOLEG = 'https://servicios.infoleg.gob.ar/infolegInternet/anexos/0-4999/804/norma.htm'
CSJN = ('https://www.csjn.gov.ar/archivo-cij/nota-25386-La-Corte-Suprema--por-mayor-a--reconoci--las-facultades-de-'
        'la-Convenci-n-Constituyente-de-1994-y-restableci--el-l-mite-constitucional-de-75-a-os-de-edad-para-la-'
        'funci-n-judicial.html')
LINE = ('Estado y notas: notes.json registra la nulidad del artículo 99, inciso 4, párrafo tercero declarada en «Fayt» '
        '(1999) y dejada sin efecto en «Schiffrin» (28 de marzo de 2017), y las notas de la Ley 24.430 que ordena el '
        'texto oficial.')


def text_of(src: Path, name: str, url: str) -> str:
    f = src / name
    if not f.exists():
        with urllib.request.urlopen(urllib.request.Request(url, headers={'User-Agent': 'Mozilla/5.0'}),
                                    timeout=90) as r:
            f.write_bytes(r.read())
    b = f.read_bytes()
    try:
        t = b.decode('utf-8')
    except UnicodeDecodeError:
        t = b.decode('cp1252')
    t = re.sub(r'<script.*?</script>|<style.*?</style>', '', t, flags=re.S)
    return re.sub(r'\s+', ' ', html.unescape(re.sub(r'<[^>]+>', ' ', t))).strip()


def cut(text: str, start: str, end: str) -> str:
    i = text.index(start)
    return re.sub(r'\s+([.,;:])', r'\1', text[i:text.index(end, i) + len(end)])


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('--src', type=Path, required=True)
    ap.add_argument('--commit', action='store_true')
    a = ap.parse_args()
    inf = text_of(a.src, 'infoleg804.htm', INFOLEG)
    cs = text_of(a.src, 'csjn25386.html', CSJN)
    title = cut(inf, 'Ley Nº 24.430', 'Promulgada: Enero 3 de 1995.')
    art2 = cut(inf, 'ARTICULO 2º.-', 'del total de los miembros de las Cámaras".')
    fayt = cut(cs, 'Con este pronunciamiento, la Corte Suprema abandonó', 'para mantenerse en el cargo.')
    back = cut(cs, 'Al revocar la doctrina del caso', 'por la Corte Suprema de Justicia de la Nación.')
    data = {
        'status': [{
            'provision': 'Artículo 99, inciso 4, párrafo tercero',
            'state': 'annulled',
            'by': 'Corte Suprema de Justicia de la Nación, causa «Fayt» (Fallos 322:1616)',
            'date': '1999',
            'until': '2017-03-28',
            'until_by': 'Corte Suprema de Justicia de la Nación, causa «Schiffrin, Leopoldo Héctor c/ Poder Ejecutivo '
                        'Nacional», que abandonó la doctrina «Fayt» y devolvió la validez a la norma',
            'source': CSJN,
        }],
        'notes': [
            {'provision': 'Texto oficial (Ley 24.430)', 'note': title, 'source': INFOLEG},
            {'provision': 'Artículo 77, segunda parte (Ley 24.430, artículo 2)', 'note': art2, 'source': INFOLEG},
            {'provision': 'Artículo 99, inciso 4, párrafo tercero', 'note': f'{fayt} {back}', 'source': CSJN},
        ],
    }
    (C / 'notes.json').write_text(json.dumps(data, ensure_ascii=False, indent=2) + '\n', encoding='utf-8', newline='\n')
    readme = C / 'README.md'
    r = subprocess.run(['git', '-C', str(ROOT), 'show', 'HEAD:constitucion/README.md'], capture_output=True,
                       check=True).stdout.decode('utf-8')
    if LINE not in r:
        r = r.rstrip('\n') + '\n\n' + LINE + '\n'
    readme.write_text(r, encoding='utf-8', newline='\n')
    print('notes.json:', len(data['status']), 'status,', len(data['notes']), 'notes; quotations found: 4/4')
    if a.commit:
        env = dict(os.environ, GIT_AUTHOR_NAME='Corte Suprema de Justicia de la Nación',
                   GIT_AUTHOR_EMAIL='schiffrin-2017-03-28@csjn.gov.ar.invalid',
                   GIT_AUTHOR_DATE='2017-03-28T12:00:00-0300',
                   GIT_COMMITTER_NAME='Lexifina', GIT_COMMITTER_EMAIL='argentina-law@lexifina.com')
        env.pop('GIT_COMMITTER_DATE', None)
        msg = ('constitucion/notes.json: estado del artículo 99, inciso 4, y notas de la Ley 24.430\n\n'
               'La nulidad del artículo 99, inciso 4, párrafo tercero («Fayt», 1999) y su reversión («Schiffrin»,\n'
               '28 de marzo de 2017), y las notas de la Ley 24.430 que ordena el texto oficial.\n\n'
               'In-force: 2017-03-28\n'
               f'Source: {CSJN}\n'
               f'Source: {INFOLEG}\n'
               'Kind: documentation\n')
        subprocess.run(['git', '-C', str(ROOT), 'add', '--sparse', '--', 'constitucion/notes.json',
                        'constitucion/README.md', 'tools/constitution/notes.py'], check=True, env=env)
        subprocess.run(['git', '-C', str(ROOT), '-c', 'user.name=Lexifina', '-c', 'user.email=argentina-law@lexifina.com',
                        'commit', '-q', '-F', '-'], input=msg.encode('utf-8'), check=True, env=env)
    return 0


if __name__ == '__main__':
    sys.exit(main())
