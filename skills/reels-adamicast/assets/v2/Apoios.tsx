import React from 'react';
import {Img, OffthreadVideo, Sequence, interpolate, staticFile, useCurrentFrame, useVideoConfig} from 'remotion';

// Apoios com movimento contido. Cada um ocupa uma janela (painel) e entra/sai por fade + leve escala.
// `at`/`dur` em segundos no tempo do corte. Usar dentro do componente principal, como o PhotoPair.
type Janela = {top?: number; height?: number; at: number; dur: number};
const clamp = {extrapolateLeft: 'clamp', extrapolateRight: 'clamp'} as const;

const Moldura: React.FC<{top: number; height: number; total: number; zoom: [number, number]; drift?: number; children: (style: React.CSSProperties) => React.ReactNode}> = ({top, height, total, zoom, drift = 0, children}) => {
  const f = useCurrentFrame(); // local à Sequence
  const p = f / total;
  return <div style={{position:'absolute',left:0,top,width:1080,height,overflow:'hidden',opacity:interpolate(f,[0,8,total-8,total],[0,1,1,0],clamp)}}>
    {children({width:'100%',height:'100%',objectFit:'cover',scale:interpolate(p,[0,1],zoom),translate:`${drift*p}px 0px`})}
  </div>;
};

// Imagem parada ganha vida: zoom lento (Ken Burns) com deriva horizontal opcional (px).
export const KenBurns: React.FC<Janela & {src: string; zoom?: [number, number]; drift?: number}> = ({src, top = 960, height = 960, at, dur, zoom = [1.04, 1.12], drift = 0}) => {
  const {fps} = useVideoConfig(), total = Math.round(dur * fps);
  return <Sequence from={Math.round(at * fps)} durationInFrames={total} layout="none">
    <Moldura top={top} height={height} total={total} zoom={zoom} drift={drift}>{s => <Img src={staticFile(src)} style={s}/>}</Moldura>
  </Sequence>;
};

// B-roll em vídeo: sempre mudo (o áudio do corte segue único). `from` = segundo inicial dentro do clipe.
export const BRoll: React.FC<Janela & {src: string; from?: number}> = ({src, top = 960, height = 960, at, dur, from = 0}) => {
  const {fps} = useVideoConfig(), total = Math.round(dur * fps);
  return <Sequence from={Math.round(at * fps)} durationInFrames={total} layout="none">
    <Moldura top={top} height={height} total={total} zoom={[1.03, 1.08]}>{s => <OffthreadVideo src={staticFile(src)} muted trimBefore={Math.round(from * fps)} style={s}/>}</Moldura>
  </Sequence>;
};
