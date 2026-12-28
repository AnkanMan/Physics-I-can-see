"""Standalone player generator. Edit this template, then rerun the notebook export cell."""
import json
import math

_DEFAULTS = {'C': 11.0, 'ratio': 0.01, 'r': 0.5, 'duration': 1200.0, 'k': 3.2, 'omega_T': 24.0, 'omega_D': 290.0, 'seed': 42}

def make_microtubules_player(**parameters):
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
    for name in ('duration', 'k'):
        if config[name] <= 0:
            raise ValueError(f"{name} must be positive")
    config["seed"] = int(config["seed"]) & 0xffffffff
    encoded = json.dumps(config, allow_nan=False).replace("<", "\\u003c")
    return _TEMPLATE.replace("__PLAYER_DEFAULTS__", encoded)

_TEMPLATE = r"""<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Microtubule growth and shrinkage</title><style>
:root{color-scheme:dark;font-family:system-ui,sans-serif;background:#080e1c;color:#edf5ff}*{box-sizing:border-box}body{margin:0;padding:24px}main{max-width:1120px;margin:auto}h1{font-size:28px;margin:0 0 10px}p{color:#a8bad0;font-size:14px;line-height:1.6}.panel{background:#0c1629;border:1px solid #23384f;border-radius:14px;overflow:hidden}.plots{display:grid;grid-template-columns:1.25fr 1fr}canvas{display:block;width:100%;height:420px}.controls{padding:22px;border-top:1px solid #23384f}.parameters{display:grid;grid-template-columns:repeat(4,1fr);gap:24px;margin-bottom:22px}label{display:block;color:#b7c9df;font-size:14px}output{float:right;color:#6ce6ef}input[type=range]{width:100%;accent-color:#6ce6ef;cursor:pointer;margin-top:12px}.transport{display:flex;gap:12px;align-items:center;flex-wrap:wrap}button,select{border:1px solid #38536d;border-radius:7px;padding:9px 14px;background:#14273e;color:#edf5ff;cursor:pointer}button:focus-visible,input:focus-visible,select:focus-visible{outline:2px solid #ff85c8;outline-offset:3px}#play{background:#6ce6ef;color:#080e1c;font-weight:600;min-width:80px}.timeline{flex:1;min-width:180px}#clock{font:13px monospace;min-width:105px}.note{font-size:12px;color:#93a9c2;margin:14px 0 0}#status{font:13px monospace;color:#6ce6ef;min-height:24px;margin:14px 0}
@media(max-width:750px){body{padding:12px}.plots{grid-template-columns:1fr}canvas{height:330px}.parameters{grid-template-columns:repeat(2,1fr);gap:16px}.controls{padding:16px}}

#full{height:170px}#tip{height:145px}.plots{grid-template-columns:1fr 1fr}canvas{height:330px}@media(max-width:750px){.plots{grid-template-columns:1fr}}
</style></head><body><main><h1>Microtubule growth and shrinkage</h1>
<p>Gillespie simulation: addition, removal, and random T → D hydrolysis. Tip at the right.<br>u = 3.2C, ω_T = 24 s⁻¹, ω_D = 290 s⁻¹. Length is measured in subunits: L/d = n.</p>
<div class="panel"><canvas id="full" role="img" aria-label="Entire microtubule from base to tip with the close-up region highlighted"></canvas><canvas id="tip" role="img" aria-label="Close-up of the terminal 80 subunits"></canvas><div class="plots"><canvas id="length" role="img" aria-label="Length versus time"></canvas><canvas id="kymo" role="img" aria-label="Time-position kymograph showing T and D subunits"></canvas></div>
<div class="controls"><div class="parameters" id="parameters"></div><div class="transport"><button id="play" type="button">Play</button><button id="restart" type="button">Restart</button><button id="noise" type="button">New realization</button>
<label for="speed">Speed <select id="speed"><option value="0.5">0.5×</option><option value="1" selected>1×</option><option value="2">2×</option></select></label><div class="timeline"><label for="time">Time (s)</label><input id="time" type="range" min="0" max="1200" step="2" value="0"></div><span id="clock"></span></div><button id="cancel" type="button" disabled>Cancel calculation</button><div id="calculation" role="status" aria-live="polite"></div><div id="status" role="status"></div>
<p class="note">Cyan: T (GTP-bound). Red: D (GDP-bound). The overview shows the entire filament on a fixed spatial scale. Its gold outline marks the final 80 subunits shown in the synchronized close-up below. The close-up follows the tip and shows at most 80 subunits. In the overview, a pixel containing several subunits is cyan if any T is present; otherwise it is red.<br>All events use exact exponential waiting times. Display snapshots are evenly spaced; events between snapshots may be missed. The kymograph shows the full run with a cursor at the selected time. When spatial pixels contain several subunits, cyan means at least one T is present in that bin.<br>The filament starts empty. Only addition at rate u is allowed at zero length. Changing a parameter restarts with the same seed; New realization changes the seed.</p>
<p class="note">Kinetic rates and u′/u = 0.01 default: <a style="color:#6ce6ef" href="https://doi.org/10.1038/srep45747">Aparna et al., Scientific Reports 7, 45747 (2017)</a>. This tutorial does not reproduce the paper's full phase-transition analysis.</p>
</div></div></main><script>
'use strict';
const DEFAULTS=__PLAYER_DEFAULTS__;
const $=id=>document.getElementById(id),controls={},frames=600;
for(const [key,label,min,max,step,value]of [['C','Concentration C [μM]',5,15,0.1,11],['ratio',"Addition ratio u′/u",0,1,0.001,0.01],['r','Hydrolysis r [s⁻¹]',0,1,0.05,0.5],['duration','Duration [s]',200,2000,100,1200]]){
 const box=document.createElement('div');box.innerHTML=`<label for="${key}">${label}<output id="${key}Value"></output></label><input id="${key}" type="range" min="${Math.min(min,DEFAULTS[key])}" max="${Math.max(max,DEFAULTS[key])}" step="any" value="${DEFAULTS[key]}">`;$('parameters').appendChild(box);controls[key]=$(key);controls[key].addEventListener('input',()=>{$(key+'Value').textContent=Number(controls[key].value).toFixed(key==='ratio'?3:2);});controls[key].addEventListener('change',recalculate);
}
let model={},samples=[],lengths=[],eventTimes=[],eventLengths=[],index=0,cursor=0,playing=false,lastStamp=null,seed=DEFAULTS.seed,kymoImage=null;
function randomSource(seedValue){let state=seedValue>>>0;return ()=>{state=(state+0x6D2B79F5)>>>0;let t=state;t=Math.imul(t^(t>>>15),t|1);t^=t+Math.imul(t^(t>>>7),t|61);return ((t^(t>>>14))>>>0)/4294967296;};}
function* simulationSteps(){
 setPlaying(false);model=Object.fromEntries(Object.entries(controls).map(([key,input])=>[key,Number(input.value)]));model.u=DEFAULTS.k*model.C;model.up=model.u*model.ratio;
 for(const key of Object.keys(controls))$(key+'Value').textContent=model[key].toFixed(key==='ratio'?3:2);
 const random=randomSource(seed),filament=[],tSites=new Set();let time=0,sampleIndex=0,maxN=0;
 samples=[];lengths=[];eventTimes=[0];eventLengths=[0];
 while(sampleIndex<=frames){
  yield time/model.duration;
  const tipT=filament.length===0||filament[filament.length-1]===1;
  const add=tipT?model.u:model.up,remove=filament.length?(tipT?DEFAULTS.omega_T:DEFAULTS.omega_D):0,hydro=model.r*tSites.size,total=add+remove+hydro;
  const next=time-Math.log(Math.max(random(),Number.EPSILON))/total;
  while(sampleIndex<=frames&&sampleIndex*model.duration/frames<next){samples.push(Uint8Array.from(filament));lengths.push(filament.length);sampleIndex++;}
  if(next>model.duration)break;
  const choice=random()*total;
  if(choice<add){tSites.add(filament.length);filament.push(1);}
  else if(choice<add+remove){tSites.delete(filament.length-1);filament.pop();}
  else{const sites=Array.from(tSites),site=sites[Math.floor(random()*sites.length)];filament[site]=0;tSites.delete(site);}
  time=next;maxN=Math.max(maxN,filament.length);eventTimes.push(time);eventLengths.push(filament.length);
 }
 model.maxN=Math.max(1,maxN);model.sampleStep=model.duration/frames;
 yield* buildKymograph();index=0;cursor=0;$('time').max=model.duration;$('time').step=model.sampleStep;resize();
}
function* buildKymograph(){
 const width=frames+1,height=Math.min(512,model.maxN);kymoImage=document.createElement('canvas');kymoImage.width=width;kymoImage.height=height;
 const ctx=kymoImage.getContext('2d'),image=ctx.createImageData(width,height),data=image.data;
 for(let j=0;j<data.length;j+=4){data[j]=12;data[j+1]=22;data[j+2]=41;data[j+3]=255;}
 for(let frame=0;frame<samples.length;frame++){
  yield 0.99;
  const state=samples[frame];for(let site=0;site<state.length;site++){
   const row=height-1-Math.min(height-1,Math.floor(site/model.maxN*height)),p=4*(row*width+frame);
   if(state[site]){data[p]=53;data[p+1]=185;data[p+2]=179;}
   else if(data[p+1]!==185){data[p]=235;data[p+1]=107;data[p+2]=101;}
  }
 }ctx.putImageData(image,0,0);
}
function setup(id){const canvas=$(id),ctx=canvas.getContext('2d'),w=canvas.clientWidth,h=canvas.clientHeight;ctx.fillStyle='#0c1629';ctx.fillRect(0,0,w,h);ctx.font='12px system-ui';return {ctx,w,h};}
function drawFullTubule(){
 const {ctx,w,h}=setup('full'),state=samples[index],left=50,right=w-30,top=48,barHeight=34;
 const px=n=>left+n/model.maxN*(right-left),bins=Math.max(1,Math.ceil(right-left));
 const overview=new Uint8Array(bins);
 for(let site=0;site<state.length;site++){
  const bin=Math.min(bins-1,Math.floor(site/model.maxN*bins));
  overview[bin]=Math.max(overview[bin],state[site]+1);
 }
 ctx.fillStyle='#a8bad0';ctx.fillText(`Full filament | base → tip | n = ${state.length}`,24,25);
 ctx.fillStyle='#15253a';ctx.fillRect(left,top,right-left,barHeight);
 for(let bin=0;bin<bins;bin++){
  if(!overview[bin])continue;ctx.fillStyle=overview[bin]===2?'#35b9b3':'#eb6b65';
  ctx.fillRect(left+bin*(right-left)/bins,top,(right-left)/bins,barHeight);
 }
 if(state.length){
  const start=Math.max(0,state.length-80);
  ctx.strokeStyle='#ffd166';ctx.lineWidth=2;
  ctx.strokeRect(px(start),top-4,Math.max(2,px(state.length)-px(start)),barHeight+8);
 }else{ctx.fillStyle='#a8bad0';ctx.fillText('Empty filament',left+8,top+22);}
 ctx.strokeStyle='#edf5ff';ctx.lineWidth=2;ctx.beginPath();ctx.moveTo(left,top-6);ctx.lineTo(left,top+barHeight+6);ctx.stroke();
 ctx.fillStyle='#a8bad0';
 for(let j=0;j<=4;j++)ctx.fillText((model.maxN*j/4).toFixed(0),px(model.maxN*j/4)-8,top+barHeight+22);
 ctx.fillText('Position from base / d',left,140);
 ctx.fillStyle='#ffd166';ctx.fillText('Gold: tip close-up region',left,158);
}
function drawTip(){
 const {ctx,w,h}=setup('tip'),state=samples[index],start=Math.max(0,state.length-80),count=state.length-start,left=24,right=w-24,cell=(right-left)/80;
 ctx.fillStyle='#a8bad0';ctx.fillText(`Tip close-up | n = ${state.length} | terminal ${count} subunits`,24,25);
 for(let j=0;j<80;j++){const site=start+j-(80-count),x=left+j*cell;ctx.fillStyle=site<start?'#15253a':state[site]?'#35b9b3':'#eb6b65';ctx.fillRect(x,48,Math.max(1,cell-1),32);}
 ctx.fillStyle='#a8bad0';ctx.fillText(count?`Sites ${start+1}–${state.length}`:'Empty filament',24,105);ctx.fillText('Tip →',right-38,105);ctx.strokeStyle='#ffd166';ctx.lineWidth=1.5;ctx.strokeRect(left-2,44,right-left+4,40);
}
function axes(ctx,w,h,title){const left=62,right=w-24,top=42,bottom=h-46;ctx.fillStyle='#a8bad0';ctx.fillText(title,16,22);ctx.strokeStyle='#23384f';ctx.lineWidth=1;
 for(let j=0;j<=4;j++){const y=bottom-j/4*(bottom-top);ctx.beginPath();ctx.moveTo(left,y);ctx.lineTo(right,y);ctx.stroke();ctx.fillText((model.maxN*j/4).toFixed(0),8,y+4);ctx.fillText((model.duration*j/4).toFixed(0),left+j/4*(right-left)-8,bottom+20);}ctx.fillText('Time (s)',w/2,h-7);return {left,right,top,bottom};}
function drawLength(){const {ctx,w,h}=setup('length'),{left,right,top,bottom}=axes(ctx,w,h,'Length / d');
 const px=t=>left+t/model.duration*(right-left),py=n=>bottom-n/model.maxN*(bottom-top);
 ctx.strokeStyle='#6ce6ef';ctx.lineWidth=1.5;ctx.beginPath();ctx.moveTo(px(0),py(0));
 // Keep all event times in the simulation; sample the display at the timeline grid.
 for(let j=1;j<=index;j++){ctx.lineTo(px(j*model.sampleStep),py(lengths[j]));}ctx.stroke();ctx.fillStyle='#edf5ff';ctx.beginPath();ctx.arc(px(index*model.sampleStep),py(lengths[index]),4,0,2*Math.PI);ctx.fill();
}
function drawKymo(){const {ctx,w,h}=setup('kymo'),{left,right,top,bottom}=axes(ctx,w,h,'T/D kymograph | position / d');ctx.imageSmoothingEnabled=false;ctx.drawImage(kymoImage,left,top,right-left,bottom-top);ctx.strokeStyle='#edf5ff';ctx.lineWidth=1.5;const x=left+index/frames*(right-left);ctx.beginPath();ctx.moveTo(x,top);ctx.lineTo(x,bottom);ctx.stroke();}
function draw(){if(!ready)return;drawFullTubule();drawTip();drawLength();drawKymo();$('time').value=index*model.sampleStep;$('clock').textContent=`${(index*model.sampleStep).toFixed(0)} s`;$('status').textContent=`u = ${model.u.toFixed(2)} s⁻¹   u′ = ${model.up.toFixed(3)} s⁻¹   n = ${lengths[index]}   snapshot interval = ${model.sampleStep.toFixed(2)} s`;}
function resize(){for(const id of ['full','tip','length','kymo']){const c=$(id),dpr=window.devicePixelRatio||1;c.width=Math.round(c.clientWidth*dpr);c.height=Math.round(c.clientHeight*dpr);c.getContext('2d').setTransform(dpr,0,0,dpr,0,0);}if(samples.length)draw();}
function setPlaying(value){playing=value;lastStamp=null;$('play').textContent=value?'Pause':'Play';}
$('play').addEventListener('click',()=>{if(index===frames){index=0;cursor=0;}setPlaying(!playing);draw();});$('restart').addEventListener('click',()=>{setPlaying(false);index=0;cursor=0;draw();});$('noise').addEventListener('click',()=>{seed++;recalculate();});$('time').addEventListener('input',()=>{setPlaying(false);index=Math.min(frames,Math.round(Number($('time').value)/model.sampleStep));cursor=index;draw();});window.addEventListener('resize',resize);
function tick(stamp){if(playing){if(lastStamp!==null){cursor=Math.min(frames,cursor+Math.min((stamp-lastStamp)/1000,0.1)*60*Number($('speed').value));index=Math.floor(cursor);draw();if(index===frames)setPlaying(false);}lastStamp=stamp;}requestAnimationFrame(tick);}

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
