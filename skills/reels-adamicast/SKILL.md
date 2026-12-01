---
name: reels-adamicast
description: "Edite cortes brutos de podcast em vertical com reenquadramento automático por quem fala, legendas brancas com a palavra falada em amarelo, imagens de apoio, B-roll contido e motion sincronizado. Use padrão de Pedro sem barrados desfocados, com pessoas empilhadas quando necessário e base reutilizável. Todo corte termina com o fechamento de patrocinadores (D:\\fechamento.mp4) e é entregue em F:\\Cortes\\nome-do-convidado\\verticais. Não seleciona trechos de episódios inteiros."
---

# Cortes visuais de podcast

Padrão de Pedro, aprovado em 14/10/2026 (Bom Confessor v4: "95%, aceitável"). O fluxo abaixo já resolve enquadramento, legenda, marca, fechamento e entrega com scripts; o agente decide o que exige julgamento: título, apoios, correção de legenda duvidosa, confirmação audiovisual de quem fala e conferência do crop. Não imponha identidade, imagens ou texto de um corte a outro.

## Fluxo padrão (um corte)

O bruto vem da skill `corte-opus`: `F:\Cortes\<convidado>\NN_<título>.mp4`.

1. **Marcas fixas da fonte.** Extraia um quadro de cada plano (`ffmpeg -ss <t> ... -vf scale=640:-1`) e meça logo/selos parados que não podem entrar no crop. AdamiCast costuma ter logo no canto superior direito (`1700,10,200,110`) e selo de patrocinador no inferior esquerdo (`0,820,250,260`); confirme no quadro.
2. **Criar projeto** (copia modelo, transcreve na GPU, monta legendas com tempo por palavra, roda o enquadramento):
   `python scripts/new_project.py --source "<bruto>" --id CorteNN --titulo "Linha 1\nLinha 2" --kicker "TEMA" --avoid ... --avoid ...`
   Título: 4 a 9 palavras fiéis à fala, sem prometer o que o corte não diz.
   **Pontas** (regra de Pedro, 15/10/2026). Leia as primeiras e últimas palavras do `transcript.json`. Sobra pequena e solta (um "é", "ó", "né?", rabo de frase de outra pessoa) pode sair com `--inicio <s>` / `--fim <s>` no limite das palavras; diga o que foi aparado. **Assunto pela metade** (o bruto acaba quando o convidado começa a falar de outro ponto do mesmo tema, ex.: "Na prótese de coluna...") não se resolve aparando: avise Pedro que o bruto cortou o assunto e sugira o novo fim no episódio (re-corte pelo `corte-opus`); aparar a frase interrompida é só paliativo, com aviso. Nunca cortar o meio. Projeto fica em `C:\Claude Code\cortes-verticais\<convidado>\<NN>\project`.
3. **Legenda.** O script lista palavras de baixa confiança. Para cada dúvida real (palavra que não existe, palavrão improvável, termo técnico), retranscreva só aquele trecho: `python scripts/transcribe.py --source project/public/source.mp4 --inicio <s> --fim <s> --prompt "<assunto e termos>" --out duvida.json` (tempos já na escala do `timeline.json`); corrija o `text` da página em `src/timeline.json` e rode `build_captions.py --enrich`. Registre o que ficou sem escuta humana.
4. **Enquadramento e identidade (obrigatório antes de exportar).** Quem fala vem do **cadastro de voz e rosto** (16/11/2026): `C:\Claude Code\cortes-verticais\_cadastro\fixos.json` (Pedro e a coapresentadora, vale em todo episódio) + `<convidado>\cadastro.json` (convidados do episódio). `new_project.py` usa os dois sozinho; o `framing.json` sai com `review.status=cadastro_voz_rosto`, `people` com os nomes e solo só de voz reconhecida. Fala indecisa (sobreposta, risada) fica dividida: não force solo. **Episódio novo: cadastrar os convidados uma vez, antes do primeiro corte**, com `scripts/cadastro.py` (passo a passo em [enquadramento-qa.md](references/enquadramento-qa.md#cadastro-de-voz-e-rosto)). Convidado único: cadastre sozinho, só existe uma pessoa possível. Dois ou mais na mesma câmera: você não ouve, então mande a Pedro um trecho curto e pergunte **uma vez por episódio** "quem fala aqui, esquerda ou direita?". Depois `new_project.py ... --refazer-enquadramento`. Com cadastro não há escuta por corte; continua obrigatório conferir a geometria (abaixo) e pessoa que o detector não viu (perfil ou de costas não entra no dividido sozinha). **Sem cadastro (modo antigo):** calibre participantes por câmera/plano e confirme voz com áudio + vídeo em movimento. Câmera 1 contém Pedro e a coapresentadora; câmera 2 é central (3 ou 4 pessoas); câmera 3 contém um ou dois convidados. Câmera/plano não identifica qual pessoa está falando. IDs do detector são locais ao corte. Confira cada pessoa, cada troca de falante e cada mudança de câmera, incluindo início/meio/fim dos solos. Still valida geometria; não prova quem fala. Empate ou voz sobreposta → manter pessoas disponíveis no dividido, sem escolher solo por gesto ou posição. Corrija associações com `--speaker-map`, incluindo identidades entre câmeras e intervalos de voz misturada; veja [enquadramento-qa.md](references/enquadramento-qa.md). Confira rosto no centro (45–55% da largura), cabeça inteira, nitidez, vizinho e oclusões, também em `topo` quando houver apoio. Sem cadastro o `framing.json` sai com `review.status=pending_audio_visual_review` e a entrega fica travada (passo 6): você não ouve, então gere a prévia, mande a Pedro e só grave `aprovado_pedro` depois da resposta dele; não chamar enquadramento de aprovado antes.
5. **Apoios (opcional, 0 a 2 por corte).** Uma imagem por ideia que a fala descreve e o rosto não mostra (objeto, lugar, processo). Gere pelo Codex CLI (assinatura ChatGPT, não gasta Claude): prompt em `imagens/prompt.md` e `codex exec -s workspace-write -c 'windows.sandbox="unelevated"' --skip-git-repo-check -C <pasta> "Leia prompt.md e execute" < /dev/null > codex-run.log 2>&1`, em segundo plano (sem `< /dev/null` ele trava em "Reading additional input from stdin"). Imagens saem também em `~/.codex/generated_images/`; o prompt pede cópia na pasta. Coloque em `public/` e declare em `src/corte.json` → `apoios` (`tipo: imagem|video`, `src`, `at`, `dur`, `painel: baixo|cheio`). Meia tela embaixo com quem fala em cima é o padrão; orçamento em [direcao.md](references/direcao.md#camadas-de-movimento-e-b-roll).
6. **Exportar e entregar** com os comandos que o passo 2 imprimiu (`Previa`, `Folha`, `Export`). **Trava de entrega:** `--deliver` só roda com `review.status` igual a `cadastro_voz_rosto` (saída do cadastro) ou `aprovado_pedro` (Pedro viu a prévia e aprovou; grave em `src/framing.json` só depois da resposta dele). Qualquer outro valor, texto livre incluído, falha antes do render; refazer o enquadramento zera a aprovação.
   - **Status liberado:** rode `Export` (`finalize_with_closing.py ... --deliver`): renderiza, emenda o fechamento atual, verifica e só então copia para `F:\Cortes\<convidado>\verticais\<nome do bruto> - vertical.mp4`.
   - **Status pendente:** rode `Previa` (mesmo render a 6 Mbps em `previews/NN_PREVIA.mp4`, sem entregar), mande o caminho a Pedro e espere a resposta.
   - Nos dois casos confira a folha de quadros (`folha_quadros.py --video <mp4> --framing src/framing.json`: um quadro por trecho de enquadramento, com o tempo escrito) e diga o caminho completo. Não escreva script novo pra prévia, folha ou retranscrição: os três já existem. Relatório por corte em até ~120 palavras: caminho, o que foi aparado, dúvida de legenda sem escuta, status da identidade.

Revisão pedida por Pedro: altere só o ponto pedido, reexporte com o mesmo `--deliver` (substitui o arquivo; a versão anterior fica em `exports/` como `<nome> (anterior).mp4`, só a última). Projeto anterior a 16/11/2026 tem `review.status` vazio ou em texto livre: se Pedro já tinha aprovado aquela entrega, grave `aprovado_pedro` antes de reexportar. Rodar `new_project.py` de novo sem `--inicio/--fim/--avoid` mantém aparo e selos anteriores (`--inicio 0` desfaz o aparo). Bruto re-cortado com o mesmo nome é detectado por hash: transcrição, legendas, enquadramento e aparo antigos viram `.bak` datado e são refeitos (mudar o aparo faz o mesmo com legendas e enquadramento); legenda corrigida à mão precisa ser reaplicada a partir do `.bak`.

## Resultado visual

- Fonte real preenche a tela: sem barrado, extensão desfocada ou fade. Solo 1080×1920 ou dois painéis 1080×960 empilhados. Nunca inventar corpo, câmera ou reação.
- Enquadramento automático (`analyze_framing.py` + `Enquadramento.tsx`): quem fala ≥2,5 s num plano com mais gente vira solo; troca rápida ou voz fora do plano vira dividido; plano central com 4 pessoas vira convidados em cima e apresentadores embaixo; solo de convidado com o colega no plano alterna com dividido a cada ~12 s. Cabeça sempre inteira; vizinho fora do solo. Painel do dividido: pessoa centrada e câmera afastada até o peito/mãos de quem está mais perto (fonte é Full HD horizontal; zoom demais perde nitidez). Crop pelo rosto detectado e identidade conferida, nunca por coordenada fixa. Centro horizontal do rosto entre 45–55% do painel; espaço de olhar não autoriza deslocamento de 62%. Limite real da fonte exige aviso e revisão de layout.
- **Câmera obstruída (Pedro, 15/10/2026):** visibilidade real prevalece sobre dividido e troca por voz. Se alguém ou algo encobrir participantes, use apenas a pessoa/imagem aproveitável naquele instante; não force painel de pessoas encobertas. Retome o dividido quando ficarem visíveis. Ajuste `framing.json` por intervalo; detalhes em [direcao.md](references/direcao.md#reenquadrar-pessoas).
- Legendas brancas, uma ou duas linhas, a palavra falada em amarelo `#FFD23F` com pulo curto (`Captions.tsx`). Sem palavra pulando sozinha nem fundo atrás.
- Título de abertura abaixo do rosto, nunca sobre testa/boca (`Corte.tsx` posiciona por layout).
- Logo AdamiCast do PNG `assets/marca/logo-adamicast-branco.png`, canto superior direito, ~190 px. Nunca recortar o logo do próprio vídeo (fica serrilhado).
- Apoios grandes e pertinentes, fotográficos para objeto/lugar; SVG só para diagrama. Motion contido: o convidado é o tema.

## Fechamento de patrocinadores (obrigatório)

Todo corte termina com `D:\fechamento.mp4` (logo AdamiCast + patrocinadores, ~5 s, 1080×1920, 30 fps, vinheta sonora). Pedro troca o arquivo no mesmo caminho quando os patrocinadores mudam.

- Ler no momento de cada export; nunca reutilizar cópia de outro projeto. Hash registrado na verificação.
- Sem editar: sem cortar, sem mexer no volume, sem sobrepor legenda/marca.
- `finalize_with_closing.py` faz tudo: renderiza mudo com `withFechamento`, recodifica o áudio uma vez (concat AAC por cópia atrasa 23 ms e estala na emenda) e verifica PCM alinhado (SNR ≥ 20 dB). Falha se o fechamento não bater com o corte em resolução ou fps (codec e perfil de áudio não importam: tudo é decodificado e recodificado); normalize sem barrado, nunca pule. Taxa de amostragem/canais diferentes (fechamento 44,1 kHz, alguns episódios 48 kHz) o script resolve sozinho reamostrando só o fechamento na mesma recodificação; o áudio do corte não muda.
- Arquivo ausente: pare e avise; não entregue sem fechamento.

## Invariantes

- Preservar ordem, pausas e áudio do corte; a única edição permitida sem pedido é aparar pontas sem sentido (acima). Exceção automática: o `finalize_with_closing.py` nivela o volume do corte em -14 LUFS (loudnorm, mesma duração, sem atraso; antes saía a -20/-25 LUFS, 28/10/2026); o fechamento entra intacto. Duração final = corte aparado + fechamento. Um áudio; cópias visuais mudas.
- Não inventar falas, identificação, dados, câmera ou reação. Imagem gerada é ilustrativa, não registro do fato.
- Concordância entre ASRs não é escuta humana: declarar revisão auditiva pendente quando houver dúvida corrigida por inferência.
- Geração paga (Magnific, banco de vídeo) só com autorização; imagem pelo Codex com a assinatura já está liberada para este fluxo.
- Entrega: 1080×1920, H.264, yuv420p, BT.709 limitado, AAC, fps da fonte. NVENC com bitrate alvo padrão de **25 Mbps** (`--hardware-acceleration=required --video-bitrate=25M`) e Chrome com ANGLE; detalhes em [gpu-local.md](references/gpu-local.md).
- Não declarar final com render em andamento. Publicar exige pedido próprio.

## Peças

- `scripts/new_project.py`: cria/atualiza o projeto a partir do bruto (modelo `assets/template`, `node_modules` por junction de `C:\Claude Code\cortes-verticais\_base`).
- `scripts/transcribe.py`: faster-whisper large-v3, português, tempo por palavra, CUDA. `--inicio/--fim/--prompt` retranscrevem só um trecho com o assunto (segunda passada).
- `scripts/build_captions.py`: páginas de legenda com `words` (novo ou `--enrich`).
- `scripts/analyze_framing.py` + `assets/modelos/` (YuNet rosto, SFace identidade, WeSpeaker voz; ONNX locais): quem fala e layout. Voz/co-visibilidade/movimento produzem hipóteses; áudio + vídeo confirmam. Voz fragmentada pode gerar vários IDs para a mesma pessoa; empate fica sem atribuição. `scripts/framing_rules.py` contém regras geométricas e de decisão testáveis.
- `scripts/cadastro.py`: grava voz e rosto de uma pessoa a partir de um trecho confirmado (`--fixo` para apresentador). `scripts/voice.py`: impressão de voz compartilhada com o analisador.
- `scripts/finalize_with_closing.py` (`--deliver`, travado por `review.status`; sem ele e com `--video-bitrate 6M` é a prévia) e `scripts/verify_export.py`.
- `scripts/folha_quadros.py`: vários instantes do MP4 numa imagem só, com o tempo escrito; com `--framing`, um por trecho de enquadramento.
- `assets/template/src`: `Corte.tsx` (lê `corte.json`), `Captions.tsx`, `Enquadramento.tsx`, `Apoios.tsx` (`KenBurns`, `BRoll`), `Fechamento.tsx`.
- Histórico e cortes antigos com componente próprio: [v2-aprovada.md](references/v2-aprovada.md), `assets/v2`.

Motor: Remotion (decisão 14/10/2026); HyperFrames não traz ganho para este formato.

## Detalhe sob demanda

- [direcao.md](references/direcao.md): regras de enquadramento, estúdio AdamiCast, apoios e B-roll, motion.
- [enquadramento-qa.md](references/enquadramento-qa.md): calibração das 3 câmeras, correção voz→pessoa e revisão das trocas; ler antes de aprovar enquadramento.
- [producao.md](references/producao.md): sincronização, exportação e QA quando fugir do fluxo padrão.
- [fluxo-enxuto.md](references/fluxo-enxuto.md): economia de cota e verificação antes do render.
- [referencias.md](references/referencias.md): só se Pedro pedir nova comparação de estilo.

## Modelo e custo

O fluxo padrão foi feito para rodar em Sonnet (esforço médio) numa conversa nova por corte; Opus só para mudar regra/script ou depurar enquadramento. Com pouca cota do Claude, Pedro pode pedir o mesmo corte direto no Codex (`$reels-adamicast`): a skill é idêntica nos dois (`~/.claude/skills` e `~/.codex/skills`, sincronizar a cada mudança).

## Modo motion (opcional, a pedido)

Variante com gráficos conceituais animados na palavra, a partir da skill `reel` (motor HyperFrames). Só quando Pedro pedir "versão com motion". Testada em 29/10/2026 no corte "Depressão não é tristeza, é apatia"; Pedro aprovou o conceito e pediu polir o visual. Receita, lições e pendências em [modo-motion.md](references/modo-motion.md).
