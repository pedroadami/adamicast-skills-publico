---
name: adamicast-episodio
description: >
  Pipeline completo de um episodio do AdamiCast, do link do YouTube ate os
  arquivos prontos: baixa o video, transcreve local na GPU com faster-whisper,
  gera o episodio_master.md (Opus), e a partir dele dispara em paralelo os
  cortes curtos, cortes longos, o post do blog e o carrossel (Sonnet). Para
  antes de tudo que e irreversivel: thumbs, upload no YouTube e publicacao no
  WordPress. Trigger: "roda o episodio", "processa o EP NNN", "pipeline do
  adamicast", "/adamicast-episodio", ou colar um link de episodio do AdamiCast
  no YouTube pedindo o material completo.
---

# Pipeline de episodio AdamiCast

Substitui os 5 Claude Projects de chat (master, curtos, longos, blog, carrossel)
por uma orquestracao local. O Pedro entrega o link e os metadados uma vez; o
pipeline entrega a pasta do episodio cheia.

## Modo de operacao

Roda FASE 0 ate FASE 3 sem parar. Os portoes ficam so onde a acao e
irreversivel ou depende de mao humana:

- **PORTAO A** (fim da FASE 3): thumbs. Geradas pelo Codex (Fase 2 da skill
  `cortes-longos`, requer essa skill, nao incluida; pule se nao tiver); o Pedro
  aprova ou pede pra refazer.
- **PORTAO B** (opcional): upload no YouTube e publicacao no WordPress. So com "ok sobe" /
  "ok publica" explicito. Nunca por conta propria.

Nao pedir aprovacao entre as fases automaticas. Se um subagent avisar de algo
grave (episodio nao rende cortes, transcricao sem timestamps, dado faltando),
repassar o aviso e seguir; o Pedro decide se refaz.

## Entrada

O Pedro cola, em qualquer ordem e qualquer formato:

- Link do YouTube do episodio (obrigatorio)
- Link do Spotify (se nao vier, segue: o master marca `[FALTANDO]` e o blog sai
  sem as linhas de Spotify no meta_input, com aviso)
- Numero do episodio (se nao vier, extrair do titulo do YouTube e confirmar numa linha)
- Para CADA convidado (o episodio pode ter 2 ou mais): nome, credencial/profissao,
  empresa, @Instagram
- Data de publicacao (se nao vier, usar `upload_date` do yt-dlp)

Faltando o nome de algum convidado: perguntar antes de comecar, e dado que
nenhum agente consegue inventar. Faltando o resto: seguir com o que der e
avisar no fim.

## Pastas

Duas raizes, de proposito: texto num disco rapido (`<WORKDIR>`, variavel
`ADAMICAST_WORKDIR`), video pesado em outro (`<MEDIADIR>`, variavel
`ADAMICAST_MEDIADIR`). Veja a secao Configuracao no README.

```
<WORKDIR>\EP<NNN>_<slug>\                      <- trabalho, tudo que e texto
  00_fonte\      transcricao.txt  youtube.json
  01_master\     episodio_master.md
  02_curtos\     cortes-curtos.txt  relatorio.md
  03_longos\     cortes-longos.txt  relatorio.md
  04_blog\       pacote-wp.md  revisao.md
  05_carrossel\  angulos.md  slides.txt  legenda.txt
  STATUS.md

<MEDIADIR>\EP<NNN>_<slug>\                      <- midia do episodio
  episodio.mp4  audio.wav

<MEDIADIR>\CortesLongos\                      <- bancada da skill cortes-longos (opcional, nao incluida; sobrescrita a cada episodio)
  NN_Titulo.mp4  NN_descricao.txt  NN_thumb.png  fase1_cortar.ps1  fase3_upload.py
```

`<NNN>` com 3 digitos e zero a esquerda. `<slug>` = nome + primeiro sobrenome do
convidado, minusculo, sem acento, hifen no lugar do espaco. Mais de um convidado:
slugs juntos com `-e-`, na ordem passada. Ex.: `EP000_convidado-a`,
`EP001_convidado-a-e-convidado-b`. Mesma regra de nome do prompt do master, para o
Pedro achar o episodio depois.

## STATUS.md

Escrever no inicio e atualizar ao fim de cada fase. E o que faz o pipeline
sobreviver a compactacao e a troca de sessao. Formato:

```
# EP000 - Convidado A
url: https://www.youtube.com/watch?v=...
spotify: https://open.spotify.com/episode/...
convidado: Convidado A | @convidado_a | medico   (uma linha por convidado)
epdir: <WORKDIR>\EP000_convidado-a
mediadir: <MEDIADIR>\EP000_convidado-a

- [x] FASE 0  download + transcricao      (2026-09-06 14:02)
- [x] FASE 1  master                      (2026-09-06 14:19)
- [ ] FASE 2  curtos / longos / blog / carrossel
- [ ] FASE 3  MP4s dos longos + descricoes
- [ ] PORTAO A  thumbs (Codex gera, Pedro aprova)
- [ ] PORTAO B  upload + publicacao
```

Retomando um episodio ja comecado: ler o STATUS.md e continuar da primeira
linha nao marcada. Nunca refazer fase ja concluida.

---

## FASE 0 - download + transcricao

Roda o script, **em background** (episodio de 1h30 leva de 10 a 25 min entre
download e whisper na 3060):

```
python "~/.claude/skills/adamicast-episodio/scripts/fase0.py" --url "<URL>" --ep "EP<NNN>_<slug>"
```

Com `--ep`, as pastas saem de `ADAMICAST_WORKDIR` e `ADAMICAST_MEDIADIR`
(erro claro se faltarem); `--epdir` e `--mediadir` explicitos tambem funcionam.
O script e idempotente: pula download, extracao ou transcricao que ja estejam
prontos. Usa sempre large-v3 na GPU (regra do Pedro: nunca medium nem CPU). Se a
GPU nao carregar o modelo, o script para com aviso: liberar VRAM e rodar de novo.

Enquanto ele roda, escrever o STATUS.md. Nao ficar em polling: o retorno do
background avisa quando termina.

Saida que importa: `00_fonte\transcricao.txt`, uma linha por segmento no
formato `HH:MM:SS  texto`. E esse formato que o master copia como timestamp.

## FASE 1 - master (Opus, sozinho)

Um subagent `adamicast-master`. Nao rodar nada em paralelo com ele: todo o
resto depende do arquivo que ele escreve.

Prompt pro agente: o EP_DIR e os metadados do episodio (numero, YouTube, Spotify,
data e, para cada convidado, nome, credencial, empresa, @). Ele le a transcricao e
escreve `01_master\episodio_master.md`, com o bloco `## Cabecalho` no topo
(EPISODIO / YOUTUBE / SPOTIFY / DATA / uma linha CONVIDADO por convidado), que
os outros quatro copiam no topo dos arquivos deles.

Terminou: ler o master e reportar ao Pedro, em poucas linhas, o resumo
executivo, quantos momentos fortes sairam (quantos "curto sim" e quantos
"longo sim") e as notas da avaliacao editorial. E o unico ponto do pipeline em
que ele ve o conteudo antes dos derivados.

## FASE 2 - derivados (Sonnet, em paralelo)

Todos leem so o master, nunca a transcricao.

Disparar de uma vez, num unico bloco: `adamicast-curtos`, `adamicast-blog`,
`adamicast-carrossel`.

Quando o **curtos** terminar, disparar `adamicast-longos` passando o caminho do
`02_curtos\cortes-curtos.txt` que acabou de sair. E o que resolve
automaticamente a canibalizacao entre curto e longo, que hoje o Pedro responde
na mao no chat.

Assunto completo (regra do Pedro, 15/10/2026): ao revisar o que curtos e longos
devolveram, conferir que nenhum corte termina no comeco de um ponto novo do mesmo
assunto (ex.: "Na protese de coluna..." e acaba) nem comeca dependendo da frase
anterior. A folga de 1-3s/1-2s fica (permite ajustar palavra solta), mas assunto
pela metade nao tem ajuste: estender o fim ate a ideia fechar. Regra completa nos
agentes `adamicast-curtos` e `adamicast-longos`.

Cada agente devolve so um resumo do que escreveu. Nao repetir o conteudo dos
arquivos na resposta.

Fechada a fase, reportar em uma tabela curta: quantos cortes curtos, quantos
longos, categoria escolhida no blog, angulo escolhido no carrossel.

## FASE 3 - MP4s dos cortes longos (opcional)

Requer a skill `cortes-longos`, nao incluida neste repo; pule esta fase se nao
tiver. Nao reimplementar: invocar a skill `cortes-longos`, passando o conteudo de
`03_longos\cortes-longos.txt`. Ela ja sabe baixar (o video ja esta no
mediadir), cortar com `-ss` antes de `-i` e `h264_nvenc`, nomear os arquivos
sem acento, escrever as descricoes e gerar as thumbs pelo Codex (Fase 2 dela).

Diferenca aqui: o video ja foi baixado na FASE 0. Apontar a skill pro
`<MEDIADIR>\episodio.mp4` em vez de baixar de novo. Os MP4s, as descricoes e as
thumbs ficam na bancada dela, `<MEDIADIR>\CortesLongos` (e de la que o upload le).

ffmpeg: o atalho do winget pode sumir do PATH (aconteceu em out/2026). Se o
script de corte falhar com "ffmpeg nao reconhecido", usar o caminho completo:
`%LOCALAPPDATA%\Microsoft\WinGet\Packages\Gyan.FFmpeg*\*\bin\ffmpeg.exe`.

Os cortes CURTOS nao sao cortados aqui: `cortes-curtos.txt` e insumo do
OpusClip, fluxo separado (skill `corte-opus`, requer essa skill, nao incluida; pule se nao tiver). O arquivo ja traz a linha
`YOUTUBE:` no topo, entao a `corte-opus` roda direto com ele. Perguntar ao Pedro
antes ("corto os curtos?"). A `corte-opus` so corta os MP4 localmente; o envio pro
OpusClip e manual pelo site (API cobra minimo de 10 creditos por projeto, site
cobra 1/min).

## PORTAO A - thumbs (opcional)

Requer a skill `cortes-longos`, nao incluida; pule se nao tiver.

Seguir a Fase 2 da skill `cortes-longos` (Codex + `thumbs_codex.py`): um
frame diferente por corte, gerar em paralelo, mostrar ao Pedro. Parar ate ele
aprovar; o que ele reprovar, refazer so aquele corte. Aprovadas, o `final`
grava `<MEDIADIR>\CortesLongos\NN_thumb.png` (onde o upload procura).

## PORTAO B - publicacao (opcional)

O upload requer a skill `cortes-longos`, nao incluida; pule se nao tiver.

Duas acoes irreversiveis e publicas, cada uma com seu ok:

- **YouTube**: upload agendado dos cortes longos (privacyStatus private,
  publishAt +1h), via a fase 3 da skill `cortes-longos`. Cota ~6 uploads/dia.
- **Blog**: publicar `04_blog\pacote-wp.md` no WordPress pelo fluxo PHP de
  sempre (wp_insert_post com meta_input, scp + docker exec, limpar cache).
  Resumo, Aprendizados e Perguntas vao em `_ac_resumo` / `_ac_aprendizados` /
  `_ac_faq` do meta_input, nunca no content. Depois de publicar, conferir com
  curl que o HTML tem `ac-answers-h`.

Nunca disparar as duas juntas por iniciativa propria. Nunca assumir que "ok
sobe" cobre a publicacao do blog tambem.

## Fim

Reportar a pasta do episodio, o que ficou pronto e o que sobrou pendente. Se o
Pedro quiser outro angulo de carrossel ou mais cortes, e so redisparar o
subagent correspondente: o master ja esta escrito e nada precisa ser refeito.
