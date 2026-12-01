# Modo motion (skill `reel` com pele AdamiCast)

Teste de 29/10/2026 (corte já editado, 85 s, 3 planos). Veredito de Pedro: mais animado que o estilo parado de podcast, cada gráfico ilustra de fato a fala; **visual ainda genérico, simplista, com cara de IA** (desenhos e motions). Aprovado extrair o que presta e polir a identidade.

## Receita
1. Instalar/usar a skill `reel` da pasta de skills do agente em uso (`~/.claude/skills/reel` ou `~/.codex/skills/reel`; motor em `modelo/`). Projeto fora do F:, em `C:\Claude Code\reel-<slug>\` (sem nome de convidado na pasta).
2. Pele: copiar `assets/motion/pele-resolvida.json` para a raiz do projeto e `assets/motion/fonts/Outfit.ttf` para `motor/assets/fonts/`. Cores: fundo #121310, destaque #e8a000, apoio #ffd23f, acento #d1b383. Funciona sem tocar no kit.
3. Corte já limpo: pular o motor de corte (`cp` para `corte/clean.mp4`, `preparar.py --de-corte`).
4. Escrever só `src/beats.js` e `vsl.json`. Referência de uso: `assets/motion/exemplo-beats-apatia.js` e `exemplo-minutagem-apatia.md`.
5. Fechamento `D:\fechamento.mp4` e logo AdamiCast NÃO vêm da skill `reel`: emendar pelo `finalize_with_closing.py` deste skill (ainda não integrado; ver pendências).

## O que vale reaproveitar (kit da skill `reel`)
- `K.panel` (steps), `K.section`, `K.chain`: gráfico conceitual que revela itens na palavra. Maior ganho sobre o estilo atual.
- `K.at`/`K.end`/`K.wt`: âncora por frase, erra alto se a palavra não existe. Sincronia sem número chutado.
- `K.stack`, `K.pill`, `K.stamp`: lettering no peito.
- `K.layout`, `K.punch`, `K.mouthCaps` + `rastrear-boca.py`: troca de câmera e legenda que segue a boca.
- Verificação: `zona-segura-dom.mjs --strict` (achou 2 letterings sobre os botões do Reels), `audio-final-vsl.sh` (2 passadas, -14 LUFS), `verificar.py`, `sfx-enxuto.js` (<= 0,8 SFX/s).

## Lições do teste
- Máquina: sem whisper-cli, usar faster-whisper GPU e `preparar.py --de-corte`. OpenCV 5 global não tem Haar: venv com `opencv<5` + `mediapipe` (rosto.py, rastrear-boca.py).
- `preparar.sh` assume 1 plano fixo. Corte com vários planos: montar `corte/clean-916.mp4` com crop por plano (ele pega sozinho). Plano aberto 16:9 → 9:16 vira zoom 2,2x e fica mole: preferir cortar fora ou avisar.
- `vsl.json`: medir `splitPos`; o padrão (26%) corta a testa. Aqui 10%.
- `npx hyperframes snapshot` envia os quadros a um serviço externo de descrição (Gemini) sem avisar. Aceitável em corte já publicado; evitar em material inédito.
- Nome de terceiro vira "M." pela regra R11 e a legenda fica estranha: preferir cortar a frase. Aqui apresentadores não aparecem; só o convidado fala.
- Custo: ~32 min de agente para 85 s. Render ~2 min por passada.

## Pendências (polir)
- **Identidade visual**: ilustrações e motions genéricos. Trocar o ar "IA" por desenho próprio AdamiCast (traço, iconografia, tipografia de peso, texturas) antes de produzir em série.
- Integrar logo + fechamento + título de abertura do fluxo padrão.
- Painéis aparecem quase vazios entre os reveals: acelerar o primeiro item.
- Sem CTA/palavra-código neste corte.
