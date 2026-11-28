"""Candidate list: national laws (InfoLEG open-data base, CC BY 4.0) whose only recorded modifiers are promulgation
decrees, so the original text is the whole record. Usage: python -I cands.py <base.csv> <modificadas.csv> <existing-slugs.txt> <out.json>"""
import csv, json, re, sys
csv.field_size_limit(10**9)
base, modf, exist, out = sys.argv[1:5]
have = set(open(exist, encoding='utf-8').read().split())
bad_mod = {}
okmod = re.compile(r'PROMULGA', re.I)
veto = re.compile(r'OBSERV|VETO|PARCIAL', re.I)
for x in csv.DictReader(open(modf, encoding='utf-8', newline='')):
    t = x['titulo_resumido'] or ''
    if not (okmod.search(t) and not veto.search(t)):
        bad_mod[x['id_norma_modificada']] = 1
skip = re.compile(r'PENSI[OÓ]N|GRACIABLE|CIUDADAN[OA]S? ILUSTRE|HOMENAJE|DESIGNA|ASCENSO|JUBILACI[OÓ]N|PERMISO PARA|ACEPTAR|CONDECORA|DONACI[OÓ]N DE', re.I)
res = []
for x in csv.DictReader(open(base, encoding='utf-8', newline='')):
    if x['tipo_norma'] != 'Ley' or not x['fecha_boletin'] or x['texto_actualizado']: continue
    if x['id_norma'] in bad_mod: continue
    if not re.fullmatch(r'\d{1,6}', x['numero_norma']): continue
    slug = 'ley-' + x['numero_norma']
    if slug in have: continue
    t = ' '.join([x['titulo_resumido'], x['titulo_sumario'], x['texto_resumido']])
    if skip.search(t): continue
    res.append(dict(id=x['id_norma'], num=x['numero_norma'], slug=slug, bo=x['fecha_boletin'], sanc=x['fecha_sancion'],
                    boletin=x['numero_boletin'], title=(x['titulo_resumido'] or x['titulo_sumario']).strip(), summary=x['texto_resumido'].strip()))
res.sort(key=lambda r: r['bo'], reverse=True)
# modern first (1984+), then older
res.sort(key=lambda r: r['bo'] < '1984')
json.dump(res, open(out, 'w', encoding='utf-8'), ensure_ascii=False)
print(len(res), res[0]['bo'], res[-1]['bo'])
