# Contrato de produção e verificação

Para reutilização e economia, ler [fluxo-enxuto.md](fluxo-enxuto.md). Base aprovada em [v2-aprovada.md](v2-aprovada.md). Não repetir scaffold/pesquisa/transcrição integral quando fonte e projeto compatíveis já existem. Aprovação visual não elimina revisão auditiva pendente.

## Artefatos do corte

`new_project.py` cria uma pasta por corte em `C:\Claude Code\cortes-verticais\<convidado>\<NN>\`. O que os scripts geram:

```text
<NN>/
  transcript.json            transcrição do bruto inteiro
  fonte.sha256               hash do bruto (detecta re-corte com o mesmo nome)
  aparar.json                só com aparo: [início, fim]
  fonte-aparada.mp4          só com aparo
  transcript-aparado.json    só com aparo
  *.bak                      legenda/enquadramento/transcrição invalidados por aparo ou bruto novo
  project/                   modelo Remotion (assets/template)
    src/timeline.json        legendas com tempo por palavra
    src/framing.json         enquadramento e review.status
    src/corte.json           id, título, apoios
    public/source.mp4        fonte (aparada, se houver aparo)
    public/fechamento.mp4    cópia do fechamento lida no export
  previews/                  stills, NN_PREVIA.mp4, folha.jpg
  exports/                   MP4 final, -verification.json, (anterior), (reprovado), <nome>-tmp/
```

Notas do agente (`enquadramento-revisao.md`, prompts de imagem em `imagens/`) ficam na mesma pasta; não são geradas por script.

O projeto precisa abrir e encontrar sua mídia. Um arquivo TSX isolado ou pasta que depende de caminhos absolutos desconhecidos não é entrega portátil. Quando mídia-fonte não puder ser copiada por tamanho/permissão, documente caminhos e procedimento de relink.

## Transcrição e participantes

Use reconhecimento com português explícito e tempos por palavra; Faster-Whisper multilingual large-v3 é uma opção quando disponível. Não use modelo `.en` para esse material. Verifique ferramenta instalada e recursos reais antes de escolher.

Campos úteis da transcrição: `text`, `startSec`, `endSec`, `speakerId` e confiança quando o sistema a fornecer. Campos úteis do mapa de participantes: ID neutro, intervalos, evidência de associação voz/imagem e limites de enquadramento. Não invente confidence numérico quando não existir.

Corrigir texto não deve deslocar tempos arbitrariamente. Se a edição alterar pausas, crie um mapa source→timeline e remapeie palavras, cenas e áudio. Com corte preservado, os tempos começam em zero no arquivo recebido, não no episódio completo.

## Plano de cenas

Cada cena registra:

- ID, início e fim em segundos e/ou frames; intervalos `[início, fim)`.
- Trecho literal da transcrição que justifica a cena.
- Pessoa visível e layout.
- Arquivo/câmera, tempo inicial na fonte e crop/keyframes nas coordenadas da fonte.
- Asset de apoio, texto do card e procedência.
- Entrada, estado de leitura, ênfase e saída.
- Por que a cena melhora entendimento ou expressão.

Exemplo didático, inteiramente fictício; não deriva de nenhum episódio:

| Tempo | Fala hipotética | Layout | Ação |
| --- | --- | --- | --- |
| 0–4 s | “O começo foi difícil.” | speaker-full | Preservar expressão; título curto fiel |
| 4–10 s | “Primeiro organizamos, depois testamos.” | speaker-top-graphic-bottom | Revelar duas etapas conforme cada palavra |
| 10–14 s | “Aí entendemos o problema.” | speaker-full | Retornar ao rosto; aproximação apenas se nitidez permitir |

É um modelo de raciocínio, não receita para forçar todo corte em três cenas.

## Remotion

Verifique dependências e leia documentação compatível com a versão instalada. Mantenha versões dos pacotes Remotion alinhadas. Não atualize projeto existente sem necessidade do trabalho.

- Separe componentes para pessoa/crop, layouts, legendas, imagens e cards. Mesmo plano de cenas deve poder alimentar layouts diferentes.
- Use frame explícito para animações. `useCurrentFrame`, interpolação e spring são recursos comuns; duração de cenas e trim devem usar APIs válidas da versão instalada.
- Dentro de uma sequência, o frame pode ser local. Diferencie esse frame do tempo absoluto para não disparar legendas ou crops fora do intervalo.
- Uma convenção simples é `startFrame = round(startSec * fps)` e `endFrame = round(endSec * fps)`; compartilhe a mesma fronteira entre cenas adjacentes. `durationInFrames = endFrame - startFrame` deve ser positivo.
- `OffthreadVideo` é uma opção para vídeo em render. Confira os nomes atuais das props de trim e requisitos de codec na versão usada, em vez de copiar exemplos antigos.
- Faça áudio principal tocar uma vez. Todas as cópias usadas para crop/PiP/split devem ficar mudas. Se houver edição temporal, áudio e vídeo compartilham o mesmo mapa.
- Aguarde mídia/fontes pelo mecanismo do motor. Render não depende de timers, `Date.now`, `Math.random` ou reprodução imperativa. Animações precisam produzir o mesmo quadro ao buscar o mesmo instante.
- Trate mídia com rotação, fps variável e timebase incompatível antes de montar quando necessário; preserve sincronismo e documente conversão.

Documentação consultada em 12/10/2026: [projeto](https://www.remotion.dev/docs/), [frame](https://www.remotion.dev/docs/use-current-frame), [Sequence](https://www.remotion.dev/docs/sequence), [OffthreadVideo](https://www.remotion.dev/docs/offthreadvideo), [captions](https://www.remotion.dev/docs/captions/). Revalidar APIs ao iniciar nova produção.

## Alternativas

HyperFrames requer timeline seekable, vídeo com tempos explícitos e crops animados em wrappers adequados. Uma edição que troca enquadramentos, câmeras ou ordem é fluxo de vídeo personalizado; não force workflow que mantém fonte intocada e só acrescenta overlays.

Num editor tradicional, entregue projeto/timeline com relink documentado e motions com transparência quando necessário. Não exporte milhares de frames soltos se um arquivo intermediário ou composição editável já atender.

Decisão de 14/10/2026: o padrão de Pedro segue em Remotion (fechamento, export e verificador já dependem dele, e os cortes ficaram bons). Não migrar para HyperFrames por rotina.

## Áudio e exportação

Preserve voz, pausas expressivas e contexto. Música/efeitos são opcionais. Faça limpeza ou ajuste de nível após ouvir; não aplique redução de ruído agressiva por padrão. Teste inteligibilidade, cortes abruptos, eco, clipping e sincronismo em início/meio/fim.

Entrega padrão proposta: 1080×1920, MP4, H.264, pixel format yuv420p e áudio AAC quando disponível no pipeline. Preserve fps da fonte quando adequado; 30 fps é fallback, não obrigação de converter qualquer material. Não estique imagem nem acrescente cauda preta. Bitrate: 25 Mbps (padrão do `finalize_with_closing.py`, pedido de Pedro). O arquivo fica grande (~230 MB em 76 s), mas o script de agendamento já reduz o que não cabe na plataforma; não baixe o bitrate da entrega por causa disso.

Fixe BT.709 no render e confirme matriz, faixa limitada e pixel format no arquivo exportado. API Node requer opção própria, mesmo que `remotion.config.ts` configure CLI. O áudio não é copiado: `finalize_with_closing.py` nivela o corte em -14 LUFS, recodifica uma vez junto com o fechamento e confere o alinhamento por PCM. Preserve master correto; corrigir encapsulamento/áudio não pede re-render de todos os frames.

## QA com evidência

Antes do render completo, inspecione estado legível de cada layout e uma prévia que cubra troca de pessoa, mídia de apoio e motion representativo. Um segmento arbitrário sem esses recursos não testa o fluxo principal. Reveja também início, fim e fronteiras das cenas.

Depois do export:

```powershell
ffprobe -v error -show_entries stream=codec_name,codec_type,width,height,pix_fmt,avg_frame_rate -show_entries format=duration -of json 'C:\caminho-real\corte-final.mp4'
```

Comando acima é exemplo de verificação; substitua o caminho. Confirme existência, proporção, dimensões, duração, áudio e reprodução. Assista à exportação inteira com som para revisão editorial e temporal. Inspeção de metadados não detecta rosto cortado nem legenda errada.

Registre no `qa.md`: arquivos verificados, comandos/resultados relevantes, trechos revisados, problemas corrigidos, limites remanescentes e status. Se não foi possível assistir ao arquivo final, escreva isso; não declare revisão integral.

Estados úteis: planejado; composição criada; prévia revisada; exportado; QA técnico aprovado; revisão visual concluída; aprovado pelo usuário. Uma etapa não presume a seguinte. Renderização em progresso nunca é MP4 entregue.
