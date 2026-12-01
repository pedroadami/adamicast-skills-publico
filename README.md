# adamicast-skills

> Esta é uma cópia de referência: as skills usadas no dia a dia estão mais adiantadas. Use como ponto de partida e adapte caminhos, regras e marca ao seu caso.

Duas skills do Claude Code e cinco subagents que o Pedro Adami usa para produzir o AdamiCast (podcast de Dracena, SP). Setup pessoal: adapte caminhos, regras e marca ao seu caso antes de usar.

## O que tem aqui

| Item | O que faz |
| --- | --- |
| `skills/adamicast-episodio` | Pipeline de um episódio: baixa o vídeo do YouTube, transcreve local na GPU (faster-whisper large-v3), gera o master do episódio e dispara os derivados em paralelo. |
| `skills/reels-adamicast` | Transforma um corte bruto horizontal em Reel vertical 1080x1920: reenquadramento automático por quem fala, legendas com a palavra falada em amarelo, apoios visuais, fechamento de patrocinadores e verificação do MP4 final. Motor: Remotion. |
| `agents/adamicast-master.md` | Lê a transcrição e escreve o `episodio_master.md` (momentos fortes, resumo, avaliação editorial). |
| `agents/adamicast-curtos.md` | Cortes curtos a partir do master. |
| `agents/adamicast-longos.md` | Cortes longos (YouTube) a partir do master, sem canibalizar os curtos. |
| `agents/adamicast-blog.md` | Pacote do post do blog (WordPress). |
| `agents/adamicast-carrossel.md` | Texto do carrossel de Instagram. |

## Pipeline

```
link do YouTube
   |
   v
FASE 0  fase0.py: yt-dlp + ffmpeg + faster-whisper (GPU)  -> transcricao.txt
   |
   v
FASE 1  adamicast-master                                  -> episodio_master.md
   |
   v
FASE 2  adamicast-curtos + adamicast-blog + adamicast-carrossel (paralelo)
        adamicast-longos (depois dos curtos)              -> cortes-curtos.txt, cortes-longos.txt, pacote-wp.md, slides.txt
   |
   v
FASE 3 (opcional)  MP4s dos longos, thumbs, upload        -> requer a skill cortes-longos, não incluída
   |
   v
corte bruto (MP4)  ->  reels-adamicast  ->  Reel vertical com fechamento
```

As etapas que dependem de skills não incluídas (`cortes-longos`, `corte-opus`, thumbs pelo Codex, upload no YouTube, publicação no Instagram) estão marcadas como opcionais nos textos. Sem a skill, pule a etapa.

## Requisitos

- Claude Code
- Python 3 no PATH
- ffmpeg e ffprobe (a `reels-adamicast` também usa NVENC para o render)
- yt-dlp
- faster-whisper em GPU NVIDIA com CUDA (large-v3, sem fallback para CPU); no Windows, os pacotes pip `nvidia-cublas-cu12` e `nvidia-cudnn-cu12`
- Node.js e Remotion (a base do projeto vem de `skills/reels-adamicast/assets/template/package.json`)
- Para o enquadramento automático: `opencv-python`, `numpy` e `onnxruntime`

## Instalar

Copie as pastas de skills e de agents para o diretório do Claude Code:

```
skills/adamicast-episodio  ->  ~/.claude/skills/adamicast-episodio
skills/reels-adamicast     ->  ~/.claude/skills/reels-adamicast
agents/*.md                ->  ~/.claude/agents/
```

No Windows, `~` é a pasta do usuário (`%USERPROFILE%`). Depois, no Claude Code, use `/adamicast-episodio` ou `/reels-adamicast`.

## Configuração

Três variáveis de ambiente, lidas pelos scripts. Se faltar uma que o script precisa, ele para com mensagem clara.

| Variável | O que é | Quem usa |
| --- | --- | --- |
| `ADAMICAST_WORKDIR` | Pasta de trabalho (texto): um subdiretório por episódio (`EP<NNN>_<slug>`) e `cortes-verticais/` para os projetos Remotion. | `fase0.py`, `new_project.py` |
| `ADAMICAST_MEDIADIR` | Pasta da mídia pesada (vídeo, áudio, cortes). | `fase0.py` e os caminhos de entrega dos cortes |
| `ADAMICAST_FECHAMENTO` | Caminho do MP4 de fechamento com patrocinadores (1080x1920, mesmo fps e AAC do corte, uns 5 s). Você fornece o seu. | `finalize_with_closing.py` |

Nos textos das skills, `<WORKDIR>`, `<MEDIADIR>` e `<FECHAMENTO_MP4>` representam esses valores. Exemplo no PowerShell:

```
$env:ADAMICAST_WORKDIR = "D:\adamicast"
$env:ADAMICAST_MEDIADIR = "E:\adamicast-midia"
$env:ADAMICAST_FECHAMENTO = "D:\adamicast\fechamento.mp4"
```

Setup único da `reels-adamicast`: criar `<WORKDIR>/cortes-verticais/_base` com o `package.json` do modelo (`assets/template/package.json`) e rodar `npm install` ali; os projetos de cada corte ligam o `node_modules` dessa base.

## Modelos de rosto e voz

O `analyze_framing.py` usa três modelos ONNX em `skills/reels-adamicast/assets/modelos/` (ignorados pelo git):

1. YuNet (detecção de rosto) e SFace (identidade): `python skills/reels-adamicast/scripts/baixar_modelos.py` baixa os dois do OpenCV Zoo.
2. WeSpeaker (voz): `wespeaker_en_voxceleb_resnet34.onnx`. Passo manual: este repo não tem URL de download para ele. Obtenha um modelo WeSpeaker ResNet34 treinado em VoxCeleb (projeto https://github.com/wenet-e2e/wespeaker), exporte para ONNX se necessário e salve com esse nome na mesma pasta.

Se faltar algum, o script para e diz qual.

## Marca

Os logos em `skills/reels-adamicast/assets/marca/` são do AdamiCast, marca do próprio autor. Quem adaptar o repo para outro canal deve trocar esses arquivos, a cor de destaque e o texto de abertura.

## Licença

MIT, veja `LICENSE`. Os logos do AdamiCast não entram na licença livre: são marca do autor.
