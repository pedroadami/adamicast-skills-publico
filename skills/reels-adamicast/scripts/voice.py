"""Impressao de voz (WeSpeaker) por trecho de fala. Usado por analyze_framing.py e cadastro.py."""
import subprocess
from pathlib import Path
import numpy as np

MOD = Path(__file__).resolve().parent.parent / 'assets/modelos'
SR = 16000
nw, hop, nfft = 400, 160, 512
mel = lambda f: 1127 * np.log(1 + f / 700)
mp = np.linspace(mel(20), mel(8000), 82); mf = mel(np.arange(nfft // 2 + 1) * SR / nfft)
fb = np.array([np.clip(np.minimum((mf - mp[m]) / (mp[m + 1] - mp[m]), (mp[m + 2] - mf) / (mp[m + 2] - mp[m + 1])), 0, None) for m in range(80)])
win = np.power(.5 - .5 * np.cos(2 * np.pi * np.arange(nw) / (nw - 1)), .85)
def fbank(x):  # fbank estilo Kaldi, 80 bandas, CMN
    fr = np.lib.stride_tricks.sliding_window_view(x, nw)[::hop].copy()
    fr -= fr.mean(1, keepdims=True); fr[:, 1:] -= .97 * fr[:, :-1]; fr[:, 0] *= .03; fr *= win
    lf = np.log(np.maximum((np.abs(np.fft.rfft(fr, nfft)) ** 2) @ fb.T, 1.19e-7)); return lf - lf.mean(0)

def load_pcm(source):
    return np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-i', str(source), '-ac', '1', '-ar', str(SR), '-f', 's16le', '-'], capture_output=True).stdout, np.int16).astype(np.float32)

def speech_chunks(words):
    """Trechos de ate ~2 s, quebrados em pausa > 0,35 s. Devolve listas dos mesmos dicts de palavra."""
    chunks, cur = [], []
    for w in words:
        if cur and (w['start'] - cur[-1]['end'] > 0.35 or w['end'] - cur[0]['start'] > 2.0): chunks.append(cur); cur = []
        cur.append(w)
    if cur: chunks.append(cur)
    return chunks

def embed(pcm, chunks):
    """(impressoes normalizadas, trechos usados). Trecho menor que 0,5 s nao tem voz suficiente."""
    import onnxruntime as ort
    spk = ort.InferenceSession(str(MOD / 'wespeaker_en_voxceleb_resnet34.onnx'), providers=['CPUExecutionProvider'])
    emb, ok = [], []
    for c in chunks:
        s, e = c[0]['start'], c[-1]['end']
        if e - s < 0.5: continue
        v = spk.run(None, {'feats': fbank(pcm[int(s * SR):int(e * SR)])[None].astype(np.float32)})[0][0]
        emb.append(v / np.linalg.norm(v)); ok.append(c)
    return np.array(emb), ok

def dominant(E, rounds=3, keep=.5):
    """Centro da voz dominante: descarta a metade mais distante (outra pessoa interrompendo). (centro, coesao)"""
    idx = np.arange(len(E)); c = E.mean(0); c /= np.linalg.norm(c)
    for _ in range(rounds):
        sim = E @ c; idx = np.where(sim >= np.quantile(sim, 1 - keep))[0]; c = E[idx].mean(0); c /= np.linalg.norm(c)
    return c, float(np.median(E[idx] @ c))
