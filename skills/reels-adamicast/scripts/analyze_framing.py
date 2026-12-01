"""Enquadramento automatico: planos, rostos, quem fala e layout por trecho -> framing.json.

python analyze_framing.py --source public/source.mp4 --transcript transcript.json --out src/framing.json [--debug]

1. Planos: scdet do ffmpeg.
2. Rostos: YuNet a ~10 fps; trilhas por posicao dentro do plano; identidade entre planos/cameras por SFace.
3. Vozes: embedding WeSpeaker por trecho de fala (transcricao) + agrupamento -> voz A, B, C...
   Leitura de boca nao serve em podcast (microfone na frente, gente bebendo agua).
4. Voz -> pessoa: co-visibilidade e atividade sao hipoteses. Empate abstém (dividido);
   varios grupos de voz podem ser da mesma pessoa. --speaker-map calibra apos revisar audio+video.
   Com --cadastro (scripts/cadastro.py: voz e rosto confirmados) nada disso e hipotese: cada trecho de fala vai pra
   voz cadastrada mais parecida e cada rosto pro cadastro; trecho indeciso fica sem dono (dividido).
5. Layout por trecho (regras de Pedro, 14/10/2026):
   - plano com 1 pessoa: solo nela;
   - alguem do plano fala por >= --solo-min s: solo nele (centrado no rosto);
   - troca rapida, voz de fora do plano ou reacao: dividido (2 paineis 1080x960; 3-4 pessoas = 2 grupos por posicao).
   Corte seco entre layouts; nenhum trecho menor que --min-seg s.
Crops em pixels da fonte, fixos por trecho (mediana do rosto). `topo` = pessoa principal num painel 1080x960.
Selo/marca d'agua fixa da fonte: --avoid x,y,w,h; a janela foge dele sem cortar cabeca (aproxima ate 25% se precisar).
Limite: heuristica. Associacao com margem baixa sai marcada em `avisos`; conferir os quadros indicados.
"""
import argparse, json, re, subprocess, sys
from pathlib import Path
import cv2, numpy as np
from framing_rules import assign_voices, match_voices, merge_short, crop_window, clamp_box
from voice import load_pcm, speech_chunks, embed

sys.stdout.reconfigure(encoding='utf-8')
ap = argparse.ArgumentParser()
ap.add_argument('--source', required=True)
ap.add_argument('--transcript', required=True)
ap.add_argument('--out', required=True)
ap.add_argument('--solo-min', type=float, default=2.5)
ap.add_argument('--min-seg', type=float, default=1.5)
ap.add_argument('--solo-max', type=float, default=12, help='solo mais longo que isso, com mais gente no plano, ganha trechos divididos')
ap.add_argument('--respiro', type=float, default=4, help='duracao aproximada de cada trecho dividido inserido')
ap.add_argument('--voice-threshold', type=float, default=0.35, help='similaridade minima pra juntar trechos na mesma voz')
ap.add_argument('--avoid', action='append', default=[], metavar='x,y,w,h', help='selo/marca fixa na fonte (pixels); repetir para varios. Medir num quadro.')
ap.add_argument('--speaker-map', type=Path, help='JSON de calibracao deste corte: shots, voices e turns; ver references/enquadramento-qa.md')
ap.add_argument('--cadastro', action='append', default=[], type=Path, help='cadastro de voz e rosto (scripts/cadastro.py); repetir: fixos + episodio. Com cadastro, quem fala vem dele, nao da heuristica')
ap.add_argument('--debug', action='store_true')
a = ap.parse_args()
MOD = Path(__file__).resolve().parent.parent / 'assets/modelos'
avisos = []
calibration = json.loads(a.speaker_map.read_text(encoding='utf-8-sig')) if a.speaker_map else {}
known = [p for f in a.cadastro for p in json.loads(f.read_text(encoding='utf-8')) if 'voz' in p and 'rosto' in p]  # pessoa k do cadastro = pid k = voz k

cap = cv2.VideoCapture(a.source)
FPS = cap.get(cv2.CAP_PROP_FPS); N = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
W, H = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH)), int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
DUR = N / FPS; STEP = max(1, round(FPS / 10))

# 1. planos
log = subprocess.run(['ffmpeg', '-hide_banner', '-i', a.source, '-vf', 'scdet=threshold=10', '-an', '-f', 'null', '-'], capture_output=True, text=True, errors='replace').stderr
cuts = sorted({round(float(x), 3) for x in re.findall(r'lavfi\.scd\.time:\s*([\d.]+)', log)})
bounds = [0.0] + [c for c in cuts if 0.3 < c < DUR - 0.3] + [DUR]
shots = list(zip(bounds, bounds[1:]))
shot_of = lambda t: next(i for i, (s, e) in enumerate(shots) if t < e or i == len(shots) - 1)

# 2. rostos, atividade do rosto, identidade
sw, sh = 960, round(960 * H / W); k = W / sw
det = cv2.FaceDetectorYN.create(str(MOD / 'face_detection_yunet_2023mar.onnx'), '', (sw, sh), 0.6)
rec = cv2.FaceRecognizerSF.create(str(MOD / 'face_recognition_sface_2021dec.onnx'), '')
tracks = [[] for _ in shots]  # por plano: {cx, boxes, act{t}, feats -> feat}
prevg, i = None, 0
while cap.grab():
    if i % STEP == 0:
        _, f = cap.retrieve(); t = i / FPS; si = shot_of(t)
        small = cv2.resize(f, (sw, sh)); _, fs = det.detect(small)
        g = cv2.cvtColor(small, cv2.COLOR_BGR2GRAY).astype(np.float32)
        same = prevg is not None and shot_of(t - STEP / FPS) == si
        rs = [r for r in ([] if fs is None else fs) if r[3] * k >= 0.045 * H]  # rosto minusculo = boneco/quadro; central tem rosto pequeno de verdade
        cxs = sorted(float(r[0] + r[2] / 2) for r in rs)
        for r in rs:
            x, y, w, h = (float(v) for v in r[:4])
            c0 = x + w / 2; lo = max([c for c in cxs if c < c0 - 1], default=-1e9); hi = min([c for c in cxs if c > c0 + 1], default=1e9)
            cx = (x + w / 2) * k
            cyy = (y + h / 2) * k  # rastreio em 2D: no plano central um apresentador fica na frente do outro, mesma coluna
            tr = tracks[si]; q = min(tr, key=lambda q: np.hypot(q['cx'] - cx, q['cy'] - cyy), default=None)
            if q is None or np.hypot(q['cx'] - cx, q['cy'] - cyy) > w * k * 0.8:
                q = dict(cx=cx, cy=cyy, boxes=[], act={}, feats=[]); tr.append(q)
            q['boxes'].append((x * k, y * k, w * k, h * k))
            q['cx'] = float(np.median([b[0] + b[2] / 2 for b in q['boxes']])); q['cy'] = float(np.median([b[1] + b[3] / 2 for b in q['boxes']]))
            if same:  # mesma caixa nos dois quadros: tremida do detector nao vira movimento
                def reg(a0, a1, b0=.15, b1=.85):
                    # corpo/maos so ate o meio do caminho pro vizinho: gesto do outro nao conta
                    ys, ye = max(0, int(y + a0 * h)), min(sh, int(y + a1 * h))
                    xs, xe = max(0, int(x + b0 * w), int((lo + c0) / 2)), min(sw, int(x + b1 * w), int((hi + c0) / 2))
                    return np.abs(g[ys:ye, xs:xe] - prevg[ys:ye, xs:xe]).mean() if ye > ys and xe > xs else 0.0
                # rosto (boca menos testa) + corpo/maos abaixo do rosto: quem explica gesticula; microfone esconde a boca
                q['act'][round(t, 2)] = (float(reg(.6, 1.0) - reg(.15, .45)), float(reg(1.2, 3.2, -1.3, 2.3)))
            if len(q['boxes']) % 5 == 1:  # identidade = media de varios quadros: um quadro ruim (perfil, resto da camera anterior no inicio do bruto) nao decide
                fe = rec.feature(rec.alignCrop(small, r)).ravel(); q['feats'].append(fe / np.linalg.norm(fe))
        prevg = g
    i += 1
cap.release()
overlays = [tuple(float(v) for v in o.split(',')) for o in a.avoid]
for si, (s, e) in enumerate(shots):
    n = max(1, round((e - s) * FPS / STEP))
    tracks[si] = sorted([q for q in tracks[si] if len(q['boxes']) >= 0.4 * n], key=lambda q: q['cx'])
    for q in tracks[si]: m = np.mean(q['feats'], 0); q['feat'] = m / np.linalg.norm(m)

# identidade global: SFace cosseno >= 0.363 = mesma pessoa
persons = [[np.array(p['rosto'], np.float32)] for p in known]  # feats
face_sims = lambda q: [float(np.mean([q['feat'] @ f for f in fs])) for fs in persons]
for tr in tracks:
    used = set()  # two people visible together cannot share one identity
    for q in (sorted(tr, key=lambda q: -max(face_sims(q), default=0)) if known else tr):  # cadastro: rosto mais parecido escolhe primeiro
        sims = [s if pid not in used else -1.0 for pid, s in enumerate(face_sims(q))]
        if a.debug and known: print(f"rosto x={q['cx']:.0f} n={len(q['boxes'])}:", ' '.join(f"{p['nome']} {s:.2f}" for p, s in zip(known, face_sims(q))))
        if sims and max(sims) >= 0.363:
            q['pid'] = int(np.argmax(sims))
            if q['pid'] >= len(known): persons[q['pid']].append(q['feat'])  # rosto cadastrado fica fixo
        else: q['pid'] = len(persons); persons.append([q['feat']])
        used.add(q['pid'])
# IDs are local to this clip. Override mistaken cross-camera matches after review.
for shot, pids in calibration.get('shots', {}).items():
    tr = tracks[int(shot)]
    if len(pids) != len(tr) or len(set(pids)) != len(pids) or any(type(p) is not int or p < 0 for p in pids):
        raise ValueError(f'shots[{shot}]: IDs distintos, nao negativos, um por track (ordem x)')
    for q, pid in zip(tr, pids): q['pid'] = pid

# 3. vozes
rows = json.loads(Path(a.transcript).read_text(encoding='utf-8'))
words = [dict(text=w['text'].strip(), start=w['start'], end=w['end']) for r in rows for w in r['words'] if w['text'].strip()]
E, ok_chunks = embed(load_pcm(a.source), speech_chunks(words))
if known:  # voz cadastrada: cada trecho vai pra pessoa mais parecida; indeciso fica num grupo sem dono (dividido)
    lab = match_voices(E, [p['voz'] for p in known])
    gap = lambda i, j: ok_chunks[j][0]['start'] - ok_chunks[i][-1]['end']
    for j in range(1, len(lab) - 1):  # indeciso entre dois trechos colados da mesma pessoa herda dela
        if lab[j] < 0 and lab[j - 1] >= 0 and lab[j - 1] == lab[j + 1] and gap(j - 1, j) < 1 and gap(j, j + 1) < 1: lab[j] = lab[j - 1]
    cl = [[j for j in range(len(E)) if lab[j] == k] for k in range(len(known))] + [[j for j in range(len(E)) if lab[j] < 0]]
else:
    S = E @ E.T; cl = [[j] for j in range(len(E))]
    while len(cl) > 1:  # aglomerativo, ligacao media
        v, (p, q) = max((S[np.ix_(cl[p], cl[q])].mean(), (p, q)) for p in range(len(cl)) for q in range(p + 1, len(cl)))
        if v < a.voice_threshold: break
        cl[p] += cl[q]; cl.pop(q)
    cl.sort(key=len, reverse=True)
for vid, c in enumerate(cl):
    for j in c:
        for w in ok_chunks[j]: w['voice'] = vid
for j, w in enumerate(words):  # trecho curto sem embedding herda a voz vizinha mais proxima
    if 'voice' not in w:
        nb = min((x for x in words if 'voice' in x), key=lambda x: abs(x['start'] - w['start']), default=None)
        w['voice'] = nb['voice'] if nb else 0
    w['shot'] = shot_of((w['start'] + w['end']) / 2)
NV = len(cl)

# 4. voz -> pessoa
NP = max(max((q['pid'] for tr in tracks for q in tr), default=-1) + 1, len(known))
seen = np.zeros((NV, NP)); motion = np.zeros((NV, NP)); tot = np.zeros(NV)
for w in words:
    d = w['end'] - w['start']; tot[w['voice']] += d
    for q in tracks[w['shot']]:
        seen[w['voice'], q['pid']] += d
# movimento por pessoa (todas as cameras juntas): durante a voz v x durante as outras vozes/silencio
vt = [(w['start'] - .1, w['end'] + .1, w['voice']) for w in words]
voice_at = lambda t: next((v for a0, a1, v in vt if a0 <= t <= a1), None)
per = {}
for tr in tracks:
    for q in tr:
        for t, x in q['act'].items(): per.setdefault(q['pid'], []).append((voice_at(t), x))
for p, rows_ in per.items():
    allv = np.array([x for _, x in rows_]); sd = allv.std(0) + 1e-3
    for v in range(NV):
        ins = np.array([x for vv, x in rows_ if vv == v]); out = np.array([x for vv, x in rows_ if vv != v])
        if len(ins) >= 5 and len(out) >= 5: motion[v, p] = float(((np.median(ins, 0) - np.median(out, 0)) / sd).sum())
# Co-visibilidade/atividade sugerem identidade; empate abstem, revisao audiovisual confirma.
score = seen / np.maximum(tot[:, None], 1e-6) + 0.3 * np.tanh(motion)
assign = {k: k for k in range(len(known))} if known else assign_voices(score, tot)  # co-visibilidade/movimento so sem cadastro
for voice, pid in calibration.get('voices', {}).items():
    v = int(voice)
    if not 0 <= v < NV or (pid is not None and (type(pid) is not int or not 0 <= pid < NP)):
        raise ValueError(f'voices[{voice}]: voz/pessoa inexistente neste corte')
    if pid is None: assign.pop(v, None)
    else: assign[v] = pid
for v in range(NV):
    if v not in assign and tot[v] > 0:
        avisos.append(f'{tot[v]:.0f} s de fala sem voz cadastrada reconhecida (sobreposta, risada ou pessoa sem cadastro): ficam em dividido' if known
                      else f'voz {v} sem pessoa confirmada; manter grupo e conferir audio+video')
for turn in calibration.get('turns', []):
    if not 0 <= turn['start'] < turn['end'] <= DUR or (turn['person'] is not None and not 0 <= turn['person'] < NP):
        raise ValueError('turns: intervalo/pessoa invalido')
for w in words:
    p = assign.get(w['voice'])
    for turn in calibration.get('turns', []):
        if turn['start'] <= (w['start'] + w['end']) / 2 < turn['end']: p = turn['person']
    idx = [j for j, q in enumerate(tracks[w['shot']]) if q['pid'] == p]
    w['spk'] = idx[0] if idx else 'off'

# Expose actual voice/visual decisions so calibration can target audible intervals.
speech = []
for w in words:
    si, slot = w['shot'], w['spk']
    person = tracks[si][slot]['pid'] if slot != 'off' else None
    if (speech and speech[-1]['voice'] == w['voice'] and speech[-1]['person'] == person
            and speech[-1]['shot'] == si and w['start'] - speech[-1]['end'] <= .35):
        speech[-1]['end'] = w['end']
    else:
        speech.append(dict(start=w['start'], end=w['end'], voice=w['voice'], person=person, shot=si))

# 5. layout por trecho
MIN_H_SOLO, MIN_H_PANEL = 600, 480  # janela minima na fonte: limita ampliacao (nitidez)
def clampbox(x, y, w, h):
    return clamp_box(x, y, w, h, width=W, height=H)

def window(boxes, others, aspect, face_frac, min_h, solo=False):
    return crop_window(boxes, others, aspect, face_frac, min_h, solo,
                       width=W, height=H, overlays=overlays, warnings=avisos)
med = lambda q: tuple(float(np.median([x[j] for x in q['boxes']])) for j in range(4))
solo_win = lambda b, others: window([b], others, 1080 / 1920, 0.24, MIN_H_SOLO, solo=True)
panel_win = lambda bs, others: window(bs, others, 1080 / 960, 0.21 if len(bs) == 1 else 0.21, MIN_H_PANEL)

segments = []
for si, (s, e) in enumerate(shots):
    tr = tracks[si]
    if not tr:
        segments.append(dict(start=round(s, 3), end=round(e, 3), layout='solo', speaker=None, people=0, panels=[clampbox(W / 2 - H * 0.28125, 0, H * 0.5625, H)], topo=clampbox(W / 2 - H * 0.5625, 0, H * 1.125, H))); continue
    boxes = [med(q) for q in tr]; ws = [w for w in words if w['shot'] == si]
    runs = []
    for w in ws:
        lab = 0 if len(tr) == 1 else w['spk']
        if runs and runs[-1][2] == lab: runs[-1][1] = w['end']
        else: runs.append([w['start'], w['end'], lab])
    if not runs: runs = [[s, e, 0 if len(tr) == 1 else 'off']]
    plan = [[r0, r1, f'solo{lab}' if lab != 'off' and (len(tr) == 1 or r1 - r0 >= a.solo_min) else 'stack'] for r0, r1, lab in runs]
    plan[0][0] = s; plan[-1][1] = e
    for p, q in zip(plan, plan[1:]): p[1] = q[0] = round((p[1] + q[0]) / 2, 3)
    merged = merge_short(plan, a.min_seg)
    talk = [sum(w['end'] - w['start'] for w in ws if w['spk'] == j) for j in range(len(tr))]
    main = int(np.argmax(talk)) if any(talk) else 0
    if len(tr) >= 2:  # convidado falando muito: alterna solo e dividido em fim de frase (pedido de Pedro, 14/10/2026)
        fins = [w['end'] for w in ws if w['text'][-1] in '.?!,']
        alt = []
        for p0, p1, lay in merged:
            if not lay.startswith('solo') or p1 - p0 <= a.solo_max: alt.append([p0, p1, lay]); continue
            cur = p0
            while True:
                b0 = next((f for f in fins if f >= cur + a.solo_max * .66 and f <= p1 - a.respiro - 4), None)
                if b0 is None: break
                b1 = next((f for f in fins if b0 + a.respiro * .8 <= f <= b0 + a.respiro * 1.5), None)
                if b1 is None:  # frase sem pausa: corta no fim de palavra mais perto do alvo
                    b1 = min((w['end'] for w in ws if w['end'] > b0), key=lambda x: abs(x - b0 - a.respiro), default=b0 + a.respiro)
                if b1 > p1 - 4: break
                alt += [[cur, b0, lay], [b0, b1, 'stack']]; cur = b1
            alt.append([cur, p1, lay])
        merged = alt
    for p0, p1, lay in merged:
        if lay.startswith('solo'):
            j = int(lay[4:]); pan = [solo_win(boxes[j], [b for b in boxes if b != boxes[j]])]
        else:
            j = main
            if len(tr) == 2:
                grupos = [[b] for b in boxes]
                if main == 1: grupos.reverse()  # quem mais fala no plano fica em cima
            else:  # plano central: lado direito (convidados) em cima, esquerdo (apresentadores) embaixo
                gaps = [boxes[i + 1][0] - (boxes[i][0] + boxes[i][2]) for i in range(len(boxes) - 1)]
                cut = int(np.argmax(gaps)) + 1  # maior vao horizontal separa os dois lados da mesa
                grupos = [boxes[cut:], boxes[:cut]]
            pan = [panel_win(gp, [b for b in boxes if b not in gp]) for gp in grupos]
        segments.append(dict(start=round(p0, 3), end=round(p1, 3), layout='solo' if lay.startswith('solo') else 'stack',
                             speaker=tr[j]['pid'] if lay.startswith('solo') else None, people=len(tr), panels=pan,
                             topo=panel_win([boxes[j]], [b for b in boxes if b != boxes[j]])))

out = dict(source=dict(width=W, height=H, fps=FPS, duration=round(DUR, 3)),
           voices={str(v): dict(person=assign.get(v), seconds=round(float(tot[v]), 1),
                    scores=[round(float(x), 3) for x in score[v]],
                    method='manual' if str(v) in calibration.get('voices', {}) else 'cadastro' if v < len(known) else 'heuristic') for v in range(NV)},
           people={str(k): p['nome'] for k, p in enumerate(known)},
           review=dict(status='cadastro_voz_rosto' if known else 'pending_audio_visual_review', cadastro=[str(f) for f in a.cadastro], calibration=str(a.speaker_map) if a.speaker_map else None),
           shots=[dict(start=round(s, 3), end=round(e, 3), people=[q['pid'] for q in tr],
                       faces=[dict(person=q['pid'], box=[round(x, 1) for x in med(q)]) for q in tr]) for (s, e), tr in zip(shots, tracks)],
           speech=speech, overlays=[[round(v) for v in o] for o in overlays], segments=segments, avisos=list(dict.fromkeys(avisos)))
Path(a.out).write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding='utf-8')
print('vozes:', {v: (assign.get(v), round(float(tot[v]), 1)) for v in range(NV)}, '| planos:', [(round(s, 2), [q['pid'] for q in tr]) for (s, e), tr in zip(shots, tracks)])
for sg in segments: print(f"{sg['start']:7.2f}-{sg['end']:7.2f} {sg['layout']:5} pessoas={sg['people']} falante={sg['speaker']}")
for x in out['avisos']: print('AVISO:', x)
if a.debug: print('score voz x pessoa:\n', np.round(score, 2))
