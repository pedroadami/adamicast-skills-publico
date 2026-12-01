# Direção, cenas e enquadramento

Fluxo e padrão atual estão no SKILL.md; [v2-aprovada.md](v2-aprovada.md) guarda só o histórico das decisões. Documento abaixo complementa casos de layout/crop, sem reabrir uma exploração estética já resolvida. Padrão atual elimina barrados desfocados/fade e prefere pessoas em painéis empilhados; título abaixo do rosto e apoios fotográficos grandes permanecem.

## Escolher pela função da fala

O modelo (`assets/template`) faz quatro layouts. Não imponha quantidade de cenas ou proporção fixa de imagens. Um relato emocional pode manter o mesmo rosto por muito mais tempo.

| Layout | No modelo | Quando usar |
| --- | --- | --- |
| Solo | `layout: solo` em `framing.json` | Uma pessoa fala por ≥2,5 s: experiência, opinião, conclusão. Rosto centrado; legenda sem cobrir rosto |
| Dividido | `layout: stack` em `framing.json` | Troca rápida, reação, plano central com 4 pessoas. Dois painéis 1080×960; todos precisam existir na mídia |
| Apoio embaixo (padrão de apoio) | apoio com `painel: baixo` em `corte.json` | Objeto, lugar, processo que a fala descreve. Quem fala em cima (janela `topo`), imagem embaixo |
| Apoio em tela cheia | apoio com `painel: cheio` | Detalhe que exige área e atenção. Voz continua; retorno ao rosto planejado |

Apoio em cima com a pessoa embaixo e gráfico com pessoa em quadro pequeno (PiP) não existem no modelo e o primeiro contraria o padrão; só com pedido de Pedro e mudança no modelo.

Proporções são variáveis. Dois painéis horizontais de 1080×960 num canvas de 1080×1920 preenchem a tela empilhados, mas um gráfico com texto pequeno pede mais área. Nunca encolha fonte essencial para manter layout.

## Reenquadrar pessoas

Padrão: `scripts/analyze_framing.py` propõe planos, rostos, identidade entre câmeras, vozes, voz→pessoa e layout. Identidade exige revisão com áudio + vídeo; ver [enquadramento-qa.md](enquadramento-qa.md). Regras de Pedro:

- Só uma pessoa fala por um tempo (≥2,5 s) → só ela na tela, rosto centralizado. Não deixar quem fala encostado na borda com o vizinho ocupando metade do quadro.
- Diálogo com troca rápida → tela dividida. Voz de quem não está no plano (ex.: convidado respondendo enquanto a câmera mostra apresentadores) → dividido como reação.
- Câmera central com 4 pessoas → 2 em cima, 2 embaixo. Dois convidados com um falando muito mais → solo de quem fala, dividido nas trocas.
- **Estúdio AdamiCast (Pedro, 11/11/2026):** câmera 1 mostra Pedro + coapresentadora; câmera 2 é central e mostra 3 ou 4 participantes; câmera 3 mostra um ou dois convidados. Confirmar posições e nomes em cada plano; não supor que esquerda/direita da câmera seja identidade fixa entre ângulos. No central, agrupar por lados reais da mesa depois de conferir todos os participantes, convidados em cima. Rosto de perfil/de costas pode não ser detectado: a lista do automático não prova que só há aquelas pessoas. Preferir lateral do mesmo instante apenas quando arquivo dessa câmera estiver disponível e sincronizado; um bruto já alternado não contém automaticamente as outras câmeras.
- **Oclusão tem prioridade sobre layout (Pedro, 15/10/2026).** Se uma pessoa ou objeto bloquear a câmera, confira início e fim da obstrução e aproveite só o que permanece visível. Não force dividido nem painel de reação dos participantes encobertos, mesmo quando falam: mantenha áudio e ordem, usando convidado/participante visível no mesmo instante. Caso de convidado: foco no convidado enquanto Pedro e a coapresentadora estão obstruídos; dividido volta quando estiverem livres. Se nenhuma pessoa for aproveitável, use apoio pertinente breve ou outra câmera real do mesmo instante, se disponível; nunca reconstruir participantes nem buscar reação fora de tempo. O analisador não garante detecção de oclusão: revise quadros e ajuste os intervalos em `framing.json`.
- **Cabeça inteira, sempre** (correção de Pedro após a v3 do Bom Confessor, em que a cabeça do apresentador saiu cortada no painel de baixo). A janela protege cabelo acima do rosto (~0,5 altura do rosto) e queixo/pescoço, não só a caixa do rosto. Desviar de logo/selo nunca pode empurrar a janela pra cortar cabeça; se não houver espaço, aproximar um pouco.
- **Pessoa centrada, cabeça inteira.** Centro horizontal do rosto entre 45–55% da largura, também em solo com vizinho e no painel `topo`. Regra antiga de deslocar rosto para 62% foi retirada em 11/11/2026 após Pedro apontar descentralização. Preservar ombros e afastar vizinho quando possível; isso não pode empurrar rosto à borda. Se fonte/oclusão impedir, rever layout e registrar limitação, sem deformar nem inventar imagem.
- **Painel afastado e centrado** (Pedro, 15/10/2026, corte 10 de um episódio com dois convidados: painéis apertados e descentrados, quem estava perto da câmera aparecia só a cabeça). No dividido a pessoa fica no centro do painel, rosto ~21% da altura, janela até o peito de quem está mais perto; do vizinho só a cabeça é evitada (ombro dele pode aparecer). Grupo na borda pode não admitir centro: registrar limitação e rever layout; não aceitar silenciosamente nem ampliar só para compensar.
- Quem não fala no trecho pode sair do quadro; se ficar (reação no dividido), aparece inteiro.
- Convidado falando muito com o colega no plano: solo alterna com dividido (quem fala em cima, colega embaixo) a cada ~12 s, em fim de frase, ~4 s cada (`--solo-max`, `--respiro`). Pedido de Pedro; testado no corte 10 de um episódio com dois convidados (35 s do mesmo médico).
- Ajustes: `--solo-min` (tempo mínimo de fala pra virar solo), `--min-seg` (trecho mínimo), `--voice-threshold` (separar vozes parecidas: subir; voz única partida em duas: descer).
- Duas pessoas sempre juntas na mesma câmera: co-visibilidade não decide quem fala; movimento só sugere. Confirmar voz no vídeo com áudio. Empate permanece sem atribuição e usa dividido até calibrar. Vários IDs de voz podem pertencer à mesma pessoa.
- Limites: identidade entre câmeras e voz→pessoa são heurísticas; com pouca fala de alguém, a margem fica baixa e o script avisa. Conferir trecho com áudio e vídeo do instante avisado e todas as outras pessoas/trocas, mesmo sem `AVISO`. Plano largo com rosto pequeno limita o zoom (janela mínima) para não borrar.

Manual, quando o script não cobre:

1. Separe cenas de câmera do arquivo. Um salto de câmera reinicia a análise do crop.
2. Localize participantes por cena, confira rosto/gestos e associe a voz com evidência temporal. Evite rótulos definitivos quando houver fala sobreposta ou pessoa fora do quadro.
3. Escolha crop por trecho, estável dentro do plano. Suavize movimento de correção; não siga cada oscilação da cabeça.
4. Preserve testa, queixo e espaço para olhar. Gestos importantes fazem parte do enquadramento.
5. Troque participante ao mudar a fala quando houver imagem correspondente. Não corte mecanicamente durante toda interjeição; reação pode continuar visualmente relevante.

Geometria: para fonte W×H e painel w×h, `scale = max(w/W, h/H)` preenche o painel. A janela de crop na fonte mede `(w/scale) × (h/scale)`. Posicione essa janela ao redor da pessoa, limite às bordas da fonte e registre coordenadas em relação à imagem original. A resolução efetiva do recorte, não apenas a resolução total, determina nitidez.

Se um plano largo contém as duas pessoas, podem existir duas cópias visuais da mesma fonte com crops diferentes e áudio mudo. Se a fonte vertical contém apenas uma, não crie plano da outra por geração, expansão ou reenquadramento impossível. Use a pessoa disponível, imagem de apoio ou fonte adicional real.

## Texto e identidade

- Default proposto: branco, uma cor de destaque e sans-serif. Logo e cores aprovadas prevalecem. O preto/amarelo das referências não é automaticamente identidade do podcast.
- Legendas: uma ou duas linhas, frases curtas com sentido. Não dividir artigo/preposição de palavra seguinte quando isso prejudicar leitura.
- No canvas 1080×1920, começar testando legendas em 48–64 px e títulos em 64–88 px; ajustar à fonte e conferir em largura de 360 px. Valores são recomendações, não dados medidos nas referências.
- Começar com texto essencial dentro de x=90…930 e y=170…1590. Reserva maior à direita e abaixo ajuda a acomodar controles; essas margens não são garantia universal de UI. Validar preview no canal de destino.
- Escolher região de legenda por layout e manter estabilidade. Não sobrepor boca, nome, mãos essenciais ou dados do card. Se faltar espaço, reduzir conteúdo ou mudar layout.
- Título de 4–9 palavras pode resumir uma ideia; não precisa transcrever frase inteira nem tornar hipótese em certeza.

## Motion

Construa primeiro estado completamente legível. Depois anime:

- Entrada: revelar painel, mover 16–40 px ou variar escala de forma discreta.
- Ênfase: iluminar borda, sublinhar, ampliar detalhe, revelar próxima etapa ou realçar palavra-chave.
- Saída: limpar antes do próximo argumento, com corte ou transição breve.

Como ponto de partida a 30 fps: entrada de 6–10 frames; transição de layout de 10–18; saída de 4–8. Escale pela taxa de frames e pela leitura. Isso é proposta do kit, não duração medida dos vídeos.

Não use zoom repetitivo em toda frase, letras pulando continuamente, câmera perseguindo rosto ou efeitos gratuitos. Hold precisa durar o suficiente para compreender. Um corte seco bem situado pode ser melhor que uma transição animada.

## Camadas de movimento e B-roll

Pedido de Pedro (14/10/2026): podcast é parado, quer mais movimento, nada agressivo; o convidado continua sendo o tema central. As primeiras animações feitas por código ficaram simples demais, por isso a base virou fotografia. Camadas, da mais barata para a mais cara; subir só quando a de baixo não resolve:

1. **Legenda com palavra ativa** (sempre): já dá ritmo contínuo. `Captions.tsx`.
2. **Imagem com Ken Burns** (padrão para apoio): zoom 1,04→1,12 e deriva de até 40 px durante a fala. `KenBurns` em `Apoios.tsx`. Imagem gerada (Codex `imagegen`) ou real.
3. **B-roll em vídeo** (quando a fala descreve ação, lugar ou processo que uma foto parada não mostra): clipe mudo de 2–4 s. `BRoll` em `Apoios.tsx`. Fontes, nesta ordem: material do próprio cliente/episódio; banco Freepik via Magnific (`stock_search` com `content_type: video`, conferir licença e créditos antes de baixar); imagem já aprovada animada por `video_generate` (image-to-video, pago: pedir orçamento antes; prompt sem álcool/marca, a moderação bloqueia). Normalizar para 30 fps antes de montar.
4. **Transição entre layouts**: corte seco é o padrão. Quando houver troca de layout no meio de uma ideia, fade/slide de 8–12 frames. Sem whip, glitch, flash, shake ou zoom-punch.

Orçamento por corte:

- B-roll ou imagem preferencialmente em meia tela (painel 1080×960) com o convidado visível no outro painel. Tela cheia sem rosto: no máximo 3 s por vez.
- Rosto do convidado na tela em pelo menos ~70% do corte. Nunca cobrir o momento emocional, a frase de efeito ou a reação: aí é rosto.
- Um apoio novo a cada ~15–20 s é um teto, não meta. Corte de 45 s com dois apoios bons é melhor que cinco medianos.
- Clipe gerado é ilustrativo: não pode parecer registro do fato narrado (pessoa reconhecível, lugar real identificável, logo).

## Imagens, diagramas e cenas geradas

Preferência funcional: material real fornecido → fonte documental disponível → diagrama claro → ilustração gerada quando apropriada. Não trate essa ordem como obrigação se o usuário pedir outra abordagem.

Registre para cada asset: ID, caminho, finalidade, origem/URL ou prompt, natureza documental/ilustrativa, permissões conhecidas e texto associado. Disponível publicamente não equivale a autorizado para reutilização comercial. Prefira mídia própria, autorizada ou com licença compatível; registre pendências sem paralisar o restante.

Prompt de imagem adaptável:

```text
Crie uma ilustração de apoio para a frase real: [trecho da transcrição].
Ideia que precisa ficar clara: [conceito].
Uso: painel [superior/inferior/tela inteira], com proporção [proporção do painel].
Composição: [foco e espaço livre para legenda/título].
Estilo coerente com [identidade fornecida ou proposta neutra].
Sem texto embutido, números, estatísticas ou logos inventados.
Não representar esta ilustração como fotografia documental de um evento real.
```

Texto e números são sobrepostos pelo motor para permitir correção. Use cenas sem rosto quando bastarem; não substitua convidados reais por versões sintéticas. Gere quadros-chave aprováveis antes de investir em vídeo gerado, se animação programática da imagem já resolver.
