# adamicast-episodio

Pipeline de um episódio do AdamiCast (download, transcrição local, master e derivados). Veja `SKILL.md`.

## Configuração

O `scripts/fase0.py` lê duas variáveis de ambiente quando você passa `--ep`:

- `ADAMICAST_WORKDIR`: pasta de trabalho (texto). Saída em `<WORKDIR>\EP<NNN>_<slug>\00_fonte\`.
- `ADAMICAST_MEDIADIR`: pasta da mídia pesada. Saída em `<MEDIADIR>\EP<NNN>_<slug>\`.

```
python fase0.py --url <link> --ep EP000_convidado-a
```

Alternativa sem variáveis: `--epdir` e `--mediadir` explícitos. Se faltar uma das formas, o script para e diz o que definir.

Requer ffmpeg, yt-dlp e faster-whisper em GPU NVIDIA. As fases de MP4 dos longos, thumbs e upload exigem a skill `cortes-longos`, não incluída; pule se não tiver.
