"""Standalone player generator. Edit this template, then rerun the notebook export cell."""
import json
import math

_DEFAULTS = {'k': 1.0, 'Gamma': 1.0, 'gamma_dot': 2.0, 'D': 1.0, 'duration': 8.0, 'seed': 123, 'max_dt': 0.001}

def make_bead_spring_player(**parameters):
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
    for name in ('k', 'Gamma', 'duration', 'max_dt'):
        if config[name] <= 0:
            raise ValueError(f"{name} must be positive")
    config["seed"] = int(config["seed"]) & 0xffffffff
    encoded = json.dumps(config, allow_nan=False).replace("<", "\\u003c")
    return _TEMPLATE.replace("__PLAYER_DEFAULTS__", encoded)

_TEMPLATE = r"""
<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Bead-spring in shear flow</title>
<style>
:root{color-scheme:dark;font-family:system-ui,sans-serif;background:#080e1c;color:#edf5ff}*{box-sizing:border-box}body{margin:0;padding:24px}main{max-width:1120px;margin:auto}h1{font-size:28px;margin:0 0 10px}p{color:#a8bad0;font-size:14px;line-height:1.6}.panel{background:#0c1629;border:1px solid #23384f;border-radius:14px;overflow:hidden}.plots{display:grid;grid-template-columns:1.25fr 1fr}canvas{display:block;width:100%;height:420px}.controls{padding:22px;border-top:1px solid #23384f}.parameters{display:grid;grid-template-columns:repeat(4,1fr);gap:24px;margin-bottom:22px}label{display:block;color:#b7c9df;font-size:14px}output{float:right;color:#6ce6ef}input[type=range]{width:100%;accent-color:#6ce6ef;cursor:pointer;margin-top:12px}.transport{display:flex;gap:12px;align-items:center;flex-wrap:wrap}button,select{border:1px solid #38536d;border-radius:7px;padding:9px 14px;background:#14273e;color:#edf5ff;cursor:pointer}button:focus-visible,input:focus-visible,select:focus-visible{outline:2px solid #ff85c8;outline-offset:3px}#play{background:#6ce6ef;color:#080e1c;font-weight:600;min-width:80px}.timeline{flex:1;min-width:180px}#clock{font:13px monospace;min-width:105px}.note{font-size:12px;color:#93a9c2;margin:14px 0 0}#status{font:13px monospace;color:#6ce6ef;min-height:24px;margin:14px 0}
@media(max-width:750px){body{padding:12px}.plots{grid-template-columns:1fr}canvas{height:330px}.parameters{grid-template-columns:repeat(2,1fr);gap:16px}.controls{padding:16px}}
</style></head>
<body><main>
<h1>Bead-spring in shear flow</h1>
<p>Δy = −(k/Γ)y Δt + √(2D Δt) ξ &nbsp; · &nbsp; Δx = [−(k/Γ)x + γ̇y] Δt<br>Noise acts only along y. All trajectories start at the origin.</p>
<div class="panel"><div class="plots">
<canvas id="motion" role="img" aria-label="Bead ensemble with a highlighted spring and its trajectory"></canvas>
<canvas id="angle" role="img" aria-label="Angular histogram compared with the analytical steady-state density"></canvas>
</div><div class="controls"><div class="parameters" id="parameters"></div>
<div class="timeline" style="max-width:320px;margin-bottom:22px"><label for="duration">Duration / τ <output id="durationValue">8</output></label><input id="duration" type="range" min="1" max="30" step="1" value="8"></div>
<div class="transport">
<button id="play" type="button">Play</button><button id="restart" type="button">Restart</button><button id="noise" type="button">New noise</button>
<label for="speed">Speed <select id="speed"><option value="0.5">0.5×</option><option value="1" selected>1×</option><option value="2">2×</option></select></label>
<div class="timeline"><label for="time">Time / τ</label><input id="time" type="range" min="0" max="240" step="1" value="0"></div><span id="clock"></span>
</div><button id="cancel" type="button" disabled>Cancel calculation</button><div id="calculation" role="status" aria-live="polite"></div><div id="status" role="status" aria-live="polite"></div>
<p class="note">Cyan: 400 independent beads. Pink: one bead and its spring to the origin. Dashed ellipse: steady-state covariance contour (Mahalanobis radius 2).<br>Angular bars use the current ensemble; the white curve is R_ss(φ). Changing a physical parameter restarts the simulation with the same noise seed. New noise changes the seed.<br>τ = Γ/k. The time step is at most 0.002 min(τ, 1/γ̇). Playback speed changes only the display rate.</p>
</div></div></main>
<script>

'use strict';
const DEFAULTS=__PLAYER_DEFAULTS__;
const config = DEFAULTS;
const $ = id => document.getElementById(id);
const controls = {};
for (const [key,label,min,max,step] of [['k','Spring constant k',0.5,3,0.1],['Gamma','Drag coefficient Γ',0.5,3,0.1],['gamma_dot','Shear rate γ̇',0.1,5,0.1],['D','Diffusion coefficient D',0.1,3,0.1]]) {
 const box=document.createElement('div');
 box.innerHTML=`<label for="${key}">${label} <output id="${key}Value"></output></label><input id="${key}" type="range" min="${Math.min(min,config[key])}" max="${Math.max(max,config[key])}" step="any" value="${config[key]}">`;
 $('parameters').appendChild(box);controls[key]=$(key);
 controls[key].addEventListener('change',recalculate);
 controls[key].addEventListener('input',()=>{$(key+'Value').textContent=Number(controls[key].value).toFixed(2);});
}
const N=400, frames=240;
let samples=[], index=0, playing=false, lastStamp=null, cursor=0, seed=DEFAULTS.seed, model={};
function randomSource(seedValue){
 let state=seedValue>>>0;
 return ()=>{state=(state+0x6D2B79F5)>>>0;let t=state;t=Math.imul(t^(t>>>15),t|1);t^=t+Math.imul(t^(t>>>7),t|61);return ((t^(t>>>14))>>>0)/4294967296;};
}
$('duration').min=Math.min(1,DEFAULTS.duration);$('duration').max=Math.max(30,DEFAULTS.duration);$('duration').step='any';$('duration').value=DEFAULTS.duration;
function* simulationSteps(){
 setPlaying(false);
 const p=Object.fromEntries(Object.entries(controls).map(([name,input])=>[name,Number(input.value)]));
 for(const [name,value] of Object.entries(p))$(name+'Value').textContent=value.toFixed(2);
 const duration=Number($('duration').value);
 $('durationValue').textContent=duration;
 $('time').max=duration;$('time').step=duration/frames;
 const tau=p.Gamma/p.k,a=p.gamma_dot*tau,frameDt=duration*tau/frames;
 const substeps=Math.ceil(frameDt/Math.min(DEFAULTS.max_dt,0.002*Math.min(tau,1/p.gamma_dot))),dt=frameDt/substeps;
 const yy=p.D*tau,xy=p.D*p.gamma_dot*tau*tau/2,xx=p.D*p.gamma_dot*p.gamma_dot*tau*tau*tau/2;
 model={...p,tau,a,dt,duration,xx,xy,yy,phi:0.5*Math.atan2(a,a*a/2-1)};
 const uniform=randomSource(seed),noise=Math.sqrt(2*p.D*dt),decay=p.k/p.Gamma;
 const x=new Float64Array(N),y=new Float64Array(N);samples=[new Float64Array(2*N)];
 for(let frame=1;frame<=frames;frame++){
  for(let j=0;j<substeps;j++){
   yield ((frame-1)+j/substeps)/frames;
   for(let i=0;i<N;i+=2){
    const radius=Math.sqrt(-2*Math.log(Math.max(uniform(),Number.EPSILON))),theta=2*Math.PI*uniform();
    for(let offset=0;offset<2;offset++){
     const q=i+offset,z=radius*(offset===0?Math.cos(theta):Math.sin(theta));
     const dx=(-decay*x[q]+p.gamma_dot*y[q])*dt;
     const dy=-decay*y[q]*dt+noise*z;
     x[q]+=dx;y[q]+=dy;
    }
   }
  }
  const snapshot=new Float64Array(2*N);
  for(let q=0;q<N;q++){snapshot[2*q]=x[q];snapshot[2*q+1]=y[q];}
  samples.push(snapshot);
 }
 // Keep a fixed, equal-axis scale for the entire playback, including the tagged bead.
 let limit=4*Math.sqrt(Math.max(xx,yy));
 for(const s of samples)for(const v of s)limit=Math.max(limit,Math.abs(v)*1.04);
 model.limit=limit;index=0;cursor=0;lastStamp=null;
 $('status').textContent=`a = ${a.toFixed(2)}   τ = ${tau.toFixed(2)}   Δt = ${dt.toPrecision(3)}   φ_m = ${model.phi.toFixed(3)} rad`;
 resize();
}
function setup(canvas){
 const w=canvas.clientWidth,h=canvas.clientHeight,ctx=canvas.getContext('2d');
 ctx.clearRect(0,0,w,h);ctx.fillStyle='#0c1629';ctx.fillRect(0,0,w,h);ctx.font='12px system-ui';
 return {ctx,w,h};
}
function drawMotion(){
 const {ctx,w,h}=setup($('motion')),L=model.limit;
 const scale=Math.min(w-100,h-100)/(2*L),cx=w/2,cy=h/2;
 const px=x=>cx+x*scale,py=y=>cy-y*scale;
 ctx.strokeStyle='#23384f';ctx.fillStyle='#a8bad0';ctx.lineWidth=1;
 for(let j=-2;j<=2;j++){
  const v=j*L/2;ctx.beginPath();ctx.moveTo(px(-L),py(v));ctx.lineTo(px(L),py(v));ctx.stroke();
  ctx.beginPath();ctx.moveTo(px(v),py(-L));ctx.lineTo(px(v),py(L));ctx.stroke();
  ctx.fillText(v.toFixed(1),px(v)-10,py(-L)+22);ctx.fillText(v.toFixed(1),px(-L)-38,py(v)+4);
 }
 ctx.fillText('x',w/2,h-10);ctx.fillText('y',18,h/2);ctx.fillText('Bead ensemble',16,23);
 // Cholesky transform of a radius-two circle gives the covariance contour.
 const c11=Math.sqrt(model.xx),c21=model.xy/c11,c22=Math.sqrt(Math.max(0,model.yy-c21*c21));
 ctx.strokeStyle='#879bb5';ctx.setLineDash([5,5]);ctx.beginPath();
 for(let j=0;j<=120;j++){
  const theta=j*2*Math.PI/120,x=2*c11*Math.cos(theta),y=2*(c21*Math.cos(theta)+c22*Math.sin(theta));
  j?ctx.lineTo(px(x),py(y)):ctx.moveTo(px(x),py(y));
 }ctx.stroke();ctx.setLineDash([]);
 const s=samples[index];ctx.fillStyle='#6ce6ef';ctx.globalAlpha=0.6;
 for(let j=1;j<N;j++){ctx.beginPath();ctx.arc(px(s[2*j]),py(s[2*j+1]),2,0,2*Math.PI);ctx.fill();}ctx.globalAlpha=1;
 ctx.strokeStyle='#ff85c8';ctx.lineWidth=1.5;ctx.beginPath();
 for(let j=Math.max(0,index-45);j<=index;j++){
  const q=samples[j];j===Math.max(0,index-45)?ctx.moveTo(px(q[0]),py(q[1])):ctx.lineTo(px(q[0]),py(q[1]));
 }ctx.stroke();ctx.lineWidth=2;ctx.beginPath();ctx.moveTo(cx,cy);ctx.lineTo(px(s[0]),py(s[1]));ctx.stroke();
 ctx.fillStyle='#ffd0e9';ctx.beginPath();ctx.arc(px(s[0]),py(s[1]),5,0,2*Math.PI);ctx.fill();
 ctx.fillStyle='#edf5ff';ctx.fillRect(cx-2,cy-2,4,4);
}
function angularDensity(phi){const a=model.a,c=Math.cos(phi),s=Math.sin(phi);return a/(4*Math.PI*(c*c-a*c*s+a*a*s*s/2));}
function drawAngle(){
 const {ctx,w,h}=setup($('angle')),bins=36,counts=new Float64Array(bins),s=samples[index];
 let count=0;
 for(let j=0;j<N;j++){if(s[2*j]===0&&s[2*j+1]===0)continue;let phi=(Math.atan2(s[2*j+1],s[2*j])+2*Math.PI)%(2*Math.PI);counts[Math.min(bins-1,Math.floor(phi*bins/(2*Math.PI)))]++;count++;}
 let ymax=angularDensity(model.phi)*1.15;
 for(const n of counts)ymax=Math.max(ymax,count?n/count*bins/(2*Math.PI)*1.1:0);
 const left=52,right=w-22,top=64,bottom=h-55;
 const px=phi=>left+phi/(2*Math.PI)*(right-left),py=v=>bottom-v/ymax*(bottom-top);
 ctx.strokeStyle='#23384f';ctx.fillStyle='#a8bad0';
 for(let j=0;j<=4;j++){const v=j*ymax/4;ctx.beginPath();ctx.moveTo(left,py(v));ctx.lineTo(right,py(v));ctx.stroke();ctx.fillText(v.toFixed(2),5,py(v)+4);}
 ctx.fillStyle='#6ce6ef';ctx.globalAlpha=0.5;
 for(let j=0;j<bins;j++){const v=count?counts[j]/count*bins/(2*Math.PI):0;ctx.fillRect(px(j*2*Math.PI/bins),py(v),(right-left)/bins-1,bottom-py(v));}ctx.globalAlpha=1;
 ctx.strokeStyle='#edf5ff';ctx.lineWidth=2;ctx.beginPath();
 // Include a narrow peak explicitly, so high shear remains resolved.
 const phis=Array.from({length:801},(_,j)=>j*2*Math.PI/800).concat([model.phi,model.phi+Math.PI]).sort((a,b)=>a-b);
 phis.forEach((p,j)=>j?ctx.lineTo(px(p),py(angularDensity(p))):ctx.moveTo(px(p),py(angularDensity(p))));ctx.stroke();
 ctx.fillStyle='#a8bad0';['0','π/2','π','3π/2','2π'].forEach((s,j)=>ctx.fillText(s,px(j*Math.PI/2)-8,bottom+22));
 ctx.fillText('φ (rad)',w/2,h-10);ctx.fillText('Angular distribution',16,23);
 ctx.fillStyle='#6ce6ef';ctx.fillText('Current ensemble',left,45);ctx.fillStyle='#edf5ff';ctx.fillText('Steady-state theory',left+145,45);
 if(!count){ctx.fillStyle='#a8bad0';ctx.fillText('Angle undefined at the origin',left+12,top+26);}
}
function draw(){if(!ready)return;drawMotion();drawAngle();$('time').value=model.duration*index/frames;$('clock').textContent=`t/τ = ${(model.duration*index/frames).toFixed(2)}`;}
function resize(){for(const id of ['motion','angle']){const c=$(id),dpr=window.devicePixelRatio||1;c.width=Math.round(c.clientWidth*dpr);c.height=Math.round(c.clientHeight*dpr);c.getContext('2d').setTransform(dpr,0,0,dpr,0,0);}if(samples.length)draw();}
function setPlaying(value){playing=value;lastStamp=null;$('play').textContent=value?'Pause':'Play';}
$('play').addEventListener('click',()=>{if(index===frames){index=0;cursor=0;}setPlaying(!playing);draw();});
$('restart').addEventListener('click',()=>{setPlaying(false);index=0;cursor=0;draw();});
$('noise').addEventListener('click',()=>{seed++;recalculate();});
$('time').addEventListener('input',()=>{setPlaying(false);index=Math.min(frames,Math.round(Number($('time').value)/model.duration*frames));cursor=index;draw();});
$('duration').addEventListener('input',()=>{$('durationValue').textContent=$('duration').value;});
$('duration').addEventListener('change',recalculate);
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
</script></body></html>"""
