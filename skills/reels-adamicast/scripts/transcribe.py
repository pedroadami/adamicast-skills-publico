"""Transcreve o corte em portugues com tempo por palavra (faster-whisper large-v3, GPU).

python transcribe.py --source corte.mp4 --out transcript.json
python transcribe.py --source project/public/source.mp4 --inicio 46 --fim 50 --prompt "cirurgia de coluna, protese" --out duvida.json

Saida: lista de segmentos {start, end, text, words:[{start, end, text, probability}]}, formato que
build_captions.py e analyze_framing.py leem. new_project.py refaz sozinho quando o hash do bruto muda.
Segunda passada (duvida de legenda): --inicio/--fim transcrevem so o trecho e --prompt da o assunto ao modelo.
Os tempos saem na escala do arquivo passado: use project/public/source.mp4 pra bater com o timeline.json (ja aparado).
"""
import argparse, json, os, site, subprocess, sys, tempfile
from pathlib import Path

sys.stdout.reconfigure(encoding='utf-8')
ap = argparse.ArgumentParser()
ap.add_argument('--source', required=True)
ap.add_argument('--out', required=True)
ap.add_argument('--model', default='large-v3')
ap.add_argument('--inicio', type=float, default=0.0, help='transcreve so a partir daqui (s)')
ap.add_argument('--fim', type=float, help='transcreve so ate aqui (s)')
ap.add_argument('--prompt', help='initial_prompt: assunto e termos esperados do trecho')
a = ap.parse_args()

# DLLs CUDA dos pacotes nvidia-* precisam entrar no PATH antes do import (cublas64_12.dll)
handles, seen = [], set()
for base in [Path(sys.prefix) / 'Lib/site-packages/nvidia', Path(site.getusersitepackages()) / 'nvidia']:
    for dll in (base.rglob('*.dll') if base.exists() else []):
        if dll.parent not in seen:
            seen.add(dll.parent); os.environ['PATH'] = str(dll.parent) + os.pathsep + os.environ['PATH']
            handles.append(os.add_dll_directory(str(dll.parent)))
from faster_whisper import WhisperModel

wav = Path(tempfile.gettempdir()) / f'transcribe-{os.getpid()}.wav'
trecho = ['-ss', str(a.inicio)] + (['-to', str(a.fim)] if a.fim else [])
subprocess.run(['ffmpeg', '-v', 'error', '-y', *trecho, '-i', a.source, '-ac', '1', '-ar', '16000', str(wav)], check=True)
try:
    model = WhisperModel(a.model, device='cuda', compute_type='float16')
except Exception as e:
    print('CUDA indisponivel, usando CPU int8:', e); model = WhisperModel(a.model, device='cpu', compute_type='int8')
segs, _ = model.transcribe(str(wav), language='pt', beam_size=5, word_timestamps=True, vad_filter=True, initial_prompt=a.prompt)
rows, o = [], a.inicio  # tempos de volta pra escala do arquivo inteiro
for s in segs:
    rows.append(dict(start=s.start + o, end=s.end + o, text=s.text, words=[dict(start=w.start + o, end=w.end + o, text=w.word, probability=w.probability) for w in s.words or []]))
    print(f'{s.start + o:6.2f}-{s.end + o:6.2f} {s.text}', flush=True)
wav.unlink(missing_ok=True)
Path(a.out).write_text(json.dumps(rows, ensure_ascii=False, indent=2), encoding='utf-8')
print(f'{len(rows)} segmentos -> {a.out}')
