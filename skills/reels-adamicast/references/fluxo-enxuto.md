# Fluxo enxuto: preservar qualidade, reduzir trabalho do agente

Economia buscada por menos pesquisa, contexto desnecessário, reconstrução e iterações. Não prometer percentual de redução da cota: consumo depende do modelo/tarefa e o saldo da conta não identifica custo de um corte. Tempo de render e consumo de cota não são medidas intercambiáveis.

## Começo rápido

1. Localize projeto aprovado e runtime disponível. Inspecione apenas metadados, amostras e arquivos envolvidos. Não escaneie discos/repositórios inteiros nem recarregue todo catálogo de ferramentas/skills.
2. Reutilize projeto e versões instaladas. Não rode `create-video@latest`, reinstale dependências ou migre de motor se a base já serve. Se precisar instalar no novo diretório, use lockfile e cache npm; não copie caches gigantes para entrega.
3. Reutilize transcript/timeline/assets apenas com fonte e mapa temporal compatíveis. Guarde hash da fonte. Uma transcrição large-v3 com português explícito e palavras é base; segundo passe só em dúvidas reais.
4. Use componente aprovado como ponto de partida. Reavalie crop, marca, duração/fps e cada cue; não despeje arquivos do episódio anterior no novo resultado.
5. Gere uma boa imagem por função visual necessária. Um tríptico pode resolver três conceitos ligados; não precisa gerar vídeo de apoio se zoom/revelação da imagem já serve. Não repetir geração só por variedade.

## Verificar antes do render longo

- Sem extensão desfocada/fade de rodapé; use tela preenchida ou painéis empilhados. Um still por layout alterado, mais fronteiras que tenham risco visual. Agrupe inspeções independentes. Corrija topo vazio, rosto coberto, letras pequenas e sobras sem intenção antes de exportar.
- Prévia local com áudio testa sincronismo/motion. Em navegador, clique Play de verdade se áudio não começar; comando programático de play pode ficar bloqueado por autoplay. Verifique estado e clocks antes de tratar como bug da composição.
- Render completo depois de resolver quadros. Enquanto renderiza, faça trabalho independente e espere blocos de até 60 s; evite polling a cada segundo e comentários repetidos sem mudança.
- Revisão de áudio/cabeçalho não exige renderizar imagem de novo se os frames estão corretos. Preserve master/cache enquanto houver revisões; não misture parâmetros incompatíveis nem concatene segmentos sem validação.

## Cor e áudio — caminho já observado

Configure `colorSpace: 'bt709'` na API de render, ou `--color-space=bt709` no CLI. Configuração CLI não é automaticamente herdada pela API Node. JPEG + padrão de cor do Remotion 4 produziu full-range/bt470bg na V1; não repetir esse padrão inadvertidamente.

Leia `ffprobe` antes de remux. Se master já for H.264/yuv420p/BT.709 limitado, copie só o vídeo; o áudio nunca é copiado: `finalize_with_closing.py` nivela o corte em -14 LUFS e recodifica junto com o fechamento. Se faixa/matriz estiverem erradas, converta pixels corretamente; mudar apenas cabeçalhos não corrige cor. Alinhamento por PCM (SNR) comprova sincronia, não inteligibilidade ou correção das legendas.

A verificação já roda dentro do `finalize_with_closing.py` e grava `<nome>-verification.json` ao lado do MP4; não reconstruir outro script a cada corte. Avulsa, sobre um export existente:

```powershell
python scripts/verify_export.py --source 'C:\projeto\public\source.mp4' --audio-ref 'C:\exports\<nome>-tmp\corte-14lufs.wav' --video 'C:\exports\vertical.mp4' --closing 'D:\fechamento.mp4' --output 'C:\exports\verification.json'
```

O exemplo usa caminhos a substituir. Rode dentro da skill ou use caminho absoluto do script. Para fps convertido, informe `--fps`. `--audio-copy` só vale pra export antigo com áudio copiado sem fechamento; no fluxo atual reprova, porque o áudio é nivelado e recodificado.

## Documentação e conclusão

Guarde timeline, legendas, origem/prompts dos assets e um QA curto. Evite versões duplicadas de relatórios iguais. Não repita pesquisa das referências já analisadas. Não faça geração, render ou revisão de vídeo apenas para testar uma atualização textual da skill.

Manter verificações de formato, voz, sincronia, texto legível e integridade. Economia não é pular critérios de aceitação. Não delegar por rotina; isso pode aumentar contexto/cota.
