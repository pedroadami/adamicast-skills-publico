"""Cria (ou atualiza) o projeto de um corte vertical a partir do bruto, pronto pra still/render.

python new_project.py --source "<pasta dos cortes brutos>/<convidado>/NN_<titulo>.mp4" --id Corte10 \
    --titulo "Navegada nao e\\nrobotica" --kicker "CIRURGIA DE COLUNA" \
    --avoid 1700,10,200,110 --avoid 0,820,250,260

Pasta de trabalho: <pasta de cortes>/<pasta do convidado>/<NN>/ (projeto, transcricao, previews).
Passos: copia o modelo (assets/template) sem sobrescrever o que ja foi editado, liga node_modules da base comum,
copia fonte e logo, transcreve (se ainda nao), monta legendas com tempo por palavra e roda o enquadramento automatico.
Depois: escolher apoios/titulo em project/src/corte.json, conferir stills e exportar com o comando impresso no fim.
"""
import argparse, hashlib, json, os, shutil, subprocess, sys, time
from pathlib import Path

sys.stdout.reconfigure(encoding='utf-8')
SK = Path(__file__).resolve().parent.parent
BASE = Path(os.environ.get('ADAMICAST_CORTES', 'cortes-verticais'))
ap = argparse.ArgumentParser()
ap.add_argument('--source', type=Path, required=True)
ap.add_argument('--id', required=True, help='id da composicao Remotion, sem espaco (ex.: Corte10)')
ap.add_argument('--titulo', default='', help='titulo de abertura; \\n quebra linha. Vazio = sem titulo')
ap.add_argument('--kicker', default='')
ap.add_argument('--titulo-ate', type=float, default=3.0)
ap.add_argument('--avoid', action='append', default=[], metavar='x,y,w,h', help='omitido em projeto existente = repete os selos do enquadramento anterior')
ap.add_argument('--refazer-enquadramento', action='store_true')
ap.add_argument('--speaker-map', type=Path, help='calibracao de voz/pessoa deste corte')
ap.add_argument('--inicio', type=float, help='apara o comeco do bruto (s): fragmento solto, "e", "o", "hum" sem sentido. '
                'Sem --inicio nem --fim, projeto ja aparado repete o aparo anterior; --inicio 0 desfaz')
ap.add_argument('--fim', type=float, help='apara o fim do bruto (s): frase interrompida que nao fecha a ideia')
a = ap.parse_args()

src = a.source.resolve()
num = src.stem.split('_')[0]
work = BASE / src.parent.name / num; proj = work / 'project'
deliver = src.parent / 'verticais' / f'{src.stem} - vertical.mp4'  # nome do bruto, mesmo aparado
(proj / 'public').mkdir(parents=True, exist_ok=True)
for f in (SK / 'assets/template').rglob('*'):
    dst = proj / f.relative_to(SK / 'assets/template')
    if f.is_file() and not dst.exists(): dst.parent.mkdir(parents=True, exist_ok=True); shutil.copy2(f, dst)
nm = proj / 'node_modules'
if not nm.exists():
    if not (BASE / '_base/node_modules').exists():
        sys.exit(f'FAIL: base sem node_modules; rode `npm ci` em {BASE / "_base"} (package.json do modelo)')
    subprocess.run(['cmd', '/c', 'mklink', '/J', str(nm), str(BASE / '_base/node_modules')], check=True, capture_output=True)
shutil.copy2(SK / 'assets/marca/logo-adamicast-branco.png', proj / 'public/')

py = sys.executable; sc = SK / 'scripts'
tr = work / 'transcript.json'  # sempre do bruto inteiro
tl = proj / 'src/timeline.json'; fr = proj / 'src/framing.json'; marca = work / 'aparar.json'
def guardar(f):  # trabalho revisado nunca some: vira .bak datado (um por invalidacao)
    if f.exists(): f.replace(f.with_name(f'{f.name}.{time.strftime("%Y%m%d-%H%M%S")}.bak'))
# Rodar de novo sem repetir os parametros nao desfaz nada: selos e aparo anteriores valem ate serem trocados.
if not a.avoid and fr.exists():
    a.avoid = [','.join(map(str, o)) for o in json.loads(fr.read_text(encoding='utf-8')).get('overlays', [])]
    if a.avoid: print('Selos anteriores reaproveitados:', a.avoid)
sig = work / 'fonte.sha256'
with src.open('rb') as fh: h = hashlib.file_digest(fh, 'sha256').hexdigest()
if sig.exists() and sig.read_text() != h:  # bruto re-cortado com o mesmo nome: nada do anterior serve
    print('AVISO: o bruto mudou. Transcricao, legendas, enquadramento e aparo anteriores viraram .bak; tudo sera refeito.')
    for f in (tr, marca, tl, fr): guardar(f)
    (work / 'fonte-aparada.mp4').unlink(missing_ok=True)
sig.write_text(h)
if not tr.exists(): subprocess.run([py, str(sc / 'transcribe.py'), '--source', str(src), '--out', str(tr)], check=True)
if a.inicio is None and a.fim is None and marca.exists():
    a.inicio, a.fim = json.loads(marca.read_text())
    print(f'Aparo anterior reaproveitado: {a.inicio} a {a.fim} s (--inicio 0 desfaz)')
if a.inicio is not None or a.fim is not None:
    # Aparar = recortar a fonte uma vez (qualidade alta) e deslocar a transcricao; o resto do fluxo usa a fonte aparada.
    ini = a.inicio or 0.0
    fim = a.fim or float(subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', str(src)], capture_output=True, text=True).stdout)
    cut = work / 'fonte-aparada.mp4'
    if not cut.exists() or not marca.exists() or json.loads(marca.read_text()) != [ini, fim]:
        subprocess.run(['ffmpeg', '-v', 'error', '-y', '-ss', str(ini), '-to', str(fim), '-i', str(src), '-c:v', 'libx264', '-crf', '12', '-preset', 'medium',
                        '-pix_fmt', 'yuv420p', '-color_primaries', 'bt709', '-color_trc', 'bt709', '-colorspace', 'bt709', '-c:a', 'aac', '-b:a', '320k', str(cut)], check=True)
        marca.write_text(json.dumps([ini, fim]))
        for f in (tl, fr): guardar(f)  # tempos mudaram: refaz, mas a legenda corrigida fica em .bak
        (proj / 'public/source.mp4').unlink(missing_ok=True)
    rows = json.loads(tr.read_text(encoding='utf-8')); out = []
    for r in rows:
        ws = [dict(w, start=round(w['start'] - ini, 3), end=round(min(w['end'], fim) - ini, 3)) for w in r['words'] if w['start'] >= ini - .05 and w['start'] < fim]
        if ws: out.append(dict(start=ws[0]['start'], end=ws[-1]['end'], text=''.join(w['text'] for w in ws), words=ws))
    tr = work / 'transcript-aparado.json'; tr.write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding='utf-8')
    src_raw, src = src, cut
else: src_raw = src
if not (proj / 'public/source.mp4').exists() or (proj / 'public/source.mp4').stat().st_size != src.stat().st_size:
    shutil.copy2(src, proj / 'public/source.mp4')
if not tl.exists(): subprocess.run([py, str(sc / 'build_captions.py'), '--transcript', str(tr), '--timeline', str(tl)], check=True)
if not fr.exists() or a.refazer_enquadramento or a.speaker_map:
    cmd = [py, str(sc / 'analyze_framing.py'), '--source', str(src), '--transcript', str(tr), '--out', str(fr)]
    for o in a.avoid: cmd += ['--avoid', o]
    if a.speaker_map: cmd += ['--speaker-map', str(a.speaker_map.resolve())]
    for c in (BASE / '_cadastro/fixos.json', work.parent / 'cadastro.json'):  # voz e rosto cadastrados (scripts/cadastro.py)
        if c.exists(): cmd += ['--cadastro', str(c)]
    subprocess.run(cmd, check=True)

cj = proj / 'src/corte.json'
info = json.loads(subprocess.run(['ffprobe', '-v', 'error', '-select_streams', 'v:0', '-show_entries', 'stream=avg_frame_rate,nb_frames', '-of', 'json', str(src)], capture_output=True, text=True).stdout)['streams'][0]
n, d = map(int, info['avg_frame_rate'].split('/'))
if not cj.exists():
    cj.write_text(json.dumps(dict(id=a.id, fps=round(n / d), frames=int(info['nb_frames']), accent='#d1b383',
                                  titulo=dict(kicker=a.kicker, texto=a.titulo.replace('\\n', '\n'), ate=a.titulo_ate) if a.titulo else None,
                                  apoios=[], semLegenda=[]), ensure_ascii=False, indent=1), encoding='utf-8')
else:  # projeto existente: so atualiza duracao (aparar muda); apoios e titulo editados ficam (tempos de apoio sao do corte aparado)
    c = json.loads(cj.read_text(encoding='utf-8'))
    if c['frames'] != int(info['nb_frames']): print(f"AVISO: duracao mudou ({c['frames']} -> {info['nb_frames']} quadros); revisar tempos de apoios/semLegenda")
    c.update(fps=round(n / d), frames=int(info['nb_frames'])); cj.write_text(json.dumps(c, ensure_ascii=False, indent=1), encoding='utf-8')
print(f'\nProjeto: {proj}\nEntrega: {deliver}')
print(f'Stills:  cd "{proj}" && npx remotion still {a.id} ../previews/f150.jpg --frame=150 --scale=0.4')
previa = work / 'previews' / f'{num}_PREVIA.mp4'
print(f'Previa:  python "{sc / "finalize_with_closing.py"}" --project "{proj}" --composition {a.id} --video-bitrate 6M --out "{previa}"   (pra Pedro revisar; nao entrega)')
print(f'Folha:   python "{sc / "folha_quadros.py"}" --video "{previa}" --framing "{fr}" --out "{work / "previews" / "folha.jpg"}"')
print(f'Export:  python "{sc / "finalize_with_closing.py"}" --project "{proj}" --composition {a.id} --out "{work / "exports" / (src_raw.stem + " - vertical.mp4")}" --deliver "{deliver}"')
from finalize_with_closing import identidade_pendente
if (pendente := identidade_pendente(proj)):
    print(f'ATENCAO: review.status = {pendente}. --deliver fica travado ate Pedro aprovar a previa (gravar "aprovado_pedro" em {fr}).')
