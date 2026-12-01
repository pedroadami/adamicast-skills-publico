"""Folha de quadros: varios instantes de um video numa imagem so, cada um com o tempo escrito.

python folha_quadros.py --video previews/07_PREVIA.mp4 --out previews/folha.jpg --framing project/src/framing.json
python folha_quadros.py --video corte.mp4 --out folha.jpg --tempos 0.9,47,57.8

Sem --tempos: com --framing sai um quadro do meio de cada trecho de enquadramento (toda troca de layout ou de
quem fala aparece); sem nenhum dos dois, 12 quadros espalhados. Serve pra conferir geometria (rosto no centro,
cabeca inteira, vizinho, titulo, legenda). Nao prova quem fala.
"""
import argparse, json, subprocess, sys
from pathlib import Path
import cv2, numpy as np

sys.stdout.reconfigure(encoding='utf-8')
ap = argparse.ArgumentParser()
ap.add_argument('--video', required=True)
ap.add_argument('--out', type=Path, required=True)
ap.add_argument('--tempos', help='segundos separados por virgula')
ap.add_argument('--framing', type=Path, help='framing.json do projeto: um quadro por trecho')
ap.add_argument('--colunas', type=int, default=6)
a = ap.parse_args()

dur = float(subprocess.check_output(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', a.video], text=True))
if a.tempos: itens = [(float(t), '') for t in a.tempos.split(',')]
elif a.framing: itens = [((s['start'] + s['end']) / 2, s['layout']) for s in json.loads(a.framing.read_text(encoding='utf-8'))['segments']]
else: itens = [(dur * (i + .5) / 12, '') for i in range(12)]

tiles = []
for t, rotulo in itens:
    # ffmpeg em vez de cv2.VideoCapture: abre caminho com acento e busca o instante exato
    jpg = subprocess.run(['ffmpeg', '-v', 'error', '-ss', f'{t:.3f}', '-i', a.video, '-frames:v', '1', '-vf', "scale=w='if(gt(iw,ih),480,270)':h=-2",
                          '-f', 'image2pipe', '-c:v', 'mjpeg', '-'], capture_output=True).stdout
    if not jpg: sys.exit(f'FAIL: sem quadro em {t:.2f} s (video tem {dur:.2f} s)')
    img = cv2.imdecode(np.frombuffer(jpg, np.uint8), cv2.IMREAD_COLOR)
    cv2.rectangle(img, (0, 0), (img.shape[1], 26), (0, 0, 0), -1)
    cv2.putText(img, f'{t:.1f}s {rotulo}', (6, 19), cv2.FONT_HERSHEY_SIMPLEX, .6, (255, 255, 255), 1, cv2.LINE_AA)
    tiles.append(img)

cols = min(a.colunas, len(tiles))
vazio = np.zeros_like(tiles[0])
linhas = [np.hstack((tiles[i:i + cols] + [vazio] * cols)[:cols]) for i in range(0, len(tiles), cols)]
a.out.parent.mkdir(parents=True, exist_ok=True)
cv2.imencode('.jpg', np.vstack(linhas), [cv2.IMWRITE_JPEG_QUALITY, 85])[1].tofile(str(a.out))  # imwrite falha em caminho com acento no Windows
print(f'{len(tiles)} quadros -> {a.out}')
