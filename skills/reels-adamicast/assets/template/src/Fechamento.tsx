import React from 'react';
import {AbsoluteFill, OffthreadVideo, Series, staticFile} from 'remotion';

// Fechamento de patrocinadores: public/fechamento.mp4, copiado de D:\fechamento.mp4 a cada export.
// Mudo aqui; o som do fechamento entra no mux final por cópia do AAC original.
export type FechamentoProps = {fechamentoFrames: number};

export const withFechamento = (Corte: React.FC, corteFrames: number): React.FC<FechamentoProps> => ({fechamentoFrames}) => (
  <Series>
    <Series.Sequence durationInFrames={corteFrames}><Corte/></Series.Sequence>
    {fechamentoFrames > 0 && <Series.Sequence durationInFrames={fechamentoFrames}>
      <AbsoluteFill style={{backgroundColor:'#000'}}>
        <OffthreadVideo src={staticFile('fechamento.mp4')} muted style={{width:1080,height:1920}}/>
      </AbsoluteFill>
    </Series.Sequence>}
  </Series>
);
