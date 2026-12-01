# GPU local — preferência de Pedro

Desktop verificado em 14/10/2026: NVIDIA GeForce RTX 3060, 12 GB. A presença de encoder no FFmpeg não basta; um teste pequeno confirma driver/encoder. Nunca inferir aceleração real só pelo nome de uma flag.

- Remotion/Chrome: CLI `--gl=angle`; configuração `Config.setChromiumOpenGlRenderer('angle')`; API Node `chromiumOptions: {gl: 'angle'}`. Config de CLI não é automaticamente aplicada à API. ANGLE seleciona backend; confirmar hardware se houver dúvida, sem prometer GPU para toda operação.
- Remotion H.264: após preflight NVENC, usar `--hardware-acceleration=required --video-bitrate=25M` ou API `hardwareAcceleration: 'required', videoBitrate: '25M'`. 25M (25 Mbps) é o bitrate alvo padrão solicitado por Pedro em 15/10/2026 para acompanhar a taxa informada do arquivo local. É uma taxa alvo, não garantia de bitrate exato ou de recuperação de detalhes da fonte. Não enviar CRF: na versão instalada, CRF com 'required' falha; com 'if-possible' desativa GPU. Evitar fallback silencioso.
- Helper `finalize_with_closing.py`: `--encoder auto` (padrão) testa NVENC e o prefere; `--encoder nvenc` exige GPU; `--encoder cpu` mantém CRF 18 quando houver motivo. `--video-bitrate` ajusta taxa do caminho NVENC. O motivo de CPU fica registrado no console.
- FFmpeg direto: preferir `h264_nvenc` para codificar, ajustando CQ/bitrate à qualidade; remux com `-c copy` dispensa recodificação e GPU. Decodificação CUDA e filtros CUDA só quando suportados pela cadeia e evitarem transferências desnecessárias.
- Faster-whisper: CUDA/float16 quando disponível; reutilizar modelo/cache, sem rodar outra transcrição para testar esta política.
- Não existe aceleração de GPU para todas as tarefas: layout, captura, leitura de disco e alguns filtros continuam usando CPU. Uso elevado da CPU não demonstra ausência da GPU.

A versão anterior da skill relatava um teste local sem ganho de tempo e com arquivo maior usando NVENC. Isso é observação daquele preset/fluxo, não proibição universal. Não repetir benchmark a cada corte: aproveitar medição pertinente; se mantiver CPU por desempenho/qualidade, explicitar a exceção. Não prometer economia numérica de tempo ou cota.

Fontes: https://www.remotion.dev/docs/gpu e https://www.remotion.dev/docs/options/hardware-acceleration . Revalidar opções ao trocar versões.
