"""Standalone player generator. Edit this template, then rerun the notebook export cell."""
import json
import math

_DEFAULTS = {'v0': 1.0, 'DR': 1.0, 'phi0': 0.0, 'duration': 8.0, 'seed': 42, 'max_dt': 0.0005, 'alpha': 1.0}

def make_active_brownian_player(**parameters):
    """Build an offline player using notebook parameters (duration in displayed time units)."""
    unknown = parameters.keys() - _DEFAULTS.keys()
    if unknown:
        raise TypeError(f"Unknown player parameters: {sorted(unknown)}")
    config = {**_DEFAULTS, **parameters}
    for name, value in config.items():
        if not isinstance(value, (int, float)) or not math.isfinite(value):
            raise ValueError(f"{name} must be finite")
        if name not in {"phi0", "seed"} and value < 0:
            raise ValueError(f"{name} must be nonnegative")
    for name in ('DR', 'alpha', 'duration', 'max_dt'):
        if config[name] <= 0:
            raise ValueError(f"{name} must be positive")
    config["seed"] = int(config["seed"]) & 0xffffffff
    encoded = json.dumps(config, allow_nan=False).replace("<", "\\u003c")
    return _TEMPLATE.replace("__PLAYER_DEFAULTS__", encoded)

_TEMPLATE = r"""<!doctype html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Active Brownian and run-and-tumble motion</title><style>
:root{color-scheme:dark;font-family:system-ui,sans-serif;background:#080e1c;color:#edf5ff}*{box-sizing:border-box}body{margin:0;padding:24px}main{max-width:1120px;margin:auto}h1{font-size:28px;margin:0 0 10px}p{color:#a8bad0;font-size:14px;line-height:1.6}.panel{background:#0c1629;border:1px solid #23384f;border-radius:14px;overflow:hidden}.plots{display:grid;grid-template-columns:1fr 1fr}.plot{margin:0;min-width:0;padding:18px 10px;border-bottom:1px solid #23384f}.plot h2{font-size:18px;margin:0 10px 12px;color:#edf5ff}.legend{display:flex;flex-wrap:wrap;gap:8px 18px;margin:0 10px 8px;font-size:13px;line-height:1.6}.legend span{display:inline-flex;align-items:center;gap:7px}.swatch{display:inline-block;width:24px;border-top:3px solid var(--color);flex-shrink:0}.swatch.dashed{border-top-style:dashed}.plot figcaption{margin:8px 10px 0;color:#b7c9df;font-size:14px;line-height:1.65}.plot figcaption p{margin:8px 0}.plot strong{color:#edf5ff}canvas{display:block;width:100%;height:420px}.controls{padding:22px;border-top:1px solid #23384f}.parameters{display:grid;grid-template-columns:repeat(4,1fr);gap:24px;margin-bottom:22px}label{display:block;color:#b7c9df;font-size:14px}output{float:right;color:#6ce6ef}input[type=range]{width:100%;accent-color:#6ce6ef;cursor:pointer;margin-top:12px}.transport{display:flex;gap:12px;align-items:center;flex-wrap:wrap}button,select{border:1px solid #38536d;border-radius:7px;padding:9px 14px;background:#14273e;color:#edf5ff;cursor:pointer}button:focus-visible,input:focus-visible,select:focus-visible{outline:2px solid #ff85c8;outline-offset:3px}#play{background:#6ce6ef;color:#080e1c;font-weight:600;min-width:80px}.timeline{flex:1;min-width:180px}#clock{font:13px monospace;min-width:105px}.note{font-size:12px;color:#93a9c2;margin:14px 0 0}#status{font:13px monospace;color:#6ce6ef;min-height:24px;margin:14px 0}
@media(max-width:750px){body{padding:12px}.plots{grid-template-columns:1fr}canvas{height:330px}.parameters{grid-template-columns:repeat(2,1fr);gap:16px}.controls{padding:16px}}
</style></head>
<body><main><h1>Active Brownian vs run-and-tumble motion</h1>
<p>dx/dt = v₀ cos φ &nbsp; · &nbsp; dy/dt = v₀ sin φ &nbsp; · &nbsp; dφ/dt = √(2D_R) η(t)<br>All particles start at the origin with the same initial angle. τ = 1/D_R.</p>
<p>ABP: continuous angular diffusion (cyan). RTP: straight runs and instantaneous uniform turns at Poisson rate α. The marked RTP particle and its full trail are lime green. Both have the same speed and no translational noise. Set α = D_R to match persistence: their mean and radial MSD then agree, but their paths, angular harmonics and centred variances differ.</p>
<div class="panel"><div class="plots">
<figure class="plot"><h2>1. ABP: gradual changes of direction</h2>
<div class="legend"><span><i class="swatch" style="--color:#ff85c8"></i>Pink: marked particle + full path</span><span><i class="swatch" style="--color:#6ce6ef"></i>Cyan dots: other particles</span></div>
<canvas id="motion" role="img" aria-label="ABP particles with the complete marked trajectory from the origin"></canvas>
</figure>
<figure class="plot"><h2>2. RTP: straight runs with sudden turns</h2>
<div class="legend"><span><i class="swatch" style="--color:#b8ff65"></i>Lime: marked particle + full path</span><span><i class="swatch" style="--color:#94a3b8"></i>Grey dots: other particles</span></div>
<canvas id="rtpMotion" role="img" aria-label="RTP ensemble with a bright lime full trajectory and marked tumble corners"></canvas>
</figure>
<figure class="plot"><h2>3. How widely do particles spread?</h2>
<div class="legend"><span><i class="swatch" style="--color:#6ce6ef"></i>ABP · parallel</span><span><i class="swatch" style="--color:#ff85c8"></i>ABP · perpendicular</span><span><i class="swatch dashed" style="--color:#b8ff65"></i>RTP · parallel</span><span><i class="swatch dashed" style="--color:#b7a0ff"></i>RTP · perpendicular</span></div>
<canvas id="variance" role="img" aria-label="Logarithmic centred variance versus time: four labelled ABP and RTP curves"></canvas>
<figcaption>Variance versus t/τ (log–log). Parallel/perpendicular refer to the initial heading. Lines: theory; circles: ABP; squares: RTP. Early parallel variance: ABP ∝ t⁴, RTP ∝ t³.</figcaption></figure>
<figure class="plot"><h2>4. How fast is the initial heading forgotten?</h2>
<div class="legend"><span><i class="swatch" style="--color:#6ce6ef"></i>ABP: continuous rotation</span><span><i class="swatch dashed" style="--color:#b8ff65"></i>RTP: sudden tumbles</span></div>
<canvas id="heading" role="img" aria-label="Second angular harmonic versus time with ABP and RTP legend"></canvas>
<figcaption>⟨cos[2(φ − φ₀)]⟩: ABP e^(−4D_R t), RTP e^(−αt). At α = D_R, ABP decays four times faster. Lines: theory; circles: ABP; squares: RTP.</figcaption></figure>
</div><div class="controls"><div class="parameters" id="parameters"></div>
<div class="transport"><button id="play" type="button">Play</button><button id="restart" type="button">Restart</button><button id="noise" type="button">New noise</button>
<label for="speed">Speed <select id="speed"><option value="0.5">0.5×</option><option value="1" selected>1×</option><option value="2">2×</option></select></label>
<div class="timeline"><label for="time">Time / τ</label><input id="time" type="range" min="0" max="8" step="0.01" value="0"></div><span id="clock"></span></div>
<button id="cancel" type="button" disabled>Cancel calculation</button><div id="calculation" role="status" aria-live="polite"></div><div id="status" role="status" aria-live="polite"></div>
<p class="note">All paths show the complete history up to the selected time. Move the time slider to the end to see the complete run. Changing a parameter recalculates both models with the same seed; New noise changes the seed. Playback speed affects only the display rate.</p>
<p class="note">Reference: <a style="color:#6ce6ef" href="https://doi.org/10.1103/PhysRevE.98.062121">Basu et al., Phys. Rev. E 98, 062121 (2018)</a>, Appendix C.</p>
</div></div></main><script>
'use strict';
const DEFAULTS=__PLAYER_DEFAULTS__;
const $=id=>document.getElementById(id),controls={};
for(const [key,label,min,max,step,value] of [
 ['v0','Propulsion speed v₀',0.1,3,0.1,1],['DR','Rotational diffusion D_R',0.1,3,0.1,1],
 ['alpha','Tumble rate α',0.1,3,0.1,1],
 ['phi0','Initial angle φ(0) [rad]',-3.14,3.14,0.01,0],
 ['duration','Duration / τ',0.05,30,0.05,8]]){
 const box=document.createElement('div');
 box.innerHTML=`<label for="${key}">${label} <output id="${key}Value">${value}</output></label><input id="${key}" type="range" min="${Math.min(min,DEFAULTS[key])}" max="${Math.max(max,DEFAULTS[key])}" step="any" value="${DEFAULTS[key]}">`;
 $('parameters').appendChild(box);controls[key]=$(key);
 controls[key].addEventListener('input',()=>{$(key+'Value').textContent=Number(controls[key].value).toFixed(2);});
 controls[key].addEventListener('change',recalculate);
}
const N=400,frames=240;
let rtpSamples=[],rtpStats=[],rtpHarmonics=[],abpHarmonics=[],rtpVertices=[],samples=[],angles=[],stats=[],model={},index=0,cursor=0,playing=false,lastStamp=null,seed=DEFAULTS.seed;
function randomSource(seedValue){let state=seedValue>>>0;return ()=>{state=(state+0x6D2B79F5)>>>0;let t=state;t=Math.imul(t^(t>>>15),t|1);t^=t+Math.imul(t^(t>>>7),t|61);return ((t^(t>>>14))>>>0)/4294967296;};}
function exact(u){
 const ell=model.v0/model.DR,m=ell*(-Math.expm1(-u));
 let vp,vt;
 if(u<0.05){vp=0;vt=0;let factorial=1;for(let n=1;n<15;n++){factorial*=n;if(n>=4)vp+=(Math.pow(-4,n)-12*Math.pow(-2,n)+32*Math.pow(-1,n))*Math.pow(u,n)/(12*factorial);if(n>=3)vt+=(16*Math.pow(-1,n)-Math.pow(-4,n))*Math.pow(u,n)/(12*factorial);}}
 else{vp=u+(Math.exp(-4*u)-12*Math.exp(-2*u)+32*Math.exp(-u)-21)/12;vt=u-(Math.exp(-4*u)-16*Math.exp(-u)+15)/12;}
 return {mx:m*Math.cos(model.phi0),my:m*Math.sin(model.phi0),vp:ell*ell*vp,vt:ell*ell*vt};
}
function rtpExact(u){
 const z=model.alpha*u/model.DR,ell=model.v0/model.alpha,m=ell*(-Math.expm1(-z));
 let vp=z-1+(2-z)*Math.exp(-z)-Math.exp(-2*z),vt=z-2+(z+2)*Math.exp(-z);
 if(z<0.05){vp=0;vt=0;let f=1;for(let n=1;n<15;n++){f*=n;if(n>=3){vp+=(2*(-1)**n-n*(-1)**(n-1)-(-2)**n)*z**n/f;vt+=(2*(-1)**n+n*(-1)**(n-1))*z**n/f;}}}
 return {mx:m*Math.cos(model.phi0),my:m*Math.sin(model.phi0),vp:ell*ell*vp,vt:ell*ell*vt};
}
function harmonic(phi){let total=0;for(const a of phi)total+=Math.cos(2*(a-model.phi0))/N;return total;}
function measure(x,y){
 let mx=0,my=0;for(let i=0;i<N;i++){mx+=x[i]/N;my+=y[i]/N;}
 const c=Math.cos(model.phi0),s=Math.sin(model.phi0);let vp=0,vt=0;
 for(let i=0;i<N;i++){const dx=x[i]-mx,dy=y[i]-my;vp+=(c*dx+s*dy)**2/N;vt+=(-s*dx+c*dy)**2/N;}
 return {mx,my,vp,vt};
}
function* simulationSteps(){
 setPlaying(false);model=Object.fromEntries(Object.entries(controls).map(([key,input])=>[key,Number(input.value)]));model.tau=1/model.DR;
 for(const [key,input]of Object.entries(controls))$(key+'Value').textContent=Number(input.value).toFixed(2);
 const random=randomSource(seed),x=new Float64Array(N),y=new Float64Array(N),phi=new Float64Array(N).fill(model.phi0);
 const rx=new Float64Array(N),ry=new Float64Array(N),rp=new Float64Array(N).fill(model.phi0);
 const wait=()=>-Math.log(1-random())/model.alpha;
 const next=Float64Array.from({length:N},wait);
 rtpSamples=[new Float64Array(2*N)];rtpStats=[measure(rx,ry)];rtpHarmonics=[1];abpHarmonics=[1];
 rtpVertices=[{t:0,x:0,y:0,a:model.phi0}];
 const frameDt=model.duration*model.tau/frames;
 samples=[new Float64Array(2*N)];angles=[phi[0]];stats=[measure(x,y)];
 let limit=0,maxStep=0;
 for(let frame=1;frame<=frames;frame++){
  const target=frame*frameDt,substeps=Math.ceil(frameDt/Math.min(DEFAULTS.max_dt,0.001*model.tau,0.002*target)),h=frameDt/substeps,noise=Math.sqrt(2*model.DR*h);
  maxStep=Math.max(maxStep,h);
  for(let j=0;j<substeps;j++){
   yield ((frame-1)+j/substeps)/frames;
   for(let i=0;i<N;i+=2){
   const radius=Math.sqrt(-2*Math.log(Math.max(random(),Number.EPSILON))),theta=2*Math.PI*random();
   for(let offset=0;offset<2;offset++){
    const q=i+offset;
    x[q]+=model.v0*Math.cos(phi[q])*h;y[q]+=model.v0*Math.sin(phi[q])*h;
    phi[q]+=noise*radius*(offset===0?Math.cos(theta):Math.sin(theta));
   }
  }
  }
  // Exact exponential event times; split each straight run at every tumble.
  const previous=(frame-1)*frameDt;
  for(let i=0;i<N;i++){
   let t=previous;
   while(next[i]<=target){
    rx[i]+=model.v0*Math.cos(rp[i])*(next[i]-t);ry[i]+=model.v0*Math.sin(rp[i])*(next[i]-t);
    t=next[i];rp[i]+=(2*random()-1)*Math.PI;
    if(i===0)rtpVertices.push({t,x:rx[i],y:ry[i],a:rp[i]});
    next[i]=t+wait();
   }
   rx[i]+=model.v0*Math.cos(rp[i])*(target-t);ry[i]+=model.v0*Math.sin(rp[i])*(target-t);
  }
  const rSnapshot=new Float64Array(2*N);
  for(let i=0;i<N;i++){rSnapshot[2*i]=rx[i];rSnapshot[2*i+1]=ry[i];limit=Math.max(limit,Math.abs(rx[i]),Math.abs(ry[i]));}
  rtpSamples.push(rSnapshot);rtpStats.push(measure(rx,ry));rtpHarmonics.push(harmonic(rp));abpHarmonics.push(harmonic(phi));
  const snapshot=new Float64Array(2*N);
  for(let i=0;i<N;i++){snapshot[2*i]=x[i];snapshot[2*i+1]=y[i];limit=Math.max(limit,Math.abs(x[i]),Math.abs(y[i]));}
  samples.push(snapshot);angles.push(phi[0]);stats.push(measure(x,y));
 }
 model.limit=Math.max(1e-6,limit*1.08);model.dt=maxStep;
 index=0;cursor=0;$('time').max=model.duration;$('time').step=model.duration/frames;
 resize();
}
function setup(id){const canvas=$(id),ctx=canvas.getContext('2d'),w=canvas.clientWidth,h=canvas.clientHeight;ctx.fillStyle='#0c1629';ctx.fillRect(0,0,w,h);ctx.font='12px system-ui';return {ctx,w,h};}
function drawMotion(){
 const {ctx,w,h}=setup('motion'),L=model.limit,scale=Math.min(w-100,h-100)/(2*L),cx=w/2,cy=h/2;
 const px=x=>cx+x*scale,py=y=>cy-y*scale;
 ctx.lineWidth=1;ctx.strokeStyle='#23384f';ctx.fillStyle='#a8bad0';
 for(let j=-2;j<=2;j++){
  const v=j*L/2;ctx.beginPath();ctx.moveTo(px(-L),py(v));ctx.lineTo(px(L),py(v));ctx.stroke();ctx.beginPath();ctx.moveTo(px(v),py(-L));ctx.lineTo(px(v),py(L));ctx.stroke();
  ctx.fillText(v.toPrecision(2),px(v)-10,py(-L)+22);ctx.fillText(v.toPrecision(2),px(-L)-40,py(v)+4);
 }
 ctx.fillText('x',w/2,h-10);ctx.fillText('y',16,h/2);ctx.fillText('Full path from origin → current time',16,23);
 const p=samples[index];ctx.fillStyle='#6ce6ef';ctx.globalAlpha=0.55;
 for(let j=1;j<N;j++){ctx.beginPath();ctx.arc(px(p[2*j]),py(p[2*j+1]),2,0,2*Math.PI);ctx.fill();}ctx.globalAlpha=1;
 ctx.strokeStyle='#ff85c8';ctx.lineWidth=2.5;ctx.beginPath();
 const first=0;for(let j=first;j<=index;j++){const q=samples[j];j===first?ctx.moveTo(px(q[0]),py(q[1])):ctx.lineTo(px(q[0]),py(q[1]));}ctx.stroke();
 const bx=px(p[0]),by=py(p[1]),a=angles[index];ctx.fillStyle='#ffd0e9';ctx.beginPath();ctx.arc(bx,by,5,0,2*Math.PI);ctx.fill();
 ctx.strokeStyle='#ff85c8';ctx.lineWidth=2;ctx.beginPath();ctx.moveTo(bx,by);const tx=bx+20*Math.cos(a),ty=by-20*Math.sin(a);ctx.lineTo(tx,ty);ctx.stroke();
 ctx.beginPath();ctx.moveTo(tx-7*Math.cos(a-0.5),ty+7*Math.sin(a-0.5));ctx.lineTo(tx,ty);ctx.lineTo(tx-7*Math.cos(a+0.5),ty+7*Math.sin(a+0.5));ctx.stroke();
 ctx.strokeStyle='#edf5ff';ctx.lineWidth=1;ctx.beginPath();ctx.arc(px(0),py(0),5,0,2*Math.PI);ctx.stroke();
 const mean=exact(model.duration*index/frames);ctx.strokeStyle='#edf5ff';ctx.beginPath();ctx.moveTo(px(mean.mx)-5,py(mean.my));ctx.lineTo(px(mean.mx)+5,py(mean.my));ctx.moveTo(px(mean.mx),py(mean.my)-5);ctx.lineTo(px(mean.mx),py(mean.my)+5);ctx.stroke();
}
function drawVariance(){
 const {ctx,w,h}=setup('variance'),left=76,right=w-22,top=36,bottom=h-55;
 const umin=model.duration/frames,umax=model.duration;
 let ymin=Infinity,ymax=0;
 for(let j=1;j<=frames;j++){const e=exact(model.duration*j/frames),r=rtpExact(model.duration*j/frames);ymin=Math.min(ymin,e.vp,e.vt,r.vp,r.vt);ymax=Math.max(ymax,e.vp,e.vt,r.vp,r.vt,stats[j].vp,stats[j].vt,rtpStats[j].vp,rtpStats[j].vt);}
 ymin*=0.5;ymax*=1.4;
 const logxmin=Math.log10(umin),logxmax=Math.log10(umax),logymin=Math.log10(ymin),logymax=Math.log10(ymax);
 const px=u=>left+(Math.log10(u)-logxmin)/(logxmax-logxmin)*(right-left),py=v=>bottom-(Math.log10(v)-logymin)/(logymax-logymin)*(bottom-top);
 ctx.strokeStyle='#23384f';ctx.fillStyle='#a8bad0';ctx.lineWidth=1;
 for(let n=Math.ceil(logxmin);n<=Math.floor(logxmax);n++){const xx=px(10**n);ctx.beginPath();ctx.moveTo(xx,top);ctx.lineTo(xx,bottom);ctx.stroke();ctx.fillText((10**n).toPrecision(1),xx-12,bottom+22);}
 const ystep=Math.max(1,Math.ceil((logymax-logymin)/5));
 for(let n=Math.ceil(logymin);n<=Math.floor(logymax);n+=ystep){const yy=py(10**n);ctx.beginPath();ctx.moveTo(left,yy);ctx.lineTo(right,yy);ctx.stroke();ctx.fillText('1e'+n,28,yy+4);}
 for(const [key,color]of [['vp','#6ce6ef'],['vt','#ff85c8']]){
  ctx.strokeStyle=color;ctx.lineWidth=2;ctx.beginPath();
  for(let j=0;j<=300;j++){const u=10**(logxmin+(logxmax-logxmin)*j/300),e=exact(u);j?ctx.lineTo(px(u),py(e[key])):ctx.moveTo(px(u),py(e[key]));}ctx.stroke();
  ctx.fillStyle=color;
  for(let j=1;j<=index;j+=3){const value=stats[j][key];if(value<ymin||value>ymax)continue;ctx.beginPath();ctx.arc(px(model.duration*j/frames),py(value),2,0,2*Math.PI);ctx.fill();}
 }
 for(const [key,color]of [['vp','#b8ff65'],['vt','#b7a0ff']]){
  ctx.strokeStyle=color;ctx.setLineDash([6,4]);ctx.beginPath();
  for(let j=0;j<=300;j++){const u=10**(logxmin+(logxmax-logxmin)*j/300),v=rtpExact(u)[key];j?ctx.lineTo(px(u),py(v)):ctx.moveTo(px(u),py(v));}ctx.stroke();ctx.setLineDash([]);
  ctx.fillStyle=color;for(let j=1;j<=index;j+=3){const v=rtpStats[j][key];if(v<ymin||v>ymax)continue;ctx.fillRect(px(model.duration*j/frames)-2,py(v)-2,4,4);}
 }
 ctx.fillStyle='#a8bad0';ctx.fillText('t / τ' ,w/2,h-10);ctx.fillText('Spread about the mean · theory + simulation',16,23);ctx.save();ctx.translate(14,(top+bottom)/2);ctx.rotate(-Math.PI/2);ctx.textAlign='center';ctx.fillText('Variance [length²]',0,0);ctx.restore();
}
function drawRtpMotion(){
 const {ctx,w,h}=setup('rtpMotion'),L=model.limit,scale=Math.min(w-100,h-100)/(2*L),px=x=>w/2+x*scale,py=y=>h/2-y*scale;
 ctx.lineWidth=1;ctx.strokeStyle='#23384f';ctx.fillStyle='#a8bad0';
 for(let j=-2;j<=2;j++){
  const v=j*L/2;ctx.beginPath();ctx.moveTo(px(-L),py(v));ctx.lineTo(px(L),py(v));ctx.moveTo(px(v),py(-L));ctx.lineTo(px(v),py(L));ctx.stroke();
  ctx.fillText(v.toPrecision(2),px(v)-10,py(-L)+22);ctx.fillText(v.toPrecision(2),px(-L)-40,py(v)+4);
 }
 ctx.fillText('Full path · squares mark tumble events',16,23);
 const p=rtpSamples[index],t=model.duration*model.tau*index/frames;
 ctx.fillStyle='#94a3b8';ctx.globalAlpha=0.35;for(let i=1;i<N;i++){ctx.beginPath();ctx.arc(px(p[2*i]),py(p[2*i+1]),2,0,2*Math.PI);ctx.fill();}ctx.globalAlpha=1;
 ctx.strokeStyle='#b8ff65';ctx.lineWidth=3;ctx.beginPath();ctx.moveTo(px(0),py(0));let a=model.phi0;
 for(const v of rtpVertices){if(v.t>t)break;ctx.lineTo(px(v.x),py(v.y));a=v.a;}
 ctx.lineTo(px(p[0]),py(p[1]));ctx.stroke();
 ctx.fillStyle='#b8ff65';for(const v of rtpVertices){if(v.t>t)break;if(v.t>0)ctx.fillRect(px(v.x)-2.5,py(v.y)-2.5,5,5);}
 ctx.beginPath();ctx.arc(px(p[0]),py(p[1]),6,0,2*Math.PI);ctx.fill();ctx.strokeStyle='#080e1c';ctx.lineWidth=1.5;ctx.stroke();
 ctx.strokeStyle='#b8ff65';ctx.lineWidth=2.5;
 const bx=px(p[0]),by=py(p[1]),tx=bx+24*Math.cos(a),ty=by-24*Math.sin(a);
 ctx.beginPath();ctx.moveTo(bx,by);ctx.lineTo(tx,ty);ctx.moveTo(tx-7*Math.cos(a-0.5),ty+7*Math.sin(a-0.5));ctx.lineTo(tx,ty);ctx.lineTo(tx-7*Math.cos(a+0.5),ty+7*Math.sin(a+0.5));ctx.stroke();
 const e=rtpExact(model.duration*index/frames);ctx.strokeStyle='#edf5ff';ctx.lineWidth=1;ctx.beginPath();ctx.moveTo(px(e.mx)-5,py(e.my));ctx.lineTo(px(e.mx)+5,py(e.my));ctx.moveTo(px(e.mx),py(e.my)-5);ctx.lineTo(px(e.mx),py(e.my)+5);ctx.stroke();
 ctx.beginPath();ctx.arc(px(0),py(0),5,0,2*Math.PI);ctx.stroke();
 ctx.fillStyle='#a8bad0';ctx.fillText('x',w/2,h-10);ctx.fillText('y',16,h/2);
}
function drawHeading(){
 const {ctx,w,h}=setup('heading'),left=55,right=w-25,top=75,bottom=h-55;
 const px=u=>left+u/model.duration*(right-left),py=v=>bottom-(v+0.15)/1.2*(bottom-top);
 ctx.fillStyle='#a8bad0';ctx.fillText('Heading memory: second angular harmonic',16,23);
 ctx.fillText('ABP: exp(−4D_R t) · RTP: exp(−αt)',16,45);
 ctx.strokeStyle='#38536d';ctx.beginPath();ctx.moveTo(left,top);ctx.lineTo(left,bottom);ctx.lineTo(right,bottom);ctx.stroke();
 for(const v of [0,0.5,1])ctx.fillText(String(v),20,py(v)+4);
 for(const u of [0,model.duration/2,model.duration])ctx.fillText(u.toFixed(1),px(u)-10,bottom+20);
 for(const [rate,data,color]of [[4,abpHarmonics,'#6ce6ef'],[model.alpha/model.DR,rtpHarmonics,'#b8ff65']]){
  const isRtp=data===rtpHarmonics;ctx.setLineDash(isRtp?[6,4]:[]);ctx.lineWidth=2;ctx.strokeStyle=color;ctx.beginPath();for(let j=0;j<=300;j++){const u=model.duration*j/300;j?ctx.lineTo(px(u),py(Math.exp(-rate*u))):ctx.moveTo(px(u),py(1));}ctx.stroke();
  ctx.setLineDash([]);ctx.fillStyle=color;for(let j=0;j<=index;j+=3){const x=px(model.duration*j/frames),y=py(data[j]);if(isRtp)ctx.fillRect(x-2,y-2,4,4);else{ctx.beginPath();ctx.arc(x,y,2,0,2*Math.PI);ctx.fill();}}
 }
 ctx.fillStyle='#a8bad0';ctx.fillText('t / τ',w/2,h-12);ctx.save();ctx.translate(12,(top+bottom)/2);ctx.rotate(-Math.PI/2);ctx.textAlign='center';ctx.fillText('Mean cos[2(φ − φ₀)]',0,0);ctx.restore();
}
function draw(){if(!ready)return;drawMotion();drawVariance();drawRtpMotion();drawHeading();const u=model.duration*index/frames,e=exact(u);$('time').value=u;$('clock').textContent=`t/τ = ${u.toFixed(2)}`;$('status').textContent=`τ_ABP = ${model.tau.toFixed(3)}   τ_RTP = ${(1/model.alpha).toFixed(3)}   Δt ≤ ${model.dt.toPrecision(3)}   ⟨x⟩: ${stats[index].mx.toFixed(3)} (exact ${e.mx.toFixed(3)})`;}
function resize(){for(const id of ['motion','variance','rtpMotion','heading']){const c=$(id),dpr=window.devicePixelRatio||1;c.width=Math.round(c.clientWidth*dpr);c.height=Math.round(c.clientHeight*dpr);c.getContext('2d').setTransform(dpr,0,0,dpr,0,0);}if(samples.length)draw();}
function setPlaying(value){playing=value;lastStamp=null;$('play').textContent=value?'Pause':'Play';}
$('play').addEventListener('click',()=>{if(index===frames){index=0;cursor=0;}setPlaying(!playing);draw();});
$('restart').addEventListener('click',()=>{setPlaying(false);index=0;cursor=0;draw();});
$('noise').addEventListener('click',()=>{seed++;recalculate();});
$('time').addEventListener('input',()=>{setPlaying(false);index=Math.min(frames,Math.round(Number($('time').value)/model.duration*frames));cursor=index;draw();});
window.addEventListener('resize',resize);
function tick(stamp){if(playing){if(lastStamp!==null){cursor=Math.min(frames,cursor+Math.min((stamp-lastStamp)/1000,0.1)*30*Number($('speed').value));index=Math.floor(cursor);draw();if(index===frames)setPlaying(false);}lastStamp=stamp;}requestAnimationFrame(tick);}

let calculationId=0,ready=false;
function calculationControls(busy){
 for(const id of ['play','restart','time'])$(id).disabled=busy||!ready;
 $('cancel').disabled=!busy;
}
$('cancel').addEventListener('click',()=>{
 calculationId++;ready=false;setPlaying(false);calculationControls(false);
 $('calculation').textContent='Calculation cancelled. Change a parameter or choose New noise to run again.';
});
async function recalculate(){
 const ticket=++calculationId;ready=false;setPlaying(false);calculationControls(true);
 $('calculation').textContent='Calculating… 0%';
 // Let the browser paint progress and accept input before doing work.
 await new Promise(resolve=>setTimeout(resolve,0));
 if(ticket!==calculationId)return;
 try{
  const simulation=simulationSteps();let result;
  do{
   const deadline=performance.now()+12;let operations=0;
   do{result=simulation.next();operations++;}
   while(!result.done&&performance.now()<deadline&&operations<1000);
   if(ticket!==calculationId)return;
   if(!result.done){
    $('calculation').textContent=`Calculating… ${Math.min(99,Math.floor(100*result.value))}%`;
    await new Promise(resolve=>setTimeout(resolve,0));
    if(ticket!==calculationId)return;
   }
  }while(!result.done);
  ready=true;calculationControls(false);$('calculation').textContent='Ready';resize();
 }catch(error){
  if(ticket!==calculationId)return;
  ready=false;calculationControls(false);$('calculation').textContent='Calculation failed: '+error.message;
  console.error(error);
 }
}

recalculate();requestAnimationFrame(tick);
</script></body></html>
"""
