import React from 'react';
import {OffthreadVideo, staticFile, useCurrentFrame, useVideoConfig} from 'remotion';
import framing from './framing.json';

// Le framing.json (scripts/analyze_framing.py) e desenha a pessoa certa: solo 1080x1920 ou dois paineis 1080x960.
// Janelas em pixels da fonte; corte seco entre trechos. Video sempre mudo (audio unico no componente principal).
type Box = {x: number; y: number; w: number; h: number};
type Seg = {start: number; end: number; layout: 'solo' | 'stack'; speaker: number | null; people: number; panels: Box[]; topo: Box};
const segs = framing.segments as Seg[];
const src = framing.source;

export const useSegmento = (): Seg => {
  const t = useCurrentFrame() / useVideoConfig().fps;
  return segs.find(s => t >= s.start && t < s.end) ?? segs[segs.length - 1];
};

// Uma janela da fonte preenchendo um painel (mesma proporcao, entao a escala serve nos dois eixos).
export const Janela: React.FC<{box: Box; top: number; height: number; file?: string}> = ({box, top, height, file = 'source.mp4'}) => {
  const s = 1080 / box.w;
  return <div style={{position:'absolute',left:0,top,width:1080,height,overflow:'hidden'}}>
    <OffthreadVideo src={staticFile(file)} muted style={{position:'absolute',width:src.width*s,height:src.height*s,left:-box.x*s,top:-box.y*s,maxWidth:'none'}}/>
  </div>;
};

// Camada de pessoas. `topo` = so a pessoa principal no painel de cima (cenas com apoio embaixo).
export const Pessoas: React.FC<{modo?: 'auto' | 'topo'}> = ({modo = 'auto'}) => {
  const seg = useSegmento();
  if (modo === 'topo') return <Janela box={seg.topo} top={0} height={960}/>;
  return seg.layout === 'solo'
    ? <Janela box={seg.panels[0]} top={0} height={1920}/>
    : <>{seg.panels.map((b, i) => <Janela key={i} box={b} top={i * 960} height={960}/>)}</>;
};

// Altura sugerida da legenda: perto da divisao no empilhado, rodape no solo.
export const legendaTop = (seg: Seg) => (seg.layout === 'stack' ? 875 : 1475);
