import React from 'react';
import {AbsoluteFill, Sequence, Img, Audio, staticFile, useCurrentFrame, useVideoConfig, interpolate, spring} from 'remotion';
import '@fontsource/anton'; import '@fontsource/inter/400.css'; import '@fontsource/inter/700.css';
const C={ungu:'#5b2a86',unguTua:'#3d1d5c',kuning:'#ffde59',hijau:'#0e2a26',putih:'#ffffff'};
const WPS=2.7, GAP=0.6;
export const sceneSecs=s=>s.secs||Math.max(3.5,(s.narration||'').split(/\s+/).length/WPS+GAP);
export const calcFrames=(d,fps)=>Math.round(d.scenes.reduce((a,s)=>a+sceneSecs(s),0)*fps)+fps;

const KenBurns=({src})=>{const f=useCurrentFrame();const {durationInFrames:d}=useVideoConfig();
 const s=interpolate(f,[0,d],[1,1.08]);
 return <AbsoluteFill><Img src={staticFile(src)} style={{width:'100%',height:'100%',objectFit:'cover',transform:`scale(${s})`}}/>
  <AbsoluteFill style={{background:'linear-gradient(180deg,rgba(14,42,38,.55) 0%,rgba(0,0,0,0) 30%,rgba(0,0,0,.15) 55%,rgba(14,42,38,.92) 100%)'}}/></AbsoluteFill>};

const Bg=({s,i})=>{
 if(s.image) return <KenBurns src={s.image}/>;
 const bgs=[C.unguTua,C.hijau,C.ungu];
 const f=useCurrentFrame();
 return <AbsoluteFill style={{background:bgs[i%3]}}>
  <div style={{position:'absolute',width:1400,height:1400,borderRadius:'50%',border:`3px solid ${C.kuning}`,opacity:.12,left:-500+f*0.6,top:900}}/>
  <div style={{position:'absolute',width:900,height:900,borderRadius:'50%',background:C.kuning,opacity:.06,right:-400,top:-300+f*0.4}}/>
 </AbsoluteFill>};

const Headline=({text,big,first})=>{const f=useCurrentFrame();const {fps}=useVideoConfig();
 const words=(text||'').split(' ');
 return <div style={{fontFamily:'Anton',color:C.putih,fontSize:big?150:104,lineHeight:1.02,textTransform:'uppercase',textShadow:'0 6px 30px rgba(0,0,0,.35)'}}>
  {words.map((w,k)=>{const p=first?1:spring({frame:f-k*3,fps,config:{damping:14}});
   const hi=/^\d{4}/.test(w)||k===words.length-1&&big;
   return <span key={k} style={{display:'inline-block',marginRight:24,opacity:p,transform:`translateY(${(1-p)*60}px)`,color:hi?C.kuning:C.putih}}>{w}</span>})}
 </div>};

const Captions=({text,secs})=>{const f=useCurrentFrame();const {fps}=useVideoConfig();
 const w=(text||'').split(/\s+/).filter(Boolean);const chunks=[];for(let i=0;i<w.length;i+=5)chunks.push(w.slice(i,i+5).join(' '));
 if(!chunks.length)return null;
 const per=(secs-GAP)*fps/chunks.length;const idx=Math.min(chunks.length-1,Math.floor(f/per));
 return <div style={{position:'absolute',left:70,right:70,bottom:230,textAlign:'center'}}>
  <span style={{fontFamily:'Inter',fontWeight:700,fontSize:46,color:C.putih,background:'rgba(61,29,92,.82)',padding:'10px 22px',borderRadius:14,lineHeight:1.5,boxDecorationBreak:'clone',WebkitBoxDecorationBreak:'clone'}}>{chunks[idx]}</span></div>};

const Pill=({text})=> text?<div style={{display:'inline-block',background:C.kuning,color:C.unguTua,fontFamily:'Inter',fontWeight:700,fontSize:34,letterSpacing:2,padding:'10px 26px',borderRadius:40,marginBottom:28}}>{text}</div>:null;

const PhotoFrame=({src})=> <div style={{position:'relative',width:620,height:720,margin:'0 auto 40px'}}>
  <div style={{position:'absolute',inset:0,transform:'translate(22px,22px)',background:C.ungu,borderRadius:36}}/>
  <div style={{position:'absolute',inset:0,borderRadius:36,overflow:'hidden',background:C.unguTua,display:'flex',alignItems:'center',justifyContent:'center'}}>
   {src?<Img src={staticFile(src)} style={{width:'100%',height:'100%',objectFit:'cover'}}/>:
   <div style={{fontFamily:'Inter',fontWeight:700,fontSize:40,color:C.kuning,letterSpacing:4,textAlign:'center'}}>[FOTO TOKOH]<br/><span style={{fontSize:26,color:'#fff',opacity:.7}}>diisi admin</span></div>}
  </div></div>;

const Scene=({s,i,secs,label})=>{const f=useCurrentFrame();
 const big=i===0||s.style==='quote'||s.style==='stat';
 const p=interpolate(f,[0,8],[i===0?1:0,1],{extrapolateRight:'clamp'});
 return <AbsoluteFill>
  <Bg s={s} i={i}/>
  <AbsoluteFill style={{padding:'0 80px',justifyContent:s.image?'flex-end':'center',paddingBottom:s.image?420:0,opacity:p}}>
   {s.style==='tokoh'&&<PhotoFrame src={s.photo}/>}
   {i===0&&<div><Pill text={label}/></div>}
   {s.style==='quote'&&<div style={{fontFamily:'Anton',fontSize:220,color:C.kuning,lineHeight:.6,height:110}}>“</div>}
   <Headline text={s.onscreen} big={big} first={i===0}/>
  </AbsoluteFill>
  {s.narration&&<Captions text={s.narration} secs={secs}/>}
  {s.vo&&<Audio src={staticFile(s.vo)} volume={1}/>}
  {(s.sfx||[]).map((x,k)=><Sequence key={k} from={x.at||0}><Audio src={staticFile(x.file)} volume={x.vol||0.4}/></Sequence>)}
 </AbsoluteFill>};

const Chrome=({logo})=> <>
 <div style={{position:'absolute',top:70,left:70,background:'#fff',borderRadius:24,padding:'14px 16px',boxShadow:'0 8px 30px rgba(0,0,0,.25)'}}>
  <Img src={staticFile(logo)} style={{height:110,display:'block'}}/></div>
 <div style={{position:'absolute',bottom:80,left:0,right:0,textAlign:'center',fontFamily:'Inter',fontSize:28,color:'rgba(255,255,255,.85)',letterSpacing:1}}>
  aisnujawabarat.santrivisioner.id · Jabar Emas Butuh Santri Cerdas</div></>;

export const Reel=({data})=>{const {fps}=useVideoConfig();let t=0;
 return <AbsoluteFill style={{background:C.hijau}}>
  {data.scenes.map((s,i)=>{const secs=sceneSecs(s);const from=Math.round(t*fps);t+=secs;
   return <Sequence key={i} from={from} durationInFrames={Math.round(secs*fps)+(i===data.scenes.length-1?fps:0)}><Scene s={s} i={i} secs={secs} label={data.label}/></Sequence>})}
  {data.music&&<Audio src={staticFile(data.music)} loop volume={(f)=>interpolate(f,[0,30,calcFrames(data,fps)-45,calcFrames(data,fps)],[0,data.vo?0.08:0.18,data.vo?0.08:0.18,0],{extrapolateLeft:'clamp',extrapolateRight:'clamp'})}/>}
  <Chrome logo={data.logo||'logo/logo-warna.png'}/>
 </AbsoluteFill>};
