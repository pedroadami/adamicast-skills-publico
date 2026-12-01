"""Exporta um corte Remotion com o fechamento de patrocinadores no fim e verifica.

Uso:
  python finalize_with_closing.py --project <pasta do projeto> --composition <id> --out <mp4 final>

Lê o fechamento atual (padrão D:/fechamento.mp4) a cada export, copia para public/fechamento.mp4,
renderiza a composição muda com a prop fechamentoFrames, emenda o áudio do corte e do fechamento
(decodifica e recodifica AAC 256k, sem lacuna), faz o mux e roda verify_export.py --closing. Requer ffmpeg/ffprobe/npx no PATH e
Root.tsx usando withFechamento (assets/fechamento/Fechamento.tsx).
"""
import argparse
import json
import shutil
import subprocess
import sys
import re
from fractions import Fraction
from pathlib import Path

def probe(path):
    return json.loads(subprocess.check_output(['ffprobe', '-v', 'error', '-count_frames', '-show_streams', '-show_format', '-of', 'json', str(path)], text=True))

def stream(info, kind):
    return next(s for s in info['streams'] if s['codec_type'] == kind)

def nvenc_available():
    try:
        result = subprocess.run(['ffmpeg', '-v', 'error', '-f', 'lavfi', '-i', 'color=c=black:s=640x360:r=30', '-frames:v', '1', '-c:v', 'h264_nvenc', '-f', 'null', '-'], stdout=subprocess.DEVNULL, stderr=subprocess.PIPE, text=True, timeout=20)
        return result.returncode == 0, result.stderr.strip()[-500:]
    except (OSError, subprocess.TimeoutExpired) as exc:
        return False, str(exc)

def render_quality(encoder, bitrate):
    if not re.fullmatch(r'[1-9]\d*(?:\.\d+)?[kKmM]?', bitrate):
        raise ValueError('Bitrate inválido; exemplo: 25M')
    if encoder == 'cpu':
        print('GPU encoding: CPU solicitado explicitamente; Chrome continua configurado com ANGLE.')
        return '--crf=18'
    available, reason = nvenc_available()
    if available:
        print('GPU encoding: NVIDIA NVENC exigido; Chrome configurado com ANGLE.')
        return f'--hardware-acceleration=required --video-bitrate={bitrate}'
    if encoder == 'nvenc':
        raise RuntimeError('NVENC indisponível: ' + reason)
    print('GPU encoding: fallback para CPU; NVENC indisponível: ' + reason)
    return '--crf=18'

# Unicos valores de review.status que liberam --deliver: quem fala veio do cadastro, ou Pedro viu a previa e aprovou.
OK_ENTREGA = {'cadastro_voz_rosto', 'aprovado_pedro'}

def identidade_pendente(project):
    """Status que trava a entrega, ou None se liberada."""
    f = Path(project) / 'src/framing.json'
    if not f.exists(): return None  # corte antigo com componente proprio: sem enquadramento automatico, nada a travar
    review = json.loads(f.read_text(encoding='utf-8')).get('review')
    status = review.get('status') if isinstance(review, dict) else None
    return None if status in OK_ENTREGA else (status or 'sem status')

def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('--project', type=Path, required=True)
    ap.add_argument('--composition', required=True)
    ap.add_argument('--out', type=Path, required=True)
    ap.add_argument('--closing', type=Path, default=Path('D:/fechamento.mp4'))
    ap.add_argument('--source', type=Path, help='padrão: <project>/public/source.mp4')
    ap.add_argument('--encoder', choices=['auto', 'nvenc', 'cpu'], default='auto')
    ap.add_argument('--video-bitrate', default='25M')
    ap.add_argument('--deliver', type=Path, help='copia o MP4 aprovado na verificacao pra ca (<pasta dos cortes brutos>/<convidado>/verticais/<bruto> - vertical.mp4)')
    a = ap.parse_args()
    if a.deliver and (pendente := identidade_pendente(a.project)):  # antes do render: nao gasta minutos pra recusar no fim
        sys.exit(f"FAIL: entrega travada, quem fala ainda nao foi confirmado (review.status = {pendente}). "
                 "Rode sem --deliver para gerar a previa. Depois de Pedro aprovar, grave review.status = \"aprovado_pedro\" "
                 "em src/framing.json e repita com --deliver.")
    quality = render_quality(a.encoder, a.video_bitrate)
    project, out = a.project.resolve(), a.out.resolve()
    source = (a.source or project / 'public/source.mp4').resolve()
    if not a.closing.exists():
        sys.exit(f'FAIL: fechamento não encontrado em {a.closing}')

    src, clo = probe(source), probe(a.closing)
    sv, sa, cv, ca = stream(src, 'video'), stream(src, 'audio'), stream(clo, 'video'), stream(clo, 'audio')
    fps = Fraction(sv['avg_frame_rate'])
    mismatch = [k for k, ok in [
        ('1080x1920', (cv['width'], cv['height']) == (1080, 1920)),
        ('fps', Fraction(cv['avg_frame_rate']) == fps),
    ] if not ok]  # codec/perfil de audio nao entra: corte e fechamento sao decodificados e recodificados juntos
    # Taxa/canais diferentes (fechamento 44,1 kHz x episodio 48 kHz): o fechamento e reamostrado na mesma recodificacao da emenda.
    resample = (ca['sample_rate'], ca['channels']) != (sa['sample_rate'], sa['channels'])
    if resample: print(f"fechamento {ca['sample_rate']} Hz/{ca['channels']} ch reamostrado para {sa['sample_rate']} Hz/{sa['channels']} ch; audio do corte intacto")
    if mismatch:
        sys.exit('FAIL: fechamento incompatível com o corte (' + ', '.join(mismatch) + '); normalizar antes, sem barrado.')
    frames = int(cv['nb_read_frames'])

    shutil.copy2(a.closing, project / 'public/fechamento.mp4')
    work = out.parent / (out.stem + '-tmp')
    work.mkdir(parents=True, exist_ok=True)
    props = work / 'props.json'
    props.write_text(json.dumps({'fechamentoFrames': frames}), encoding='utf-8')
    master = work / 'master-sem-audio.mp4'
    subprocess.run(f'npx remotion render src/index.ts {a.composition} "{master}" --muted --codec=h264 {quality} --color-space=bt709 --gl=angle --props="{props}" --log=error',
                   cwd=project, shell=True, check=True)

    # Concat de AAC por cópia perde a lista de edição (priming de 1024 amostras): atrasa o corte e toca priming na emenda.
    # Emenda sem lacuna = decodificar os dois e recodificar uma vez; verify_export confere alinhamento por PCM.
    # Volume (28/10/2026): verticais saiam a -20/-25 LUFS; Reels/TikTok tocam perto de -14. So o corte e nivelado
    # (mesma duracao, sem atraso); o fechamento entra intacto. A verificacao compara com este audio nivelado.
    norm = work / 'corte-14lufs.wav'
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', str(source), '-map', '0:a:0', '-af', f"loudnorm=I=-14:TP=-1.5:LRA=11,aresample={sa['sample_rate']}",
                    '-c:a', 'pcm_s24le', str(norm)], check=True)
    audio = work / 'audio.m4a'
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', str(norm), '-i', str(a.closing), '-filter_complex', f"[1:a:0]aresample={sa['sample_rate']},aformat=sample_rates={sa['sample_rate']}:channel_layouts={'stereo' if sa['channels'] == 2 else 'mono'}[c];[0:a:0][c]concat=n=2:v=0:a=1[a]",
                    '-map', '[a]', '-c:a', 'aac', '-b:a', '256k', str(audio)], check=True)
    final = work / 'final.mp4'
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', str(master), '-i', str(audio), '-map', '0:v:0', '-map', '1:a:0', '-c', 'copy', '-movflags', '+faststart', str(final)], check=True)
    hold = work / 'anterior.mp4'  # so vira "(anterior)" se o novo passar; tentativa reprovada nao gasta a versao guardada
    if out.exists(): out.replace(hold)
    final.replace(out)

    verify = Path(__file__).with_name('verify_export.py')
    r = subprocess.run([sys.executable, str(verify), '--source', str(source), '--audio-ref', str(norm), '--video', str(out), '--closing', str(a.closing),
                        '--output', str(out.with_name(out.stem + '-verification.json'))])
    if r.returncode:  # reprovado nao fica com o nome final; o aprovado anterior volta pro lugar
        out.replace(out.with_name(out.stem + ' (reprovado)' + out.suffix))
        if hold.exists(): hold.replace(out)
        sys.exit(r.returncode)
    if hold.exists(): hold.replace(out.with_name(out.stem + ' (anterior)' + out.suffix))  # revisao: versao anterior fica ao lado
    print(f'OK: {out} (corte + fechamento de {frames} quadros). Master mudo em {master}.')
    if a.deliver:  # so chega aqui com verificacao verde
        a.deliver.parent.mkdir(parents=True, exist_ok=True); shutil.copy2(out, a.deliver)
        print(f'ENTREGUE: {a.deliver}')

if __name__ == '__main__':
    main()
