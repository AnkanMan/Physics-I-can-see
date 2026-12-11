"""Standalone player generator. Edit this template, then rerun the notebook export cell."""
import json
import math

_DEFAULTS = {'k': 20.0, 'gamma': 1.0, 'kon': 0.2, 'koff': 0.3, 'duration': 80.0, 'seed': 42}

def make_mrna_production_player(**parameters):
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
    for name in ('k', 'gamma', 'kon', 'koff', 'duration'):
        if config[name] <= 0:
            raise ValueError(f"{name} must be positive")
    config["seed"] = int(config["seed"]) & 0xffffffff
    encoded = json.dumps(config, allow_nan=False).replace("<", "\\u003c")
    return _TEMPLATE.replace("__PLAYER_DEFAULTS__", encoded)

_TEMPLATE = r"""<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Noisy gene expression</title><style>
:root{color-scheme:dark;font-family:system-ui,sans-serif;background:#080e1c;color:#edf5ff}*{box-sizing:border-box}body{margin:0;padding:24px}main{max-width:1120px;margin:auto}h1{font-size:28px;margin:0 0 10px}p{color:#a8bad0;font-size:14px;line-height:1.6}.panel{background:#0c1629;border:1px solid #23384f;border-radius:14px;overflow:hidden}.plots{display:grid;grid-template-columns:1.25fr 1fr}canvas{display:block;width:100%;height:420px}.controls{padding:22px;border-top:1px solid #23384f}.parameters{display:grid;grid-template-columns:repeat(4,1fr);gap:24px;margin-bottom:22px}label{display:block;color:#b7c9df;font-size:14px}output{float:right;color:#6ce6ef}input[type=range]{width:100%;accent-color:#6ce6ef;cursor:pointer;margin-top:12px}.transport{display:flex;gap:12px;align-items:center;flex-wrap:wrap}button,select{border:1px solid #38536d;border-radius:7px;padding:9px 14px;background:#14273e;color:#edf5ff;cursor:pointer}button:focus-visible,input:focus-visible,select:focus-visible{outline:2px solid #ff85c8;outline-offset:3px}#play{background:#6ce6ef;color:#080e1c;font-weight:600;min-width:80px}.timeline{flex:1;min-width:180px}#clock{font:13px monospace;min-width:105px}.note{font-size:12px;color:#93a9c2;margin:14px 0 0}#status{font:13px monospace;color:#6ce6ef;min-height:24px;margin:14px 0}
@media(max-width:750px){body{padding:12px}.plots{grid-template-columns:1fr}canvas{height:330px}.parameters{grid-template-columns:repeat(2,1fr);gap:16px}.controls{padding:16px}}

.parameters{grid-template-columns:repeat(5,1fr)}.plots{grid-template-columns:1fr 1fr}canvas{height:285px}@media(max-width:800px){.parameters{grid-template-columns:repeat(2,1fr)}.plots{grid-template-columns:1fr}}
</style></head><body><main><h1>Noisy gene expression</h1>
<p>Constitutive production versus an OFF ⇌ ON promoter. Only ON produces mRNA; degradation continues in either state.<br>Match the stationary mean: constitutive rate = k k_on / (k_on + k_off). All cells start with zero mRNA; regulated promoters start OFF.</p>
<div class="panel"><div class="plots"><canvas id="constTrace" role="img" aria-label="Constitutive mRNA trajectory"></canvas><canvas id="regTrace" role="img" aria-label="Regulated mRNA trajectory with ON intervals"></canvas><canvas id="constHist" role="img" aria-label="Constitutive copy-number distribution"></canvas><canvas id="regHist" role="img" aria-label="Regulated copy-number distribution"></canvas></div>
<div class="controls"><div class="parameters" id="parameters"></div><div class="transport"><button id="play" type="button">Play</button><button id="restart" type="button">Restart</button><button id="noise" type="button">New noise</button><label for="speed">Speed <select id="speed"><option value="0.5">0.5×</option><option value="1" selected>1×</option><option value="2">2×</option></select></label><div class="timeline"><label for="time">Time / τ</label><input id="time" type="range" min="0" max="40" value="0" step="0.2"></div><span id="clock"></span></div>
<button id="cancel" type="button" disabled>Cancel calculation</button><div id="calculation" role="status" aria-live="polite"></div><div id="status" role="status"></div><p class="note">Each histogram uses 300 independent cells at the selected time. Bars: current cells. White line: exact stationary distribution; it is not a transient prediction.<br>Top panels show one cell per model. Orange background indicates the regulated promoter is ON. Dashed lines mark the common stationary mean. τ = 1/γ.<br>Gillespie updates use exact waiting times. Timeline samples may miss brief events. Parameter changes restart the simulation with the same seed. New noise changes the seed.</p>
<p class="note">Illustrative rates; model reference: <a style="color:#6ce6ef" href="https://doi.org/10.1371/journal.pbio.0040309">Raj et al., PLoS Biology 4, e309 (2006)</a>.</p></div></div></main><script>
'use strict';
const DEFAULTS=__PLAYER_DEFAULTS__;
const $=id=>document.getElementById(id),controls={},N=300,frames=200;
for(const [key,label,min,max,step,value]of [['k','ON transcription k',2,40,1,20],['gamma','Degradation γ',0.5,2,0.1,1],['kon','Activation k_on',0.05,2,0.05,0.2],['koff','Deactivation k_off',0.05,2,0.05,0.3],['duration','Duration / τ',10,100,5,40]]){
 const box=document.createElement('div');box.innerHTML=`<label for="${key}">${label}<output id="${key}Value"></output></label><input id="${key}" type="range" min="${Math.min(min,DEFAULTS[key])}" max="${Math.max(max,DEFAULTS[key])}" step="any" value="${DEFAULTS[key]}">`;$('parameters').appendChild(box);controls[key]=$(key);controls[key].addEventListener('input',()=>{$(key+'Value').textContent=Number(controls[key].value).toFixed(2);});controls[key].addEventListener('change',recalculate);
}
let model={},counts=[],onStates=[],theory=[],index=0,cursor=0,playing=false,lastStamp=null,seed=DEFAULTS.seed;
function randomSource(seedValue){let state=seedValue>>>0;return ()=>{state=(state+0x6D2B79F5)>>>0;let t=state;t=Math.imul(t^(t>>>15),t|1);t^=t+Math.imul(t^(t>>>7),t|61);return ((t^(t>>>14))>>>0)/4294967296;};}
function logGamma(z){
 const coefficients=[676.5203681218851,-1259.1392167224028,771.32342877765313,-176.61502916214059,12.507343278686905,-0.13857109526572012,9.9843695780195716e-6,1.5056327351493116e-7];
 if(z<0.5)return Math.log(Math.PI)-Math.log(Math.sin(Math.PI*z))-logGamma(1-z);
 z-=1;let x=0.99999999999980993;for(let i=0;i<coefficients.length;i++)x+=coefficients[i]/(z+i+1);const t=z+7.5;return 0.5*Math.log(2*Math.PI)+(z+0.5)*Math.log(t)-t+Math.log(x);
}
function stationaryProbabilities(){
 const a=model.kon/model.gamma,b=model.koff/model.gamma,s=model.k/model.gamma;
 const maxM=Math.ceil(s+10*Math.sqrt(s+1)),constitutive=[],regulated=[];
 for(let m=0;m<=maxM;m++){
  constitutive.push(Math.exp(-model.mean+m*Math.log(model.mean)-logGamma(m+1)));
  // Kummer transformation: positive series avoids cancellation at negative s.
  let sum=1,term=1;for(let j=1;j<1000;j++){term*=((b+j-1)/(a+b+m+j-1))*s/j;sum+=term;if(j>s&&term<sum*1e-14)break;}
  const pref=m*Math.log(s)-logGamma(m+1)+logGamma(a+m)-logGamma(a)+logGamma(a+b)-logGamma(a+b+m);
  regulated.push(Math.exp(pref-s+Math.log(sum)));
 }return [constitutive,regulated];
}
function* simulationSteps(){
 setPlaying(false);model=Object.fromEntries(Object.entries(controls).map(([key,input])=>[key,Number(input.value)]));for(const key of Object.keys(controls))$(key+'Value').textContent=model[key].toFixed(2);
 model.tau=1/model.gamma;model.p=model.kon/(model.kon+model.koff);model.kconst=model.k*model.p;model.mean=model.kconst/model.gamma;model.fano=1+model.k*model.koff/((model.kon+model.koff)*(model.gamma+model.kon+model.koff));
 const random=randomSource(seed),duration=model.duration*model.tau,step=duration/frames;
 counts=[Array.from({length:frames+1},()=>new Uint16Array(N)),Array.from({length:frames+1},()=>new Uint16Array(N))];onStates=Array.from({length:frames+1},()=>new Uint8Array(N));model.maxCount=1;
 for(let type=0;type<2;type++)for(let cell=0;cell<N;cell++){
  let t=0,m=0,on=type===0,sample=0;
  while(sample<=frames){
   yield (type*N+cell+sample/(frames+1))/(2*N);
   const switching=type?(on?model.koff:model.kon):0,production=on?(type?model.k:model.kconst):0,degradation=model.gamma*m,total=switching+production+degradation;
   const next=t-Math.log(Math.max(random(),Number.EPSILON))/total;
   while(sample<=frames&&sample*step<next){counts[type][sample][cell]=m;if(type)onStates[sample][cell]=Number(on);sample++;}
   if(next>duration)break;
   const choice=random()*total;if(choice<switching)on=!on;else if(choice<switching+production)m++;else m--;t=next;model.maxCount=Math.max(model.maxCount,m);
  }
 }
 theory=stationaryProbabilities();index=0;cursor=0;$('time').max=model.duration;$('time').step=model.duration/frames;resize();
}
function setup(id){const canvas=$(id),ctx=canvas.getContext('2d'),w=canvas.clientWidth,h=canvas.clientHeight;ctx.fillStyle='#0c1629';ctx.fillRect(0,0,w,h);ctx.font='12px system-ui';return {ctx,w,h};}
function drawTrace(type){const {ctx,w,h}=setup(type?'regTrace':'constTrace'),left=52,right=w-22,top=42,bottom=h-45,max=model.maxCount*1.1;
 const px=j=>left+j/frames*(right-left),py=m=>bottom-m/max*(bottom-top);
 if(type){ctx.fillStyle='rgba(255,188,112,0.10)';for(let j=0;j<index;j++)if(onStates[j][0])ctx.fillRect(px(j),top,(right-left)/frames+0.5,bottom-top);}
 ctx.strokeStyle='#23384f';ctx.fillStyle='#a8bad0';ctx.lineWidth=1;
 for(let j=0;j<=4;j++){const value=j*max/4;ctx.beginPath();ctx.moveTo(left,py(value));ctx.lineTo(right,py(value));ctx.stroke();ctx.fillText(value.toFixed(0),12,py(value)+4);ctx.fillText((j*model.duration/4).toFixed(0),px(j*frames/4)-8,bottom+22);}
 ctx.strokeStyle='#879bb5';ctx.setLineDash([5,5]);ctx.beginPath();ctx.moveTo(left,py(model.mean));ctx.lineTo(right,py(model.mean));ctx.stroke();ctx.setLineDash([]);
 ctx.strokeStyle=type?'#ffbc70':'#6ce6ef';ctx.lineWidth=1.5;ctx.beginPath();ctx.moveTo(px(0),py(0));
 for(let j=1;j<=index;j++){ctx.lineTo(px(j),py(counts[type][j-1][0]));ctx.lineTo(px(j),py(counts[type][j][0]));}ctx.stroke();ctx.fillStyle='#a8bad0';ctx.fillText(type?'Regulated mRNA | shaded = ON':'Constitutive mRNA',16,22);ctx.fillText('t / τ',w/2,h-7);
}
function drawHistogram(type){const {ctx,w,h}=setup(type?'regHist':'constHist'),left=52,right=w-22,top=45,bottom=h-45,values=counts[type][index],maxM=Math.max(theory[type].length-1,model.maxCount);
 const hist=new Float64Array(maxM+1);for(const value of values)hist[value]+=1/N;
 let ymax=0;for(const value of hist)ymax=Math.max(ymax,value);for(const value of theory[type])ymax=Math.max(ymax,value);ymax*=1.15;
 const px=m=>left+(m+0.5)/(maxM+1)*(right-left),py=p=>bottom-p/ymax*(bottom-top);ctx.strokeStyle='#23384f';ctx.fillStyle='#a8bad0';ctx.lineWidth=1;
 for(let j=0;j<=4;j++){const value=j*ymax/4;ctx.beginPath();ctx.moveTo(left,py(value));ctx.lineTo(right,py(value));ctx.stroke();ctx.fillText(value.toFixed(2),5,py(value)+4);ctx.fillText((j*maxM/4).toFixed(0),px(j*maxM/4)-8,bottom+20);}
 ctx.fillStyle=type?'#ffbc70':'#6ce6ef';ctx.globalAlpha=0.6;const width=(right-left)/(maxM+1);for(let m=0;m<hist.length;m++)ctx.fillRect(px(m)-width/2,py(hist[m]),Math.max(1,width-0.4),bottom-py(hist[m]));ctx.globalAlpha=1;
 ctx.strokeStyle='#edf5ff';ctx.lineWidth=1.5;ctx.beginPath();theory[type].forEach((p,m)=>m?ctx.lineTo(px(m),py(p)):ctx.moveTo(px(m),py(p)));ctx.stroke();ctx.fillStyle='#a8bad0';ctx.fillText(type?'Regulated P(m) | current vs stationary':'Constitutive P(m) | current vs stationary',16,22);ctx.fillText('mRNA count m',w/2-35,h-7);
}
function draw(){if(!ready)return;drawTrace(0);drawTrace(1);drawHistogram(0);drawHistogram(1);$('time').value=model.duration*index/frames;$('clock').textContent=`t/τ = ${(model.duration*index/frames).toFixed(1)}`;$('status').textContent=`Stationary mean = ${model.mean.toFixed(2)}   Fano: constitutive 1.00, regulated ${model.fano.toFixed(2)}   τ = ${model.tau.toFixed(2)}`;}
function resize(){for(const id of ['constTrace','regTrace','constHist','regHist']){const c=$(id),dpr=window.devicePixelRatio||1;c.width=Math.round(c.clientWidth*dpr);c.height=Math.round(c.clientHeight*dpr);c.getContext('2d').setTransform(dpr,0,0,dpr,0,0);}if(counts.length)draw();}
function setPlaying(value){playing=value;lastStamp=null;$('play').textContent=value?'Pause':'Play';}
$('play').addEventListener('click',()=>{if(index===frames){index=0;cursor=0;}setPlaying(!playing);draw();});$('restart').addEventListener('click',()=>{setPlaying(false);index=0;cursor=0;draw();});$('noise').addEventListener('click',()=>{seed++;recalculate();});$('time').addEventListener('input',()=>{setPlaying(false);index=Math.min(frames,Math.round(Number($('time').value)/model.duration*frames));cursor=index;draw();});window.addEventListener('resize',resize);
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
