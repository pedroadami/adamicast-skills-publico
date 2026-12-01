#!/usr/bin/env python
"""
FASE 0 do pipeline AdamiCast: baixa o episodio do YouTube, extrai o audio e
transcreve local na GPU com faster-whisper.

Uso:
    python fase0.py --url <link> --ep EP000_convidado-a
    python fase0.py --url <link> --epdir "<WORKDIR>\\EP000_convidado-a" \
                    --mediadir "<MEDIADIR>\\EP000_convidado-a"

Com --ep, as pastas saem de ADAMICAST_WORKDIR e ADAMICAST_MEDIADIR.

Saidas:
    <mediadir>\\episodio.mp4        video 1080p
    <mediadir>\\audio.wav           16 kHz mono (entrada do whisper)
    <epdir>\\00_fonte\\youtube.json  metadados crus do yt-dlp
    <epdir>\\00_fonte\\transcricao.txt  linhas "HH:MM:SS  texto"

Idempotente: pula qualquer etapa cujo arquivo de saida ja exista e nao esteja vazio.
"""

import argparse
import json
import os
import subprocess
import sys
from pathlib import Path

# Regra do Pedro (01/10/2026): sempre large-v3 na GPU. Sem fallback pra medium/CPU.
MODELO = "large-v3"


def ffmpeg_exe() -> str:
    """ffmpeg do PATH; se o atalho do winget sumiu (aconteceu em out/2026), acha o
    binario direto na pasta de pacotes do winget."""
    import glob
    import shutil
    achado = shutil.which("ffmpeg")
    if achado:
        return achado
    base = os.path.expandvars(r"%LOCALAPPDATA%\Microsoft\WinGet\Packages")
    for padrao in (r"Gyan.FFmpeg*\*\bin\ffmpeg.exe", r"*FFmpeg*\*\bin\ffmpeg.exe"):
        achados = sorted(glob.glob(os.path.join(base, padrao)))
        if achados:
            return achados[-1]
    sys.exit("[fase0] ffmpeg nao encontrado (nem no PATH nem no winget). Instalar: winget install Gyan.FFmpeg")


def preparar_cuda():
    """ctranslate2 no Windows nao acha cublas64_12.dll dos pacotes pip da NVIDIA:
    add_dll_directory sozinho nao basta, o bin precisa estar no PATH antes do import."""
    import nvidia.cublas
    import nvidia.cudnn
    for pkg in (nvidia.cublas, nvidia.cudnn):
        bin_dir = os.path.join(list(pkg.__path__)[0], "bin")
        os.add_dll_directory(bin_dir)
        os.environ["PATH"] = bin_dir + os.pathsep + os.environ.get("PATH", "")


def log(msg):
    print(f"[fase0] {msg}", flush=True)


def ok(path: Path, min_bytes: int = 1024) -> bool:
    """Arquivo existe e tem tamanho plausivel. Confere de verdade, o metadata de alguns discos mente."""
    try:
        return path.exists() and path.stat().st_size >= min_bytes
    except OSError:
        return False


def run(cmd, **kw):
    log(" ".join(str(c) for c in cmd[:4]) + " ...")
    res = subprocess.run(cmd, **kw)
    if res.returncode != 0:
        sys.exit(f"[fase0] FALHOU (exit {res.returncode}): {cmd[0]}")
    return res


def baixar(url: str, mediadir: Path, fonte: Path):
    info_path = fonte / "youtube.json"
    video = mediadir / "episodio.mp4"

    if not ok(info_path, 200):
        log("puxando metadados do YouTube")
        res = subprocess.run(
            ["yt-dlp", "--dump-single-json", "--no-warnings", url],
            capture_output=True, text=True, encoding="utf-8",
        )
        if res.returncode != 0:
            sys.exit(f"[fase0] yt-dlp --dump-single-json falhou:\n{res.stderr[-2000:]}")
        raw = json.loads(res.stdout)
        info = {
            "id": raw.get("id"),
            "title": raw.get("title"),
            "upload_date": raw.get("upload_date"),
            "duration": raw.get("duration"),
            "webpage_url": raw.get("webpage_url"),
            "description": (raw.get("description") or "")[:4000],
        }
        info_path.write_text(json.dumps(info, ensure_ascii=False, indent=2), encoding="utf-8")
    else:
        info = json.loads(info_path.read_text(encoding="utf-8"))
    log(f"episodio: {info.get('title')} ({info.get('duration')}s)")

    if ok(video, 5_000_000):
        log("video ja baixado, pulando")
    else:
        run([
            "yt-dlp",
            "--ffmpeg-location", ffmpeg_exe(),
            "-f", "bestvideo[height<=1080]+bestaudio/best[height<=1080]",
            "--merge-output-format", "mp4",
            "-o", str(video),
            url,
        ])
    return info


def extrair_audio(mediadir: Path):
    video = mediadir / "episodio.mp4"
    audio = mediadir / "audio.wav"
    if ok(audio, 1_000_000):
        log("audio ja extraido, pulando")
        return audio
    run([
        ffmpeg_exe(), "-hide_banner", "-loglevel", "error", "-y",
        "-i", str(video),
        "-vn", "-ac", "1", "-ar", "16000", "-c:a", "pcm_s16le",
        str(audio),
    ])
    return audio


def hhmmss(segundos: float) -> str:
    s = int(segundos)
    return f"{s // 3600:02d}:{(s % 3600) // 60:02d}:{s % 60:02d}"


def transcrever(audio: Path, destino: Path, modelo_pedido: str):
    if ok(destino, 2000):
        log("transcricao ja existe, pulando")
        return

    preparar_cuda()
    from faster_whisper import WhisperModel

    model = None
    for compute in ("float16", "int8_float16"):
        try:
            log(f"carregando {modelo_pedido} em cuda/{compute}")
            model = WhisperModel(modelo_pedido, device="cuda", compute_type=compute)
            break
        except Exception as e:  # VRAM insuficiente, driver, download
            log(f"  nao rolou ({type(e).__name__}: {str(e)[:120]})")
    if model is None:
        sys.exit(f"[fase0] {modelo_pedido} nao carregou na GPU. Sem fallback pra CPU/medium "
                 "(regra do Pedro): liberar VRAM (fechar jogo/OBS/outro modelo) e rodar de novo.")
    log(f"modelo em uso: {modelo_pedido}")

    segmentos, info = model.transcribe(
        str(audio),
        language="pt",
        beam_size=5,
        vad_filter=True,
        vad_parameters={"min_silence_duration_ms": 500},
    )
    log(f"transcrevendo {info.duration:.0f}s de audio (isso demora)")

    linhas = []
    ultimo_log = 0.0
    for seg in segmentos:
        texto = seg.text.strip()
        if texto:
            linhas.append(f"{hhmmss(seg.start)}  {texto}")
        if seg.end - ultimo_log >= 300:
            log(f"  ... {hhmmss(seg.end)} / {hhmmss(info.duration)}")
            ultimo_log = seg.end

    if not linhas:
        sys.exit("[fase0] transcricao saiu vazia")
    destino.write_text("\n".join(linhas) + "\n", encoding="utf-8")
    log(f"transcricao escrita: {len(linhas)} linhas")


def pasta(explicita, var_env, ep, flag) -> Path:
    """--epdir/--mediadir explicito, ou <variavel de ambiente>/<--ep>. Erro claro se faltar."""
    if explicita:
        return Path(explicita)
    base = os.environ.get(var_env)
    if base and ep:
        return Path(base) / ep
    sys.exit(f"[fase0] informe {flag}, ou defina a variavel de ambiente {var_env} e passe --ep EP<NNN>_<slug>")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--url", required=True)
    ap.add_argument("--ep", help="slug do episodio (ex.: EP000_convidado-a); usa ADAMICAST_WORKDIR e ADAMICAST_MEDIADIR")
    ap.add_argument("--epdir", help="pasta de trabalho do episodio (texto)")
    ap.add_argument("--mediadir", help="pasta dos arquivos pesados (midia)")
    ap.add_argument("--model", default=MODELO)
    args = ap.parse_args()

    epdir = pasta(args.epdir, "ADAMICAST_WORKDIR", args.ep, "--epdir")
    mediadir = pasta(args.mediadir, "ADAMICAST_MEDIADIR", args.ep, "--mediadir")
    fonte = epdir / "00_fonte"
    for d in (fonte, mediadir):
        d.mkdir(parents=True, exist_ok=True)

    baixar(args.url, mediadir, fonte)
    audio = extrair_audio(mediadir)
    transcrever(audio, fonte / "transcricao.txt", args.model)
    log("FASE 0 concluida")


if __name__ == "__main__":
    main()
