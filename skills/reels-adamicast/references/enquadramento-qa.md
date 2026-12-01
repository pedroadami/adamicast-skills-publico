# Calibrar falante e conferir centro

Correção de 11/11/2026. O automático propõe hipóteses; a revisão decide identidade. Não confundir câmera ativa com pessoa ativa.

## Cadastro de voz e rosto

Padrão desde 16/11/2026. Troca a escuta por corte por uma confirmação por episódio. Medido no episódio 503 (7 cortes, 4 pessoas): voz cadastrada num corte reconhece a pessoa nos outros (própria 0,6–0,75; outra pessoa ≤ 0,43); rosto cadastrado acertou 72 de 72 trilhas; convidados não vazam para outro episódio; Pedro e a coapresentadora são reconhecidos em outro episódio. Os trechos que Pedro havia confirmado no lote saíram com o solo certo (antes: 0 s de solo).

- `C:\Claude Code\cortes-verticais\_cadastro\fixos.json`: Pedro e a coapresentadora, já cadastrados. Refazer só se o reconhecimento cair (microfone ou estúdio novo).
- `C:\Claude Code\cortes-verticais\<convidado>\cadastro.json`: convidados do episódio. Antes do primeiro corte:
  1. Rode `new_project.py` no primeiro corte: gera a transcrição e um `framing.json` provisório (apresentadores já reconhecidos).
  2. Em `speech[]` e `shots[]`, ache um trecho de 10 s ou mais na câmera dos convidados dominado por uma voz que não é de apresentador.
  3. Convidado único: cadastre direto. Dois ou mais: corte o trecho (`ffmpeg -ss <de> -to <ate> -i "<bruto>" -c copy trecho.mp4`), envie a Pedro e pergunte quem fala, esquerda ou direita. O outro convidado é cadastrado num trecho em que domina a voz ainda não reconhecida; o script avisa se voz ou rosto saírem iguais aos de alguém já cadastrado (cadastro trocado).
  4. `python scripts/cadastro.py --source "<bruto>" --nome <apelido> --de <s> --ate <s> --rosto <posição da esquerda para a direita, começa em 1>`. Tempos do bruto (projeto aparado: somar `--inicio`). Abra o `cadastro-<apelido>.jpg` gravado e confira a pessoa.
  5. `new_project.py ... --refazer-enquadramento` em cada corte do episódio.
- Voz e rosto podem vir de cortes diferentes: `--rosto N --quadro <s>` sem `--de/--ate` atualiza só o rosto. Prefira rosto grande e de frente (câmera lateral), não o da central.
- Limites: rosto de perfil pode não bater com o cadastro (a coapresentadora na central); a fala dela fica dividida, que é o lado seguro. Pessoa que o detector não vê não entra no dividido: conferir quadros e ajustar à mão. Voz sobreposta fica indecisa. `--speaker-map` vale por cima do cadastro para exceções.
- `analyze_framing.py ... --debug` imprime a semelhança de cada rosto com o cadastro.

## Procedimento por corte (sem cadastro)

1. Confira plano de cada câmera e registre quem ocupa cada posição: câmera 1 Pedro/coapresentadora; câmera 2 central com 3–4 pessoas; câmera 3 com 1–2 convidados. Posições horizontais mudam entre câmeras. Confira perfis, pessoas parcialmente encobertas e rostos que o detector deixou de ver.
2. Rode analisador. `shots[].faces` lista pessoa, caixa facial mediana e ordem horizontal das tracks. `speech[]` informa tempos, voz, pessoa e plano para localizar cada fala. `voices[].scores` contém pontuações de visibilidade/atividade, não probabilidades. `voices[].person=null` significa associação incerta. Mais IDs de voz que participantes pode ser fragmentação da mesma voz. Até uma associação com margem alta pode estar errada se quem ouve gesticula.
3. Veja **e ouça** ao menos fala limpa de cada participante presente no corte, com movimento sincronizado. Confirme cada transição de voz e mudança de câmera; revise também trechos curtos e interjeições. Não identificar voz por texto transcrito, gênero presumido, mão mexendo ou câmera selecionada. Se boca estiver escondida pelo microfone, compare timbre e contexto audiovisual com outra fala limpa do mesmo participante. Sem evidência suficiente, mantenha incerto.
4. Corrija matches entre câmeras e voz→pessoa em JSON local ao corte. Se um grupo de voz misturar pessoas, use `turns`, em vez de forçar todas as ocorrências à mesma pessoa. Não reutilize IDs em outro corte; eles mudam com detector/fonte/limiar. Após regenerar, compare novamente IDs e posições antes de reaplicar calibração.
5. Regere `framing.json` e confira início, meio e fim de cada solo; bordas das mudanças; cada painel de dividido; `topo` durante apoios. Meça `u=(cx_face-x_crop)/w_crop`: alvo 0,50, faixa 0,45–0,55. Centro impossível na fonte, cabeça cortada, vizinho cobrindo falante ou pessoa ausente exigem ajuste de layout/intervalo; não declarar aprovação automática.
6. Registre tempos conferidos, nomes/posições, correções e pendências em `enquadramento-revisao.md` no projeto. `review.status=pending_audio_visual_review` na saída é deliberado: gerar JSON não aprova identidade, e esse status trava `--deliver`. Depois de Pedro aprovar a prévia, grave `aprovado_pedro` (único valor aceito além de `cadastro_voz_rosto`; texto livre não libera). Antes de entregar, revisão audiovisual precisa estar concluída; quadros estáticos e verificação técnica do MP4 não substituem essa etapa.

## JSON de calibração

Exemplo ilustrativo; IDs e tempos abaixo **não** são mapa universal do estúdio. Chaves são opcionais.

```json
{
  "shots": {"2": [0, 1, 2, 3]},
  "voices": {"0": 1, "1": 2, "7": 1, "8": null},
  "turns": [{"start": 12.1, "end": 14.9, "person": 0}]
}
```

- `shots`: índice do plano, começando em 0 → IDs globais corretos para cada track em ordem de x. Quantidade precisa bater com tracks detectadas; não recupera rosto ausente. Duas pessoas no mesmo plano precisam de IDs diferentes.
- `voices`: ID do grupo de voz → ID da pessoa; vários grupos podem apontar à mesma pessoa. `null` remove associação duvidosa.
- `turns`: intervalos em segundos da **fonte usada na análise**; sobrescrevem voz por palavra cujo ponto médio cai no intervalo. `person:null` mantém incerto. Evite intervalos sobrepostos; se existirem, último prevalece. Confira início/fim no preview porque decisão acompanha limites de palavras e `--min-seg` pode ampliar dividido em troca curta.

```powershell
python scripts/analyze_framing.py --source <fonte.mp4> --transcript <transcript.json> --out <framing.json> --speaker-map <speaker-map.json> --avoid x,y,w,h
```

Também aceito em `new_project.py --speaker-map <speaker-map.json>`; isso refaz enquadramento. Guarde mapa e informe-o ao regenerar: sem parâmetro, analisador recalcula hipóteses sem calibração manual. Preserve cópia do `framing.json` ajustado antes de regenerar.

## Limites que exigem revisão

- Microfone cobre boca; gestos de quem escuta podem dominar atividade. Heurística não garante falante correto.
- WeSpeaker agrupa fragmentos de áudio, sem garantia de um grupo por pessoa. Fala sobreposta/risada/trecho curto exige revisão.
- SFace pode dividir uma identidade entre ângulos ou misturar pessoas; conferir contato visual entre planos e corrigir `shots` quando necessário.
- Detector pode omitir perfil/de costas. Central com quatro pessoas e só dois rostos detectados precisa de ajuste manual do grupo; nunca concluir que participantes ausentes do detector não existem.
- Fonte multicam já editada só permite usar ângulo presente naquele instante. Não congelar reação antiga para simular câmera disponível.

## Regressão do motor

`python -m unittest discover -s tests -v` verifica centro com vizinho, voz fragmentada, empate de dupla e trocas curtas. Testes geométricos/decisórios não comprovam acerto de voz em episódio real.
