"""Cadastra voz e rosto de uma pessoa a partir de um trecho em que se sabe quem fala.

python cadastro.py --source "<pasta dos cortes brutos>/<convidado>/NN_<titulo>.mp4" --nome oculos --de 17 --ate 65 --rosto 2
python cadastro.py --source <outro bruto> --nome Apresentadora --rosto 1 --quadro 101 --fixo      (so o rosto; a voz veio de outro corte)

Voz e rosto podem vir de chamadas separadas (cada uma atualiza a sua parte); a pessoa so vale com as duas.

Voz: fala entre --de e --ate (segundos do BRUTO; projeto aparado: somar o --inicio). Guarda a voz dominante do
     trecho; interrupcao de outra pessoa cai fora. O script nao ouve: quem fala ali precisa ter sido confirmado
     por Pedro, ou so existir uma pessoa possivel (convidado unico).
Rosto: N-esimo rosto da esquerda pra direita no quadro --quadro (padrao: meio do trecho). Conferir o recorte salvo.
Destino: <pasta de cortes>/<convidado>/cadastro.json; com --fixo, _cadastro/fixos.json (Pedro e
a coapresentadora, valem em todo episodio). new_project.py entrega os dois ao enquadramento sozinho.
"""
import argparse, json, os, sys, time
from collections import Counter
from pathlib import Path
import cv2, numpy as np
from voice import MOD, load_pcm, speech_chunks, embed, dominant

sys.stdout.reconfigure(encoding='utf-8')
BASE = Path(os.environ.get('ADAMICAST_CORTES', 'cortes-verticais'))
ap = argparse.ArgumentParser()
ap.add_argument('--source', type=Path, required=True, help='bruto do corte (o mesmo do new_project.py)')
ap.add_argument('--nome', required=True)
ap.add_argument('--de', type=float); ap.add_argument('--ate', type=float)
ap.add_argument('--rosto', type=int, help='posicao da pessoa no quadro, da esquerda pra direita, comecando em 1')
ap.add_argument('--quadro', type=float, help='segundo do bruto em que a pessoa aparece (padrao: meio do trecho)')
ap.add_argument('--fixo', action='store_true', help='apresentador: grava em _cadastro/fixos.json')
ap.add_argument('--transcript', type=Path, help='padrao: transcript.json do projeto deste bruto')
a = ap.parse_args()
src = a.source.resolve(); ep = BASE / src.parent.name
out = BASE / '_cadastro/fixos.json' if a.fixo else ep / 'cadastro.json'
tr = a.transcript or ep / src.stem.split('_')[0] / 'transcript.json'
if not tr.exists(): sys.exit(f'FAIL: sem transcricao em {tr}; rode new_project.py antes')

novo, msg = {}, []
if a.de is not None and a.ate is not None:
    words = [w for r in json.loads(tr.read_text(encoding='utf-8')) for w in r['words'] if w['text'].strip() and a.de <= (w['start'] + w['end']) / 2 < a.ate]
    E, _ = embed(load_pcm(src), speech_chunks(words))
    if len(E) < 4: sys.exit(f'FAIL: pouca fala entre {a.de} e {a.ate} s ({len(E)} trechos; minimo 4, uns 8 s)')
    voz, coesao = dominant(E)
    if coesao < .5: print(f'AVISO: voz pouco coesa ({coesao:.2f}): trecho com vozes misturadas? Preferir trecho mais limpo')
    novo.update(voz=[round(float(v), 5) for v in voz], coesao=round(coesao, 2), origem_voz=dict(bruto=src.name, de=a.de, ate=a.ate))
    msg.append(f'voz de {len(E)} trechos (coesao {coesao:.2f})')
if a.rosto:
    q = a.quadro if a.quadro is not None else (a.de + a.ate) / 2
    cap = cv2.VideoCapture(str(src)); W, H = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH)), int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
    sw, sh = 960, round(960 * H / W); k = W / sw  # mesma escala do analyze_framing: impressoes comparaveis
    det = cv2.FaceDetectorYN.create(str(MOD / 'face_detection_yunet_2023mar.onnx'), '', (sw, sh), 0.6)
    rec = cv2.FaceRecognizerSF.create(str(MOD / 'face_recognition_sface_2021dec.onnx'), '')
    seen = []  # (rostos no quadro, quadro reduzido, rostos da esquerda pra direita)
    for t in np.linspace(q - 1.5, q + 1.5, 9):
        cap.set(cv2.CAP_PROP_POS_MSEC, max(0, t) * 1000); ok, fr = cap.read()
        if not ok: continue
        small = cv2.resize(fr, (sw, sh)); _, fs = det.detect(small)
        rs = sorted([r for r in ([] if fs is None else fs) if r[3] * k >= 0.045 * H], key=lambda r: r[0])
        seen.append((len(rs), small, rs))
    cap.release()
    n = Counter(s[0] for s in seen).most_common(1)[0][0] if seen else 0  # troca de camera perto do quadro: vale a contagem mais comum
    if n < a.rosto: sys.exit(f'FAIL: {n} rosto(s) no quadro {q:.1f} s; --rosto {a.rosto} nao existe. Escolher outro --quadro')
    feats = [rec.feature(rec.alignCrop(small, rs[a.rosto - 1])).ravel() for c, small, rs in seen if c == n]
    rosto = np.mean([f / np.linalg.norm(f) for f in feats], 0); rosto /= np.linalg.norm(rosto)
    _, small, rs = next(s for s in seen if s[0] == n); x, y, w, h = (int(v) for v in rs[a.rosto - 1][:4])
    out.parent.mkdir(parents=True, exist_ok=True); foto = out.with_name(f'cadastro-{a.nome}.jpg')
    cv2.imwrite(str(foto), small[max(0, y - h // 2):y + 2 * h, max(0, x - w):x + 2 * w])
    novo.update(rosto=[round(float(v), 5) for v in rosto], origem_rosto=dict(bruto=src.name, quadro=round(q, 1), rosto=a.rosto))
    msg.append(f'rosto {a.rosto} de {n} em {q:.1f} s (conferir a pessoa: {foto})')
if not novo: sys.exit('FAIL: informar --de/--ate (voz) e/ou --rosto')

todos = [p for f in (BASE / '_cadastro/fixos.json', ep / 'cadastro.json') if f.exists() for p in json.loads(f.read_text(encoding='utf-8'))]
for p in todos:  # a mesma voz ou o mesmo rosto em duas pessoas = cadastro trocado
    if p['nome'] == a.nome: continue
    if 'voz' in novo and 'voz' in p and float(np.dot(p['voz'], novo['voz'])) >= .6: print(f"AVISO: voz muito parecida com a de {p['nome']} ({np.dot(p['voz'], novo['voz']):.2f}): trecho errado?")
    if 'rosto' in novo and 'rosto' in p and float(np.dot(p['rosto'], novo['rosto'])) >= .363: print(f"AVISO: rosto igual ao de {p['nome']} ({np.dot(p['rosto'], novo['rosto']):.2f}): --rosto errado?")
people = json.loads(out.read_text(encoding='utf-8')) if out.exists() else []
eu = next((p for p in people if p['nome'] == a.nome), None)
if eu is None: eu = dict(nome=a.nome); people.append(eu)
eu.update(novo, data=time.strftime('%d/%m/%Y'))
out.parent.mkdir(parents=True, exist_ok=True); out.write_text(json.dumps(people, ensure_ascii=False), encoding='utf-8')
falta = '' if 'voz' in eu and 'rosto' in eu else ' | FALTA ' + ('rosto' if 'voz' in eu else 'voz') + ': a pessoa so entra no enquadramento com voz e rosto'
print(f"{a.nome}: {'; '.join(msg)} -> {out}{falta}")
