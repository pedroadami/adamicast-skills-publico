import React from 'react';
import {Composition} from 'remotion';
import {Corte} from './Corte';
import {FechamentoProps, withFechamento} from './Fechamento';
import corte from './corte.json';

const ComFechamento = withFechamento(Corte, corte.frames);

export const RemotionRoot: React.FC = () => (
  <Composition id={corte.id} component={ComFechamento} defaultProps={{fechamentoFrames: 150} as FechamentoProps}
    calculateMetadata={({props}) => ({durationInFrames: corte.frames + props.fechamentoFrames})}
    durationInFrames={corte.frames} fps={corte.fps} width={1080} height={1920}/>
);
