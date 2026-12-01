# reels-adamicast

Corte bruto de podcast vira Reel vertical (Remotion). Veja `SKILL.md`.

## Configuração

Variáveis de ambiente lidas pelos scripts:

- `ADAMICAST_WORKDIR`: pasta de trabalho. `new_project.py` cria os projetos em `<WORKDIR>\cortes-verticais\<convidado>\<NN>\` e espera a base com `node_modules` em `<WORKDIR>\cortes-verticais\_base` (`npm install` com `assets/template/package.json`).
- `ADAMICAST_MEDIADIR`: pasta da mídia; a entrega fica ao lado do bruto, em `<convidado>\verticais\`.
- `ADAMICAST_FECHAMENTO`: MP4 de fechamento com patrocinadores, fornecido por você (1080x1920, mesmo fps e AAC do corte). Pode ser trocado por `--closing` em `finalize_with_closing.py`.

Sem a variável, o script para com mensagem dizendo qual definir.

## Modelos

`python scripts/baixar_modelos.py` baixa YuNet e SFace para `assets/modelos/`. O WeSpeaker (`wespeaker_en_voxceleb_resnet34.onnx`) é passo manual, veja o README da raiz.

Etapas que usam outras skills ou ferramentas (`corte-opus` para o bruto, Codex CLI para imagens de apoio) são opcionais; pule se não tiver.
