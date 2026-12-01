import React from 'react';
import {AbsoluteFill, Audio, Img, OffthreadVideo, interpolate, staticFile, useCurrentFrame} from 'remotion';
import {Captions} from './Captions';
import data from './timeline.json';
const clamp={extrapolateLeft:'clamp',extrapolateRight:'clamp'} as const;
const gold='#d1b383';

const Source:React.FC<{top?:number;width?:number;height:number;center:number;zoom?:number}>=({top=0,width=1080,height,center,zoom=1})=>{
 const scale=Math.max(width/1920,height/1080)*zoom;
 return <div style={{position:'absolute',left:0,top,width,height,overflow:'hidden'}}><OffthreadVideo src={staticFile('source.mp4')} muted style={{position:'absolute',width:1920*scale,height:1080*scale,left:width/2-center*scale,top:0,maxWidth:'none'}}/></div>;
};
const Panel:React.FC<{top:number;x:number;y:number;sourceWidth:number}>=({top,x,y,sourceWidth})=>{
 const scale=1080/sourceWidth;
 return <div style={{position:'absolute',top,left:0,width:1080,height:960,overflow:'hidden'}}><OffthreadVideo src={staticFile('source.mp4')} muted style={{position:'absolute',width:1920*scale,height:1080*scale,left:-x*scale,top:-y*scale,maxWidth:'none'}}/></div>;
};
const Stacked=()=> <><Panel top={0} x={1120} y={120} sourceWidth={800}/><Panel top={960} x={120} y={60} sourceWidth={855}/></>;
const Brand=()=> <div style={{position:'absolute',right:115,top:65,width:189,height:98,overflow:'hidden',mixBlendMode:'screen'}}><OffthreadVideo src={staticFile('source.mp4')} muted style={{position:'absolute',width:1920,height:1080,left:-1710,top:-17,maxWidth:'none',filter:'grayscale(1) brightness(.65) contrast(20)'}}/></div>;

const PhotoPair=()=>{
 const frame=useCurrentFrame();
 return <div style={{position:'absolute',top:1030,width:1080,height:890,overflow:'hidden'}}>
  {[{label:'Controle\nde peso',at:17.38},{label:'Fortalecimento\nmuscular',at:18.12}].map((item,i)=>{
   const reveal=interpolate(frame,[item.at*30,item.at*30+9],[0,1],clamp);
   return <div key={item.label} style={{position:'absolute',left:i*540,width:540,height:890,overflow:'hidden'}}>
    <Img src={staticFile('assets/cuidados.png')} style={{position:'absolute',height:890,width:1335,maxWidth:'none',left:(540-667.5)/2-i*667.5,scale:1.025-reveal*.025,filter:`grayscale(${1-reveal}) brightness(${.55+reveal*.45})`}}/>
    <div style={{position:'absolute',inset:0,background:'linear-gradient(rgba(8,10,10,.1),transparent 32%,rgba(8,10,10,.16) 54%,rgba(8,10,10,.35) 83%)'}}/>
    <div style={{position:'absolute',top:460,left:35,right:45,color:'#fff',opacity:reveal,translate:`0px ${(1-reveal)*20}px`}}>
     <div style={{fontSize:27,color:gold,letterSpacing:4,marginBottom:16}}>0{i+1}</div>
     <div style={{fontSize:i?46:55,lineHeight:1.07,fontWeight:650,whiteSpace:'pre-line',letterSpacing:-1.5,textShadow:'0 3px 12px #000'}}>{item.label}</div>
     <div style={{height:3,width:interpolate(frame,[item.at*30,item.at*30+15],[0,110],clamp),background:gold,marginTop:26}}/>
    </div>
   </div>;
  })}
  <div style={{position:'absolute',left:70,top:35,fontSize:28,color:gold,letterSpacing:4,fontWeight:600,textShadow:'0 2px 10px #000'}}>CUIDADO CONTÍNUO</div>
 </div>;
};

export const Podcast:React.FC=()=>{
 const frame=useCurrentFrame(), t=frame/30;
 const scene=data.scenes.find(s=>t>=s.start&&t<s.end)??data.scenes[data.scenes.length-1];
 const photos=scene.layout==='photo-pair', stacked=scene.layout==='stacked';
 return <AbsoluteFill style={{backgroundColor:'#111411',fontFamily:'Segoe UI, Arial, sans-serif',overflow:'hidden'}}>
  <Audio src={staticFile('source.mp4')}/>
  {stacked?<Stacked/>:<Source height={photos?1080:1920} center={scene.center} zoom={photos?1.3:1}/>}
  {photos&&<PhotoPair/>}
  <Brand/>
  {t<4.15&&<div style={{position:'absolute',left:0,top:540,width:1080,height:310,opacity:interpolate(frame,[0,8,112,125],[1,1,1,0],clamp)}}>
   <div style={{position:'absolute',left:86,top:30,right:135,translate:`0px ${interpolate(frame,[0,12],[15,0],clamp)}px`}}>
    <div style={{color:gold,fontSize:29,letterSpacing:3,fontWeight:600,marginBottom:20,textShadow:'0 2px 8px #000'}}>ANTES DE OPERAR</div>
    <div style={{color:'#fff',fontSize:83,fontWeight:700,lineHeight:1.04,letterSpacing:-2,textShadow:'0 3px 15px #000'}}>Você tem<br/>que cuidar.</div>
   </div>
  </div>}
  {t>=8.34&&t<10.14&&<div style={{position:'absolute',left:86,top:1130,color:gold,fontSize:46,fontWeight:650,letterSpacing:-.5,opacity:interpolate(frame,[250,258,295,304],[0,1,1,0],clamp)}}>O cuidado vem antes.</div>}
  {t>=24.72&&t<26.95&&<div style={{position:'absolute',left:86,top:1120,right:140,opacity:interpolate(frame,[742,752,796,808],[0,1,1,0],clamp)}}>
   <div style={{fontSize:27,letterSpacing:3,color:gold,marginBottom:16}}>NÃO É SÓ A CIRURGIA</div><div style={{fontSize:68,color:'#fff',fontWeight:650,lineHeight:1.04,textShadow:'0 3px 18px #000'}}>Toda a estrutura<br/>do corpo.</div>
  </div>}
  {t>=34.84&&t<37.58&&<div style={{position:'absolute',left:80,top:670,color:'#fff',fontSize:76,lineHeight:1.03,fontWeight:650,letterSpacing:-2,textShadow:'0 3px 18px #000',opacity:interpolate(frame,[1045,1054,1116,1127],[0,1,1,0],clamp)}}><span style={{fontSize:28,color:gold,letterSpacing:4}}>COMEÇA HOJE</span><br/>Atividade física.</div>}
  <Captions top={stacked?875:photos?830:1475}/>
 </AbsoluteFill>;
};
