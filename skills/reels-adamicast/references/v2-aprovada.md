# Histórico do padrão — tela preenchida e pessoas empilhadas

> Corte novo: use o fluxo padrão do SKILL.md (`new_project.py` + `assets/template`). Este arquivo guarda as decisões de origem e os projetos antigos do Codex.

Em 14/10/2026, após aprovar o acabamento do primeiro piloto, Pedro rejeitou explicitamente os barrados desfocados do corte seguinte e enviou referência de duas vistas empilhadas. Esta correção substitui a permissão antiga de extensão desfocada e fade inferior. O vídeo revisado foi exportado e passou no QA técnico; não atribuir nova aprovação visual ao usuário sem ele confirmar.

## Enquadramento que vale daqui em diante

- Sem fundo/rodapé desfocado, tarja fixa ou máscara que dissolva o vídeo em preenchimento artificial.
- Uma pessoa: vídeo real pode cobrir 1080×1920. Ajustar crop aos movimentos e preservar cabeça, rosto e gestos; não reaplicar coordenadas cegamente.
- Várias pessoas ou troca de fala: preferir dois painéis de 1080×960 empilhados, sem espaço entre eles, em vez de duas colunas verticais estreitas. Referência enviada: convidado(s) em cima, apresentador(es) embaixo. Adaptar aos participantes reais disponíveis.
- Mesmo plano pode fornecer dois crops, sempre do mesmo instante, mudos e com uma única faixa de áudio. Não inventar câmera, pessoa ou reação.
- Legendas continuam brancas, com a palavra falada em amarelo (pedido explícito de Pedro em 14/10/2026, depois desta referência). Só a palavra ativa muda de cor; não adotar o resto da identidade da referência.
- No empilhado, testar legenda perto da divisão dos painéis, sem cobrir rostos; títulos abaixo dos rostos no painel superior. No individual, manter região legível e estável. Texto não deve esconder gestos essenciais.
- Apoios fotográficos grandes e motion contido continuam válidos. Evitar escurecer todo o rodapé a ponto de parecer outro barrado; preferir sombra local do texto quando bastar.

## Projeto local mais recente para reaproveitar

Base: sessão local de criação da skill.
- Projeto: `project/`.
- Pacote com mídia: `projeto-editavel-v2.zip`.
- MP4: `exports/antes-de-operar-vertical-v2.mp4`.
- Preview do layout: não incluído neste repositório.
- Snapshots: `../assets/v2/PodcastV2.tsx`, `Captions.tsx`, `Root.tsx`. São referências; dependem de timeline e mídia do projeto completo.

Exemplo técnico deste corte: 1080×1920, 30 fps, 44 s; main ocupa 1920 px de altura; empilhado usa duas janelas 1080×960, legenda começando em y=875. Não impor duração, offsets, falas ou marca a outro corte.

## Acabamento mantido do primeiro piloto

O piloto “A confissão no leito de morte” teve acabamento visual aprovado: fotografias de apoio grandes, legendas brancas, títulos abaixo do rosto, movimento discreto e marca fiel. Seus parâmetros antigos de fundo desfocado/fade foram substituídos pela correção acima. Hospital, sacramentos e dourado pertencem àquele contexto, não a todos os vídeos.

Fonte do piloto permanece em `../confissao-leito-morte/project` relativamente à base atual. Use como arquivo histórico, não como padrão de preenchimento.

QA da revisão atual: H.264/yuv420p, BT.709 limitado, AAC, 1320 frames, 44 s; áudio com hash de pacotes igual ao original, decodificação completa sem erro. Legendas entre 20–24,6 s têm sobreposição e seguem com revisão auditiva humana pendente. QA técnico e reprodução não certificam legendas nem aprovação estética.
