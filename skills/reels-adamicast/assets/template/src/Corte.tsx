import React from 'react';
import {AbsoluteFill, Audio, Img, interpolate, staticFile, useCurrentFrame, useVideoConfig} from 'remotion';
import {Captions} from './Captions';
import {Pessoas, legendaTop, useSegmento} from './Enquadramento';
import {BRoll, KenBurns} from './Apoios';
import corte from './corte.json';

// Corte vertical padrao de Pedro. Tudo que muda de um corte pro outro mora em corte.json:
// titulo de abertura, apoios (imagem/B-roll) e trechos sem legenda. Pessoas e legendas vem de framing.json e timeline.json.
type Apoio = {tipo: 'imagem' | 'video'; src: string; at: number; dur: number; painel?: 'baixo' | 'cheio'; from?: number; drift?: number};
const clamp = {extrapolateLeft: 'clamp', extrapolateRight: 'clamp'} as const;
const ACCENT = corte.accent ?? '#d1b383';

const Titulo: React.FC<{top: number}> = ({top}) => {
  const frame = useCurrentFrame(), {fps} = useVideoConfig();
  const t = corte.titulo; if (!t) return null;
  const end = t.ate * fps;
  return <div style={{position:'absolute',left:0,top,width:1080,height:425,background:'linear-gradient(transparent,rgba(8,10,8,.62) 38%,rgba(8,10,8,.45) 72%,transparent)',opacity:interpolate(frame,[0,8,end-10,end],[1,1,1,0],clamp)}}>
    <div style={{position:'absolute',left:90,top:91,right:140,translate:`0px ${interpolate(frame,[0,12],[18,0],clamp)}px`}}>
      {t.kicker && <div style={{color:ACCENT,fontSize:29,fontWeight:600,letterSpacing:3,marginBottom:16}}>{t.kicker}</div>}
      <div style={{color:'#fff',fontSize:80,fontWeight:700,lineHeight:1.04,letterSpacing:-2,textShadow:'0 3px 15px #000',whiteSpace:'pre-line'}}>{t.texto}</div>
    </div>
  </div>;
};

// Logo oficial em PNG (assets/marca da skill). Nunca recortar o logo do proprio video.
const Marca: React.FC = () => <Img src={staticFile('logo-adamicast-branco.png')} style={{position:'absolute',right:110,top:70,width:190,filter:'drop-shadow(0 2px 6px rgba(0,0,0,.5))'}}/>;

export const Corte: React.FC = () => {
  const frame = useCurrentFrame(), {fps} = useVideoConfig(), t = frame / fps;
  const seg = useSegmento();
  const apoios = (corte.apoios ?? []) as Apoio[];
  const apoioAgora = apoios.find(a => t >= a.at && t < a.at + a.dur);
  const meiaTela = apoioAgora && apoioAgora.painel !== 'cheio';
  const semLegenda = (corte.semLegenda ?? []).some(([a, b]: number[]) => t >= a && t < b);
  return <AbsoluteFill style={{backgroundColor:'#121310',fontFamily:'Segoe UI, Arial, sans-serif',overflow:'hidden'}}>
    <Audio src={staticFile('source.mp4')}/>
    <Pessoas modo={meiaTela ? 'topo' : 'auto'}/>
    {apoios.map((a, i) => {
      const top = a.painel === 'cheio' ? 0 : 960, height = a.painel === 'cheio' ? 1920 : 960;
      return a.tipo === 'video'
        ? <BRoll key={i} src={a.src} at={a.at} dur={a.dur} from={a.from} top={top} height={height}/>
        : <KenBurns key={i} src={a.src} at={a.at} dur={a.dur} drift={a.drift ?? 0} top={top} height={height}/>;
    })}
    <div style={{position:'absolute',left:0,right:0,top:0,height:180,background:'linear-gradient(rgba(8,10,8,.3),transparent)'}}/>
    <Marca/>
    {corte.titulo && t < corte.titulo.ate && <Titulo top={seg.layout === 'stack' ? 470 : 1020}/>}
    {!semLegenda && <Captions top={meiaTela ? 875 : legendaTop(seg)}/>}
  </AbsoluteFill>;
};
