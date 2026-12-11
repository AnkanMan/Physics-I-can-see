"""Standalone player generator. Edit this template, then rerun the notebook export cell."""
import json
import math

_DEFAULTS = {'v0': 1.0, 'DR': 1.0, 'phi0': 0.0, 'duration': 8.0, 'seed': 42, 'max_dt': 0.0005}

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
    for name in ('DR', 'duration', 'max_dt'):
        if config[name] <= 0:
            raise ValueError(f"{name} must be positive")
    config["seed"] = int(config["seed"]) & 0xffffffff
    encoded = json.dumps(config, allow_nan=False).replace("<", "\\u003c")
    return _TEMPLATE.replace("__PLAYER_DEFAULTS__", encoded)

_TEMPLATE = r"""<!doctype html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Active Brownian motion</title><style>
:root{color-scheme:dark;font-family:system-ui,sans-serif;background:#080e1c;color:#edf5ff}*{box-sizing:border-box}body{margin:0;padding:24px}main{max-width:1120px;margin:auto}h1{font-size:28px;margin:0 0 10px}p{color:#a8bad0;font-size:14px;line-height:1.6}.panel{background:#0c1629;border:1px solid #23384f;border-radius:14px;overflow:hidden}.plots{display:grid;grid-template-columns:1.25fr 1fr}canvas{display:block;width:100%;height:420px}.controls{padding:22px;border-top:1px solid #23384f}.parameters{display:grid;grid-template-columns:repeat(4,1fr);gap:24px;margin-bottom:22px}label{display:block;color:#b7c9df;font-size:14px}output{float:right;color:#6ce6ef}input[type=range]{width:100%;accent-color:#6ce6ef;cursor:pointer;margin-top:12px}.transport{display:flex;gap:12px;align-items:center;flex-wrap:wrap}button,select{border:1px solid #38536d;border-radius:7px;padding:9px 14px;background:#14273e;color:#edf5ff;cursor:pointer}button:focus-visible,input:focus-visible,select:focus-visible{outline:2px solid #ff85c8;outline-offset:3px}#play{background:#6ce6ef;color:#080e1c;font-weight:600;min-width:80px}.timeline{flex:1;min-width:180px}#clock{font:13px monospace;min-width:105px}.note{font-size:12px;color:#93a9c2;margin:14px 0 0}#status{font:13px monospace;color:#6ce6ef;min-height:24px;margin:14px 0}
@media(max-width:750px){body{padding:12px}.plots{grid-template-columns:1fr}canvas{height:330px}.parameters{grid-template-columns:repeat(2,1fr);gap:16px}.controls{padding:16px}}
</style></head>
<body><main><h1>Active Brownian motion</h1>
<p>dx/dt = v₀ cos φ &nbsp; · &nbsp; dy/dt = v₀ sin φ &nbsp; · &nbsp; dφ/dt = √(2D_R) η(t)<br>All particles start at the origin with the same initial angle. τ = 1/D_R.</p>
<div class="panel"><div class="plots">
<canvas id="motion" role="img" aria-label="Active Brownian ensemble and tagged particle direction"></canvas>
<canvas id="variance" role="img" aria-label="Parallel and perpendicular variances compared with exact predictions"></canvas>
</div><div class="controls"><div class="parameters" id="parameters"></div>
<div class="transport"><button id="play" type="button">Play</button><button id="restart" type="button">Restart</button><button id="noise" type="button">New noise</button>
<label for="speed">Speed <select id="speed"><option value="0.5">0.5×</option><option value="1" selected>1×</option><option value="2">2×</option></select></label>
<div class="timeline"><label for="time">Time / τ</label><input id="time" type="range" min="0" max="8" step="0.01" value="0"></div><span id="clock"></span></div>
<button id="cancel" type="button" disabled>Cancel calculation</button><div id="calculation" role="status" aria-live="polite"></div><div id="status" role="status" aria-live="polite"></div>
<p class="note">Cyan: 400 independent particles. Pink: tagged particle, recent path, and propulsion direction. White cross: exact mean position.<br>Variance plot: solid curves show exact results; points show the current ensemble, in axes parallel (cyan) and perpendicular (pink) to the initial orientation. Both axes are logarithmic.<br>Changing a parameter restarts the simulation with the same seed. New noise changes the seed. Playback speed changes only the display rate.</p>
<p class="note">Reference: <a style="color:#6ce6ef" href="https://doi.org/10.1103/PhysRevE.98.062121">Basu et al., Phys. Rev. E 98, 062121 (2018)</a>, Appendix C.</p>
</div></div></main><script>
'use strict';
const DEFAULTS=__PLAYER_DEFAULTS__;
const $=id=>document.getElementById(id),controls={};
for(const [key,label,min,max,step,value] of [
 ['v0','Propulsion speed v₀',0.1,3,0.1,1],['DR','Rotational diffusion D_R',0.1,3,0.1,1],
 ['phi0','Initial angle φ(0) [rad]',-3.14,3.14,0.01,0],
 ['duration','Duration / τ',0.05,30,0.05,8]]){
 const box=document.createElement('div');
 box.innerHTML=`<label for="${key}">${label} <output id="${key}Value">${value}</output></label><input id="${key}" type="range" min="${Math.min(min,DEFAULTS[key])}" max="${Math.max(max,DEFAULTS[key])}" step="any" value="${DEFAULTS[key]}">`;
 $('parameters').appendChild(box);controls[key]=$(key);
 controls[key].addEventListener('input',()=>{$(key+'Value').textContent=Number(controls[key].value).toFixed(2);});
 controls[key].addEventListener('change',recalculate);
}
const N=400,frames=240;
let samples=[],angles=[],stats=[],model={},index=0,cursor=0,playing=false,lastStamp=null,seed=DEFAULTS.seed;
function randomSource(seedValue){let state=seedValue>>>0;return ()=>{state=(state+0x6D2B79F5)>>>0;let t=state;t=Math.imul(t^(t>>>15),t|1);t^=t+Math.imul(t^(t>>>7),t|61);return ((t^(t>>>14))>>>0)/4294967296;};}
function exact(u){
 const ell=model.v0/model.DR,m=ell*(-Math.expm1(-u));
 let vp,vt;
 if(u<0.05){vp=0;vt=0;let factorial=1;for(let n=1;n<15;n++){factorial*=n;if(n>=4)vp+=(Math.pow(-4,n)-12*Math.pow(-2,n)+32*Math.pow(-1,n))*Math.pow(u,n)/(12*factorial);if(n>=3)vt+=(16*Math.pow(-1,n)-Math.pow(-4,n))*Math.pow(u,n)/(12*factorial);}}
 else{vp=u+(Math.exp(-4*u)-12*Math.exp(-2*u)+32*Math.exp(-u)-21)/12;vt=u-(Math.exp(-4*u)-16*Math.exp(-u)+15)/12;}
 return {mx:m*Math.cos(model.phi0),my:m*Math.sin(model.phi0),vp:ell*ell*vp,vt:ell*ell*vt};
}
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
 ctx.fillText('x',w/2,h-10);ctx.fillText('y',16,h/2);ctx.fillText('Particle ensemble',16,23);
 const p=samples[index];ctx.fillStyle='#6ce6ef';ctx.globalAlpha=0.55;
 for(let j=1;j<N;j++){ctx.beginPath();ctx.arc(px(p[2*j]),py(p[2*j+1]),2,0,2*Math.PI);ctx.fill();}ctx.globalAlpha=1;
 ctx.strokeStyle='#ff85c8';ctx.lineWidth=1.5;ctx.beginPath();
 const first=Math.max(0,index-60);for(let j=first;j<=index;j++){const q=samples[j];j===first?ctx.moveTo(px(q[0]),py(q[1])):ctx.lineTo(px(q[0]),py(q[1]));}ctx.stroke();
 const bx=px(p[0]),by=py(p[1]),a=angles[index];ctx.fillStyle='#ffd0e9';ctx.beginPath();ctx.arc(bx,by,5,0,2*Math.PI);ctx.fill();
 ctx.strokeStyle='#ff85c8';ctx.lineWidth=2;ctx.beginPath();ctx.moveTo(bx,by);const tx=bx+20*Math.cos(a),ty=by-20*Math.sin(a);ctx.lineTo(tx,ty);ctx.stroke();
 ctx.beginPath();ctx.moveTo(tx-7*Math.cos(a-0.5),ty+7*Math.sin(a-0.5));ctx.lineTo(tx,ty);ctx.lineTo(tx-7*Math.cos(a+0.5),ty+7*Math.sin(a+0.5));ctx.stroke();
 const mean=exact(model.duration*index/frames);ctx.strokeStyle='#edf5ff';ctx.beginPath();ctx.moveTo(px(mean.mx)-5,py(mean.my));ctx.lineTo(px(mean.mx)+5,py(mean.my));ctx.moveTo(px(mean.mx),py(mean.my)-5);ctx.lineTo(px(mean.mx),py(mean.my)+5);ctx.stroke();
}
function drawVariance(){
 const {ctx,w,h}=setup('variance'),left=62,right=w-22,top=64,bottom=h-55;
 const umin=model.duration/frames,umax=model.duration;
 let ymin=Infinity,ymax=0;
 for(let j=1;j<=frames;j++){const e=exact(model.duration*j/frames);ymin=Math.min(ymin,e.vp,e.vt);ymax=Math.max(ymax,e.vp,e.vt,stats[j].vp,stats[j].vt);}
 ymin*=0.5;ymax*=1.4;
 const logxmin=Math.log10(umin),logxmax=Math.log10(umax),logymin=Math.log10(ymin),logymax=Math.log10(ymax);
 const px=u=>left+(Math.log10(u)-logxmin)/(logxmax-logxmin)*(right-left),py=v=>bottom-(Math.log10(v)-logymin)/(logymax-logymin)*(bottom-top);
 ctx.strokeStyle='#23384f';ctx.fillStyle='#a8bad0';ctx.lineWidth=1;
 for(let n=Math.ceil(logxmin);n<=Math.floor(logxmax);n++){const xx=px(10**n);ctx.beginPath();ctx.moveTo(xx,top);ctx.lineTo(xx,bottom);ctx.stroke();ctx.fillText((10**n).toPrecision(1),xx-12,bottom+22);}
 const ystep=Math.max(1,Math.ceil((logymax-logymin)/5));
 for(let n=Math.ceil(logymin);n<=Math.floor(logymax);n+=ystep){const yy=py(10**n);ctx.beginPath();ctx.moveTo(left,yy);ctx.lineTo(right,yy);ctx.stroke();ctx.fillText('1e'+n,6,yy+4);}
 for(const [key,color]of [['vp','#6ce6ef'],['vt','#ff85c8']]){
  ctx.strokeStyle=color;ctx.lineWidth=2;ctx.beginPath();
  for(let j=0;j<=300;j++){const u=10**(logxmin+(logxmax-logxmin)*j/300),e=exact(u);j?ctx.lineTo(px(u),py(e[key])):ctx.moveTo(px(u),py(e[key]));}ctx.stroke();
  ctx.fillStyle=color;
  for(let j=1;j<=index;j+=3){const value=stats[j][key];if(value<ymin||value>ymax)continue;ctx.beginPath();ctx.arc(px(model.duration*j/frames),py(value),2,0,2*Math.PI);ctx.fill();}
 }
 ctx.fillStyle='#a8bad0';ctx.fillText('t / τ',w/2,h-10);ctx.fillText('Variance growth',16,23);ctx.fillStyle='#6ce6ef';ctx.fillText('Parallel',left,45);ctx.fillStyle='#ff85c8';ctx.fillText('Perpendicular',left+100,45);
}
function draw(){if(!ready)return;drawMotion();drawVariance();const u=model.duration*index/frames,e=exact(u);$('time').value=u;$('clock').textContent=`t/τ = ${u.toFixed(2)}`;$('status').textContent=`τ = ${model.tau.toFixed(3)}   Δt ≤ ${model.dt.toPrecision(3)}   ⟨x⟩: ${stats[index].mx.toFixed(3)} (exact ${e.mx.toFixed(3)})`;}
function resize(){for(const id of ['motion','variance']){const c=$(id),dpr=window.devicePixelRatio||1;c.width=Math.round(c.clientWidth*dpr);c.height=Math.round(c.clientHeight*dpr);c.getContext('2d').setTransform(dpr,0,0,dpr,0,0);}if(samples.length)draw();}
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
