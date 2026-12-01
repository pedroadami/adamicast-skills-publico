"""Validate a preserved podcast cut. Requires ffmpeg and ffprobe on PATH."""
import argparse
import hashlib
import json
import subprocess
from fractions import Fraction
from pathlib import Path

def run(args):
    return subprocess.check_output(args, text=True, encoding='utf-8')

def probe(path):
    return json.loads(run(['ffprobe', '-v', 'error', '-show_streams', '-show_format', '-of', 'json', str(path)]))

def audio_packets(path):
    """(size, sha256) per AAC packet, copied without decoding."""
    out = run(['ffmpeg', '-hide_banner', '-loglevel', 'error', '-i', str(path), '-map', '0:a:0', '-c:a', 'copy', '-f', 'framehash', '-hash', 'sha256', '-'])
    return [tuple(f.strip() for f in line.split(',')[-2:]) for line in out.splitlines() if line and not line.startswith('#')]

def pcm(path):
    import numpy as np
    raw = subprocess.check_output(['ffmpeg', '-hide_banner', '-loglevel', 'error', '-i', str(path), '-map', '0:a:0', '-ac', '2', '-ar', '44100', '-f', 'f32le', '-'])
    return np.frombuffer(raw, dtype='<f4').reshape(-1, 2)

def snr_db(ref, test):
    import numpy as np
    n = min(len(ref), len(test))
    noise = float(np.sum((ref[:n] - test[:n]) ** 2))
    if float(np.mean(ref[:n] ** 2)) < 1e-10:  # referencia muda (fechamento sem som): passa se a saida tambem for muda (< -50 dBFS)
        return 99.0 if noise / max(n, 1) < 1e-5 else 0.0
    return 99.0 if noise == 0 else 10 * float(np.log10(float(np.sum(ref[:n] ** 2)) / noise))

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--source', type=Path, required=True)
    parser.add_argument('--video', type=Path, required=True)
    parser.add_argument('--output', type=Path)
    parser.add_argument('--width', type=int, default=1080)
    parser.add_argument('--height', type=int, default=1920)
    parser.add_argument('--fps', type=float)
    parser.add_argument('--audio-copy', action='store_true')
    parser.add_argument('--min-snr', type=float, default=20.0)
    parser.add_argument('--closing', type=Path, help='fechamento emendado no fim (ex.: D:/fechamento.mp4)')
    parser.add_argument('--audio-ref', type=Path, help='audio do corte ja nivelado (loudnorm); padrao: audio de --source')
    args = parser.parse_args()
    source, final = probe(args.source), probe(args.video)
    src_v = next(s for s in source['streams'] if s['codec_type'] == 'video')
    v = next(s for s in final['streams'] if s['codec_type'] == 'video')
    audios = [s for s in final['streams'] if s['codec_type'] == 'audio']
    expected = float(source['format']['duration']) + (float(probe(args.closing)['format']['duration']) if args.closing else 0)
    checks = {
        'dimensions': (v['width'], v['height']) == (args.width, args.height),
        'h264_yuv420p': v['codec_name'] == 'h264' and v['pix_fmt'] == 'yuv420p',
        'bt709_limited': all(v.get(k) == val for k, val in [('color_range', 'tv'), ('color_space', 'bt709'), ('color_primaries', 'bt709'), ('color_transfer', 'bt709')]),
        'duration_preserved': abs(float(final['format']['duration']) - expected) < .05,
        'fps': abs(float(Fraction(v['avg_frame_rate'])) - (args.fps or float(Fraction(src_v['avg_frame_rate'])))) < .001,
        'one_aac_track': len(audios) == 1 and audios[0]['codec_name'] == 'aac',
    }
    if args.audio_copy:
        checks['audio_packets_identical'] = audio_packets(args.video) == audio_packets(args.source)
    snr = None
    if args.closing:
        # Emenda AAC sem lacuna exige recodificar: compara PCM decodificado, amostra a amostra (pega atraso de 1 quadro AAC).
        out, src, clo = pcm(args.video), pcm(args.audio_ref or args.source), pcm(args.closing)
        snr = {'corte_db': round(snr_db(src, out[:len(src)]), 1), 'fechamento_db': round(snr_db(clo, out[len(src):len(src) + len(clo)]), 1)}
        checks['audio_aligned_corte'] = snr['corte_db'] >= args.min_snr
        checks['audio_aligned_fechamento'] = snr['fechamento_db'] >= args.min_snr
        checks['audio_length'] = abs(len(out) - len(src) - len(clo)) <= 2048
    failed = [name for name, passed in checks.items() if not passed]
    if failed:
        raise SystemExit('FAIL: ' + ', '.join(failed))
    subprocess.run(['ffmpeg', '-hide_banner', '-loglevel', 'error', '-i', str(args.video), '-f', 'null', '-'], stdout=subprocess.DEVNULL, check=True)
    checks['full_decode'] = True
    result = {
        'checks': checks,
        'source': str(args.source.resolve()),
        'video': str(args.video.resolve()),
        'source_sha256': hashlib.file_digest(args.source.open('rb'), 'sha256').hexdigest(),
        'closing': str(args.closing.resolve()) if args.closing else None,
        'closing_sha256': hashlib.file_digest(args.closing.open('rb'), 'sha256').hexdigest() if args.closing else None,
        'duration': float(final['format']['duration']),
        'fps': v['avg_frame_rate'],
        'dimensions': [v['width'], v['height']],
        'audio_snr': snr,
        'limits': 'Technical checks do not prove caption accuracy, intelligibility, visual quality or human approval.',
    }
    if args.output:
        args.output.parent.mkdir(parents=True, exist_ok=True)
        args.output.write_text(json.dumps(result, ensure_ascii=False, indent=2), encoding='utf-8')
    print(json.dumps(result, ensure_ascii=False))

if __name__ == '__main__':
    main()
