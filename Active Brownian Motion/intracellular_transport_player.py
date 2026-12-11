"""Standalone player generator. Edit this template, then rerun the notebook export cell."""
import json
import math

_DEFAULTS = {'DT': 0.05, 'vd': 1.0, 'ua': 0.7, 'tc': 0.5, 'duration': 8.0, 'seed': 2026, 'max_dt': 0.001}

def make_intracellular_transport_player(**parameters):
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
    for name in ('tc', 'duration', 'max_dt'):
        if config[name] <= 0:
            raise ValueError(f"{name} must be positive")
    config["seed"] = int(config["seed"]) & 0xffffffff
    encoded = json.dumps(config, allow_nan=False).replace("<", "\\u003c")
    return _TEMPLATE.replace("__PLAYER_DEFAULTS__", encoded)

_TEMPLATE = r"""<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Three transport mechanisms</title><style>
:root{color-scheme:dark;font-family:system-ui,sans-serif;background:#080e1c;color:#edf5ff}*{box-sizing:border-box}body{margin:0;padding:24px}main{max-width:1120px;margin:auto}h1{font-size:28px;margin:0 0 10px}p{color:#a8bad0;font-size:14px;line-height:1.6}.panel{background:#0c1629;border:1px solid #23384f;border-radius:14px;overflow:hidden}.plots{display:grid;grid-template-columns:1.25fr 1fr}canvas{display:block;width:100%;height:420px}.controls{padding:22px;border-top:1px solid #23384f}.parameters{display:grid;grid-template-columns:repeat(4,1fr);gap:24px;margin-bottom:22px}label{display:block;color:#b7c9df;font-size:14px}output{float:right;color:#6ce6ef}input[type=range]{width:100%;accent-color:#6ce6ef;cursor:pointer;margin-top:12px}.transport{display:flex;gap:12px;align-items:center;flex-wrap:wrap}button,select{border:1px solid #38536d;border-radius:7px;padding:9px 14px;background:#14273e;color:#edf5ff;cursor:pointer}button:focus-visible,input:focus-visible,select:focus-visible{outline:2px solid #ff85c8;outline-offset:3px}#play{background:#6ce6ef;color:#080e1c;font-weight:600;min-width:80px}.timeline{flex:1;min-width:180px}#clock{font:13px monospace;min-width:105px}.note{font-size:12px;color:#93a9c2;margin:14px 0 0}#status{font:13px monospace;color:#6ce6ef;min-height:24px;margin:14px 0}
@media(max-width:750px){body{padding:12px}.plots{grid-template-columns:1fr}canvas{height:330px}.parameters{grid-template-columns:repeat(2,1fr);gap:16px}.controls{padding:16px}}

.plots{grid-template-columns:repeat(3,1fr)}canvas{height:340px}#comparison{height:300px}.parameters{grid-template-columns:repeat(5,1fr)}@media(max-width:800px){.plots{grid-template-columns:1fr}.parameters{grid-template-columns:repeat(2,1fr)}}
</style></head><body><main><h1>Three transport mechanisms</h1><p>Thermal Brownian motion, directed transport, and motor-enhanced random motion.<br>The motor-enhanced model uses a fluctuating environmental velocity; it omits cytoskeletal traps.</p>
<div class="panel"><div class="plots"><canvas id="brownian" aria-label="Brownian particle trajectories" role="img"></canvas><canvas id="directed" aria-label="Directed particle trajectories" role="img"></canvas><canvas id="motor" aria-label="Motor-enhanced particle trajectories" role="img"></canvas></div>
<canvas id="comparison" aria-label="Mean-squared displacement or centred spread compared with theory" role="img"></canvas>
<div class="controls"><div class="parameters" id="parameters"></div>
<div class="transport"><button id="play" type="button">Play</button><button id="restart" type="button">Restart</button><button id="noise" type="button">New noise</button>
<label for="metric">Compare <select id="metric"><option value="msd">Mean-squared displacement</option><option value="spread">Spread about mean</option></select></label>
<label for="speed">Speed <select id="speed"><option value="0.5">0.5×</option><option value="1" selected>1×</option><option value="2">2×</option></select></label>
<div class="timeline"><label for="time">Time / τ_c</label><input id="time" type="range" min="0" max="8" value="0" step="0.01"></div><span id="clock"></span></div><button id="cancel" type="button" disabled>Cancel calculation</button><div id="calculation" role="status" aria-live="polite"></div><div id="status" role="status"></div>
<p class="note">Each panel shows 300 independent particles on the same coordinate scale. The bright particle and trail show one realization. All start at the origin.<br>Curves: exact predictions. Points: ensemble estimates. Directed motion changes the mean; motor-enhanced motion increases random spreading. The environmental velocity starts in its stationary Gaussian distribution.<br>Changing a parameter restarts with the same seed. New noise changes the seed. Playback speed changes only the display rate.</p>
<p class="note">Teaching approximation motivated by <a style="color:#6ce6ef" href="https://doi.org/10.1073/pnas.2527001123">Kim et al., PNAS (2026)</a>.</p></div></div></main><script>
'use strict';
const DEFAULTS=__PLAYER_DEFAULTS__;
const $=id=>document.getElementById(id),controls={},N=300,frames=240;
const names=['Brownian','Directed','Motor-enhanced'],ids=['brownian','directed','motor'],colors=['#6ce6ef','#ffbc70','#8ee7a1'];
for(const [key,label,min,max,step,value]of [['DT','Thermal diffusion D_T',0,0.5,0.01,0.05],['vd','Directed speed v_d',0,3,0.1,1],['ua','Motor velocity RMS u_a',0,2,0.1,0.7],['tc','Correlation time τ_c',0.1,2,0.1,0.5],['duration','Duration / τ_c',0.5,30,0.5,8]]){
 const box=document.createElement('div');box.innerHTML=`<label for="${key}">${label}<output id="${key}Value"></output></label><input id="${key}" type="range" min="${Math.min(min,DEFAULTS[key])}" max="${Math.max(max,DEFAULTS[key])}" step="any" value="${DEFAULTS[key]}">`;$('parameters').appendChild(box);controls[key]=$(key);controls[key].addEventListener('input',()=>{$(key+'Value').textContent=Number(controls[key].value).toFixed(2);});controls[key].addEventListener('change',recalculate);
}
let model={},samples=[],stats=[],seed=DEFAULTS.seed,index=0,cursor=0,playing=false,lastStamp=null;
function randomSource(seedValue){let state=seedValue>>>0;return ()=>{state=(state+0x6D2B79F5)>>>0;let t=state;t=Math.imul(t^(t>>>15),t|1);t^=t+Math.imul(t^(t>>>7),t|61);return ((t^(t>>>14))>>>0)/4294967296;};}
function exact(u,metric){const t=u*model.tc,thermal=4*model.DT*t,active=4*model.ua**2*model.tc**2*(u+Math.expm1(-u));return [thermal,thermal+(metric==='msd'?(model.vd*t)**2:0),thermal+active];}
function* simulationSteps(){
 setPlaying(false);model=Object.fromEntries(Object.entries(controls).map(([key,input])=>[key,Number(input.value)]));for(const key of Object.keys(controls))$(key+'Value').textContent=model[key].toFixed(2);
 const uniform=randomSource(seed);let spare=null;
 function normal(){if(spare!==null){const z=spare;spare=null;return z;}const r=Math.sqrt(-2*Math.log(Math.max(uniform(),Number.EPSILON))),a=2*Math.PI*uniform();spare=r*Math.sin(a);return r*Math.cos(a);}
 const state=new Float64Array(3*N*2),velocity=new Float64Array(N*2);
 for(let j=0;j<velocity.length;j++)velocity[j]=model.ua*normal();
 samples=[state.slice()];stats=[{msd:[0,0,0],spread:[0,0,0]}];const frameDt=model.duration*model.tc/frames,substeps=Math.ceil(frameDt/Math.min(DEFAULTS.max_dt,0.002*model.tc)),h=frameDt/substeps,thermal=Math.sqrt(2*model.DT*h),active=Math.sqrt(2*model.ua**2*h/model.tc);model.dt=h;let limit=0;
 for(let frame=1;frame<=frames;frame++){
  for(let step=0;step<substeps;step++){
   yield ((frame-1)+step/substeps)/frames;
   for(let j=0;j<state.length;j++)state[j]+=thermal*normal();
   for(let i=0;i<N;i++)state[2*N+2*i]+=model.vd*h;
   for(let j=0;j<2*N;j++){state[4*N+j]+=velocity[j]*h;velocity[j]+=-velocity[j]*h/model.tc+active*normal();}
  }
  const msd=[],spread=[];
  for(let m=0;m<3;m++){
   let mx=0,my=0,sq=0;for(let i=0;i<N;i++){const q=m*2*N+2*i,x=state[q],y=state[q+1];mx+=x/N;my+=y/N;sq+=(x*x+y*y)/N;limit=Math.max(limit,Math.abs(x),Math.abs(y));}msd.push(sq);spread.push(Math.max(0,sq-mx*mx-my*my));
  }
  samples.push(state.slice());stats.push({msd,spread});
 }
 model.limit=Math.max(0.1,limit*1.08);index=0;cursor=0;$('time').max=model.duration;$('time').step=model.duration/frames;resize();
}
function setup(id){const canvas=$(id),ctx=canvas.getContext('2d'),w=canvas.clientWidth,h=canvas.clientHeight;ctx.fillStyle='#0c1629';ctx.fillRect(0,0,w,h);ctx.font='12px system-ui';return {ctx,w,h};}
function drawMotion(m){
 const {ctx,w,h}=setup(ids[m]),L=model.limit,scale=Math.min(w-80,h-80)/(2*L),cx=w/2,cy=h/2,px=x=>cx+x*scale,py=y=>cy-y*scale;
 ctx.lineWidth=1;ctx.strokeStyle='#23384f';ctx.fillStyle='#a8bad0';
 for(let j=-1;j<=1;j++){const v=j*L;ctx.beginPath();ctx.moveTo(px(-L),py(v));ctx.lineTo(px(L),py(v));ctx.moveTo(px(v),py(-L));ctx.lineTo(px(v),py(L));ctx.stroke();ctx.fillText(v.toPrecision(2),px(v)-9,py(-L)+20);ctx.fillText(v.toPrecision(2),3,py(v)+4);}
 ctx.fillText(names[m],16,23);ctx.fillText('x',w/2,h-8);ctx.fillText('y',8,h/2-16);
 ctx.fillStyle=colors[m];ctx.globalAlpha=0.4;const state=samples[index],offset=m*2*N;
 for(let i=1;i<N;i++){ctx.beginPath();ctx.arc(px(state[offset+2*i]),py(state[offset+2*i+1]),2,0,2*Math.PI);ctx.fill();}ctx.globalAlpha=1;
 ctx.strokeStyle=colors[m];ctx.lineWidth=1.5;ctx.beginPath();const first=Math.max(0,index-60);
 for(let j=first;j<=index;j++){const p=samples[j];j===first?ctx.moveTo(px(p[offset]),py(p[offset+1])):ctx.lineTo(px(p[offset]),py(p[offset+1]));}ctx.stroke();ctx.beginPath();ctx.arc(px(state[offset]),py(state[offset+1]),4,0,2*Math.PI);ctx.fill();
 ctx.strokeStyle='#edf5ff';ctx.beginPath();ctx.moveTo(cx-3,cy);ctx.lineTo(cx+3,cy);ctx.moveTo(cx,cy-3);ctx.lineTo(cx,cy+3);ctx.stroke();
}
function drawComparison(){
 const {ctx,w,h}=setup('comparison'),metric=$('metric').value,left=65,right=w-25,top=50,bottom=h-45;let ymax=0;
 for(let j=0;j<=frames;j++){for(const v of exact(model.duration*j/frames,metric))ymax=Math.max(ymax,v);for(const v of stats[j][metric])ymax=Math.max(ymax,v);}ymax=Math.max(1e-8,ymax*1.12);
 const px=u=>left+u/model.duration*(right-left),py=v=>bottom-v/ymax*(bottom-top);
 ctx.strokeStyle='#23384f';ctx.fillStyle='#a8bad0';ctx.lineWidth=1;
 for(let j=0;j<=4;j++){const value=j*ymax/4;ctx.beginPath();ctx.moveTo(left,py(value));ctx.lineTo(right,py(value));ctx.stroke();ctx.fillText(value.toPrecision(2),8,py(value)+4);ctx.fillText((j*model.duration/4).toFixed(1),px(j*model.duration/4)-8,bottom+22);}
 for(let m=0;m<3;m++){ctx.strokeStyle=colors[m];ctx.fillStyle=colors[m];ctx.lineWidth=2;ctx.setLineDash(m===1?[6,4]:[]);ctx.beginPath();for(let j=0;j<=frames;j++){const u=model.duration*j/frames,v=exact(u,metric)[m];j?ctx.lineTo(px(u),py(v)):ctx.moveTo(px(u),py(v));}ctx.stroke();ctx.setLineDash([]);for(let j=1;j<=index;j+=8){ctx.beginPath();ctx.arc(px(model.duration*j/frames),py(stats[j][metric][m]),2.5,0,2*Math.PI);ctx.fill();}ctx.fillText(names[m],left+m*150,25);}
 ctx.fillStyle='#a8bad0';ctx.fillText(metric==='msd'?'M(t) = ⟨|r|²⟩':'S(t) = ⟨|r − ⟨r⟩|²⟩',right-190,25);ctx.fillText('t / τ_c',w/2,h-6);
}
function draw(){if(!ready)return;for(let m=0;m<3;m++)drawMotion(m);drawComparison();const u=model.duration*index/frames;$('time').value=u;$('clock').textContent=`t/τ_c = ${u.toFixed(2)}`;$('status').textContent=`τ_c = ${model.tc.toFixed(2)}   Δt = ${model.dt.toPrecision(3)}   t = ${(u*model.tc).toFixed(2)}`;}
function resize(){for(const id of [...ids,'comparison']){const c=$(id),dpr=window.devicePixelRatio||1;c.width=Math.round(c.clientWidth*dpr);c.height=Math.round(c.clientHeight*dpr);c.getContext('2d').setTransform(dpr,0,0,dpr,0,0);}if(samples.length)draw();}
function setPlaying(value){playing=value;lastStamp=null;$('play').textContent=value?'Pause':'Play';}
$('play').addEventListener('click',()=>{if(index===frames){index=0;cursor=0;}setPlaying(!playing);draw();});$('restart').addEventListener('click',()=>{setPlaying(false);index=0;cursor=0;draw();});$('noise').addEventListener('click',()=>{seed++;recalculate();});$('metric').addEventListener('change',()=>{if(ready)draw();});$('time').addEventListener('input',()=>{setPlaying(false);index=Math.min(frames,Math.round(Number($('time').value)/model.duration*frames));cursor=index;draw();});window.addEventListener('resize',resize);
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
