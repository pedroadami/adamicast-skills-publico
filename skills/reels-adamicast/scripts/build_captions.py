"""Gera/enriquece paginas de legenda com tempo por palavra (destaque da palavra falada).

Entrada: transcript.json do faster-whisper (lista de segmentos com `words`: start/end/text/probability).

Modos:
  novo:       python build_captions.py --transcript transcript.json --timeline src/timeline.json
              Monta paginas (quebra por pausa/pontuacao, ~26 caracteres) e grava `pages` no timeline,
              preservando as outras chaves (scenes etc.).
  --enrich:   mantem o texto/tempo das paginas ja revisadas no timeline e so anexa `words`.
              Se o texto corrigido tiver outra contagem de palavras que o ASR, distribui o tempo
              da pagina pelo tamanho de cada palavra (aviso no console).

Cada pagina sai como {start, end, text, words:[{text, start, end}]}; Captions.tsx destaca a palavra ativa.
"""
import argparse, json, math, sys
from pathlib import Path

sys.stdout.reconfigure(encoding='utf-8')
ap = argparse.ArgumentParser()
ap.add_argument('--transcript', required=True)
ap.add_argument('--timeline', required=True, help='timeline.json do projeto (criado se nao existir)')
ap.add_argument('--enrich', action='store_true', help='preserva paginas existentes, so anexa words')
ap.add_argument('--chars', type=int, default=26, help='alvo de caracteres por pagina')
a = ap.parse_args()

rows = json.loads(Path(a.transcript).read_text(encoding='utf-8'))
words = [dict(text=w['text'].strip(), start=w['start'], end=w['end'], p=w.get('probability', 1)) for r in rows for w in r['words'] if w['text'].strip()]
tl_path = Path(a.timeline)
tl = json.loads(tl_path.read_text(encoding='utf-8')) if tl_path.exists() else {}
L = lambda ws: len(' '.join(x['text'] for x in ws))
low = [(round(w['start'], 2), w['text'], round(w['p'], 2)) for w in words if w['p'] < 0.6]
if low: print('baixa confianca (revisar por escuta):', low)


def build_pages():
    phrases, cur = [], []
    for w in words:
        if cur and w['start'] - cur[-1]['end'] > 0.6: phrases.append(cur); cur = []
        cur.append(w)
        if w['text'][-1] in '.,?!': phrases.append(cur); cur = []
    if cur: phrases.append(cur)
    merged = []
    for ph in phrases:
        if merged and (L(ph) < 10 or L(merged[-1]) < 10) and L(merged[-1] + ph) <= a.chars + 2 \
                and ph[0]['start'] - merged[-1][-1]['end'] < 0.6 and merged[-1][-1]['text'][-1] not in '.?!':
            merged[-1] = merged[-1] + ph
        else: merged.append(ph)
    chunks = []
    for ph in merged:
        n = math.ceil(L(ph) / a.chars)
        if n <= 1: chunks.append(ph); continue
        target, c = L(ph) / n, []
        for w in ph:
            if c and L(c) >= target * 0.85 and L(c + [w]) > target * 1.15: chunks.append(c); c = []
            c.append(w)
        chunks.append(c)
    pages = []
    for c in chunks:
        pg = dict(start=round(c[0]['start'], 2), end=round(c[-1]['end'], 2), text=' '.join(w['text'] for w in c),
                  words=[dict(text=w['text'], start=round(w['start'], 2), end=round(w['end'], 2)) for w in c])
        short = pg['end'] - pg['start'] < 0.45 or len(pg['text']) <= 4
        if short and pages and pg['start'] - pages[-1]['end'] < 0.6:
            pages[-1]['text'] += ' ' + pg['text']; pages[-1]['end'] = pg['end']; pages[-1]['words'] += pg['words']
        else: pages.append(pg)
    if len(pages) > 1 and len(pages[0]['text']) <= 4:
        p0 = pages.pop(0); pages[0]['text'] = p0['text'] + ' ' + pages[0]['text']; pages[0]['start'] = p0['start']; pages[0]['words'] = p0['words'] + pages[0]['words']
    for x, y in zip(pages, pages[1:]):
        x['end'] = y['start'] if y['start'] - x['end'] < 0.6 else round(x['end'] + 0.3, 2)
    pages[-1]['end'] = round(pages[-1]['end'] + 0.4, 2)
    return pages


def enrich(pages):
    for pg in pages:
        toks = pg['text'].split()
        asr = [w for w in words if pg['start'] <= (w['start'] + w['end']) / 2 < pg['end']]
        if len(asr) == len(toks):
            pg['words'] = [dict(text=t, start=round(w['start'], 2), end=round(w['end'], 2)) for t, w in zip(toks, asr)]
            continue
        print(f"aviso {pg['start']}s: {len(toks)} palavras no texto x {len(asr)} no ASR; tempo distribuido por tamanho")
        s = asr[0]['start'] if asr else pg['start']
        e = asr[-1]['end'] if asr else pg['end']
        total, acc, out = sum(len(t) + 1 for t in toks), 0, []
        for t in toks:
            w0 = s + (e - s) * acc / total; acc += len(t) + 1
            out.append(dict(text=t, start=round(w0, 2), end=round(s + (e - s) * acc / total, 2)))
        pg['words'] = out
    return pages


if a.enrich:
    if not tl.get('pages'): sys.exit('timeline sem pages; rode sem --enrich')
    tl['pages'] = enrich(tl['pages'])
else:
    tl['pages'] = build_pages()
tl_path.write_text(json.dumps(tl, ensure_ascii=False, indent=1), encoding='utf-8')
print(f"{len(tl['pages'])} paginas gravadas em {tl_path}")
