import React from 'react';
import {interpolate, useCurrentFrame, useVideoConfig} from 'remotion';
import data from './timeline.json';

type Word = {text: string; start: number; end: number};
type Page = {start: number; end: number; text: string; words?: Word[]};
const clamp = {extrapolateLeft: 'clamp', extrapolateRight: 'clamp'} as const;

// Legenda branca; a palavra falada acende em `accent` com um pulo curto (karaoke contido).
// Paginas sem `words` (timeline antigo) caem no texto branco puro. Gerar words: scripts/build_captions.py.
export const Captions: React.FC<{top?: number; accent?: string}> = ({top = 1475, accent = '#FFD23F'}) => {
  const frame = useCurrentFrame();
  const {fps} = useVideoConfig();
  const time = frame / fps;
  const page = (data.pages as Page[]).find(p => time >= p.start && time < p.end);
  if (!page) return null;
  const words = page.words ?? [];
  // palavra ativa segura ate a proxima comecar: sem piscar em pausas curtas
  let active = -1;
  words.forEach((w, i) => { if (time >= w.start) active = i; });
  return <div style={{position:'absolute',left:92,top,width:850,textAlign:'center',color:'#fff',fontFamily:'Segoe UI, Arial, sans-serif',fontSize:58,fontWeight:650,lineHeight:1.15,letterSpacing:-.8,whiteSpace:'pre-line',textWrap:'balance',textShadow:'0 3px 8px #000, 0 1px 2px #000, 0 0 24px #000',WebkitTextStroke:'1px rgba(0,0,0,.6)',paintOrder:'stroke fill',translate:`0px ${interpolate(frame-page.start*fps,[0,5],[7,0],clamp)}px`}}>
    {words.length ? words.map((w, i) => {
      const on = i === active;
      const pop = on ? interpolate(frame - w.start * fps, [0, 3, 7], [1, 1.07, 1], clamp) : 1;
      return <React.Fragment key={i}>{i > 0 && ' '}<span style={{display:'inline-block',color:on?accent:'#fff',scale:pop}}>{w.text}</span></React.Fragment>;
    }) : page.text}
  </div>;
};
