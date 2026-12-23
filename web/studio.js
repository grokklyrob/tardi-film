'use strict';
const $ = id => document.getElementById(id);
const audio = $('track'), video = $('take'), screenCanvas = $('film');
const sliders = [...document.querySelectorAll('.sliders input')];
const buttons = [...document.querySelectorAll('[data-look]')];
const fps = 24;
let keys = [[0,.5,.5]], look = 'iris', bypass = false, bands = filmKit.bands;
let pictureFile, musicFile, busy = false, last = -1;
function notice(message) {
  $('notice').hidden = !message;
  $('notice').textContent = message;
}
function clock(t) {
  return [Math.floor(t/60),Math.floor(t)%60,Math.floor(t*100)%100]
    .map(n => String(n).padStart(2,'0')).join(':').replace(/:(\d\d)$/,'.$1');
}
function frame() {
  return Math.min(bands.length-1, Math.floor(audio.currentTime*fps));
}
function anchor(n) {
  const k = keys.findIndex(([i]) => i > n);
  if (k < 0) return keys[keys.length-1].slice(1);
  const [a,x,y] = keys[k-1], [b,u,v] = keys[k];
  const f = (n-a)/(b-a);
  return [x+f*(u-x), y+f*(v-y)];
}

function makeRenderer(canvas) {
  const gl = canvas.getContext('webgl2', {preserveDrawingBuffer:true, alpha:false});
  if (!gl) throw new Error('Enable WebGL 2 or try a different browser.');
  const program = gl.createProgram();
  function attach(type, source) {
    const shader = gl.createShader(type);
    gl.shaderSource(shader, '#version 300 es\nprecision highp float;\n#define BROWSER\n'+source);
    gl.compileShader(shader);
    if (!gl.getShaderParameter(shader,gl.COMPILE_STATUS)) throw new Error(gl.getShaderInfoLog(shader));
    gl.attachShader(program,shader);
  }
  attach(gl.VERTEX_SHADER, `void main(){
    vec2 p=vec2((gl_VertexID << 1) & 2,gl_VertexID & 2);
    gl_Position=vec4(2.*p-1.,0.,1.);
  }`);
  attach(gl.FRAGMENT_SHADER,filmKit.shader);
  gl.linkProgram(program);
  if (!gl.getProgramParameter(program,gl.LINK_STATUS)) throw new Error(gl.getProgramInfoLog(program));
  gl.useProgram(program);
  const loc = name => gl.getUniformLocation(program,name);
  const tex=gl.TEXTURE_2D;
  gl.bindTexture(tex,gl.createTexture());
  gl.texParameteri(tex,gl.TEXTURE_WRAP_S,gl.CLAMP_TO_EDGE);
  gl.texParameteri(tex,gl.TEXTURE_WRAP_T,gl.CLAMP_TO_EDGE);
  gl.texParameteri(tex,gl.TEXTURE_MIN_FILTER,gl.LINEAR);
  gl.texImage2D(tex,0,gl.RGBA,1,1,0,gl.RGBA,gl.UNSIGNED_BYTE,new Uint8Array(4));
  return (t,levels,position,material,size,clip) => {
    const color=$('tint').value.slice(1).match(/../g).map(x=>parseInt(x,16)/255);
    gl.uniform2f(loc('resolution'),canvas.width,canvas.height);
    gl.uniform2f(loc('sourceSize'),clip?clip.videoWidth:0,clip?clip.videoHeight:0);
    if(clip) gl.texImage2D(tex,0,gl.RGBA,gl.RGBA,gl.UNSIGNED_BYTE,clip);
    gl.uniform2fv(loc('anchor'),position);
    gl.uniform3fv(loc('sound'),levels);
    gl.uniform3fv(loc('tint'),color);
    gl.uniform1f(loc('clockTime'),t);
    gl.uniform1f(loc('scale'),size);
    gl.uniform1f(loc('gain'),Number($('gain').value));
    gl.uniform1f(loc('strength'),Number($('mix').value));
    gl.uniform1i(loc('form'),filmKit.looks.indexOf(material));
    gl.drawArrays(gl.TRIANGLES,0,3);
  };
}

function waveform(t) {
  const c=$('wave'), ctx=c.getContext('2d');
  c.width=Math.round(c.clientWidth*devicePixelRatio);
  c.height=Math.round(c.clientHeight*devicePixelRatio);
  const head=t/Number($('seek').max)*c.width;
  const stride=3*devicePixelRatio;
  for(let i=0;i<c.width;i+=stride) {
    const [b,m,h]=bands[Math.floor(i/c.width*bands.length)];
    const height=Math.min(1,.06+b*.27+m*.39+h*.27)*c.height;
    ctx.fillStyle=i<=head?'#ff633c':'#77767c';
    ctx.fillRect(i,(c.height-height)/2,stride*.6,height);
  }
  for(const [n] of keys.slice(1)){
    ctx.fillStyle='#ffca82';
    ctx.fillRect(n/bands.length*c.width,0,3,9);
  }
  ctx.fillStyle='#fff';
  ctx.fillRect(head,0,devicePixelRatio*1.5,c.height);
}
let draw;
function paint() {
  if(!draw) return;
  const n=frame(), pos=anchor(n);
  draw(n/fps,bands[n],pos,bypass?'plate':look,+$('size').value,
       pictureFile&&video.readyState>=2?video:null);
  $('position').textContent=pos.map(v=>v.toFixed(3)).join(' / ')+'  ·  '+keys.length+' key'+(keys.length>1?'s':'');
  $('time').textContent=clock(audio.currentTime);
  $('seek').value=audio.currentTime;
  $('total').textContent=clock(+$('seek').max);
  waveform(audio.currentTime);
  last=n;
}
function update() {
  for(const s of sliders) {
    s.nextElementSibling.textContent=s.id==='mix'?Math.round(s.value*100)+'%':(+s.value).toFixed(2);
    s.style.setProperty('--pct',((s.value-s.min)/(s.max-s.min)*100)+'%');
  }
  for(const button of buttons) button.setAttribute('aria-pressed',look===button.dataset.look);
  $('hex').textContent=$('tint').value.toUpperCase();
  $('bypass').setAttribute('aria-pressed',bypass);
  paint();
}
function sync() {
  if(!pictureFile||!Number.isFinite(video.duration)) return;
  const target=Math.min(audio.currentTime,Math.max(0,video.duration-.001));
  if(!video.seeking && Math.abs(video.currentTime-target)>(audio.paused?.001:.09)) video.currentTime=target;
  if(!audio.paused&&video.paused&&audio.currentTime<video.duration) video.play().catch(()=>notice('Cannot play this clip. Try an H.264 MP4.'));
}
function tick(){
  if(!audio.paused && frame()!==last){sync();paint();}
  requestAnimationFrame(tick);
}
function toggle(){
  if(busy) return;
  if(audio.paused) audio.play().catch(()=>notice('Unable to play. Pick a supported music file.'));
  else audio.pause();
}
audio.onplay=()=>{
  $('play').setAttribute('aria-label','Pause');
  $('play').querySelector('path').setAttribute('d','M5 4H10V20H5ZM14 4H19V20H14Z');
  sync();
};
audio.onpause=()=>{
  video.pause();
  $('play').setAttribute('aria-label','Play');
  $('play').querySelector('path').setAttribute('d','M6 3L21 12L6 21Z');
};
audio.onloadedmetadata=()=>{ $('seek').max=audio.duration; paint(); };
video.onloadeddata=()=>{sync();paint();};
video.onseeked=()=>{ if(audio.paused) sync(); paint(); };
video.onerror=()=>{notice('Unsupported video. Choose another clip.');};
$('seek').oninput=e=>{audio.currentTime=+e.target.value;sync();paint();};
$('sound').onclick=()=>{
  audio.muted=!audio.muted;
  $('sound').setAttribute('aria-pressed',audio.muted);
  $('sound').setAttribute('aria-label',audio.muted?'Unmute':'Mute');
  $('soundLines').style.visibility=audio.muted?'hidden':'visible';
};
$('play').onclick=toggle;
$('help').onclick=()=>{audio.pause();$('guide').showModal();};
$('bypass').onclick=()=>{bypass=!bypass;update();};
$('clear').onclick=()=>{keys=[[0,.5,.5]];paint();};
$('reset').onclick=()=>{
  for(const s of [...sliders,$('tint')]) s.value=s.defaultValue;
  look='iris';bypass=false;keys=[[0,.5,.5]];update();
};
function add(n,xy){
  keys=keys.filter(k=>k[0]!==n).concat([[n,...xy]]).sort((a,b)=>a[0]-b[0]);paint();
}
$('key').onclick=()=>{audio.pause();add(frame(),anchor(frame()));};
screenCanvas.onpointerdown=e=>{
  const rect=screenCanvas.getBoundingClientRect();
  const xy=[(e.clientX-rect.left)/rect.width,(e.clientY-rect.top)/rect.height].map(v=>+v.toFixed(4));
  if(e.shiftKey||keys.length>1){audio.pause();add(frame(),xy);}
  else {keys=[[0,...xy]];paint();}
};
for(const s of [...sliders,$('tint')]) s.oninput=update;
for(const b of buttons) b.onclick=()=>{look=b.dataset.look;bypass=false;update();};
document.addEventListener('keydown',e=>{
  if(e.code==='Space' && !e.target.closest('button,input,dialog') && !$('guide').open){
    e.preventDefault();toggle();
  }
});

// Browser-only preview analysis. The offline render reanalyzes the source PCM.
async function analyze(file){
  const decoder=new OfflineAudioContext(1,1,48000);
  const buf=await decoder.decodeAudioData(await file.arrayBuffer());
  if(buf.duration<.1) throw new Error('Choose at least 0.1 seconds of music.');
  const result=Array.from({length:Math.ceil(buf.duration*fps)},()=>[]);
  for (const [lo,hi] of [[30,85],[370,2400],[3600,11500]]) {
    const ctx=new OfflineAudioContext(1,buf.length,48000), input=ctx.createBufferSource();
    input.buffer=buf;
    const hp=ctx.createBiquadFilter(),lp=ctx.createBiquadFilter();
    hp.type='highpass';hp.frequency.value=lo;lp.type='lowpass';lp.frequency.value=hi;
    input.connect(hp).connect(lp).connect(ctx.destination);
    input.start();
    const samples=(await ctx.startRendering()).getChannelData(0);
    const rms=result.map((_,i)=>{
      let sum=0;
      for(let k=i*2000;k<Math.min(samples.length,(i+1)*2000);k++)sum+=samples[k]*samples[k];
      return Math.sqrt(sum/2000);
    });
    const ref=Math.max(.002,rms.slice().sort((a,b)=>a-b)[Math.floor(rms.length*.96)]);
    result.forEach((v,i)=>v.push(Math.min(1.24,rms[i]/ref)));
  }
  return result;
}
$('picture').onchange=e=>{
  const file=e.target.files[0]; if(!file) return;
  audio.pause();notice('');
  if(pictureFile) URL.revokeObjectURL(video.src);
  pictureFile=file;video.src=URL.createObjectURL(file);
  $('pictureName').textContent=file.name;
};
$('music').onchange=async e=>{
  const file=e.target.files[0]; if(!file) return;
  busy=true;audio.pause();notice('Listening…');e.target.disabled=true;
  try {
    bands=await analyze(file);
    if(musicFile) URL.revokeObjectURL(audio.src);
    musicFile=file;audio.src=URL.createObjectURL(file);
    $('musicName').textContent=file.name;
    keys=keys.filter(k=>k[0]<bands.length);
    notice('');sync();paint();
  }catch(err){notice('Unable to decode this soundtrack. Try a WAV file.');}
  finally{busy=false;e.target.disabled=false;}
};
function save(blob,name){
  const a=document.createElement('a');a.href=URL.createObjectURL(blob);a.download=name;
  a.click();setTimeout(()=>URL.revokeObjectURL(a.href),30000);
}
$('still').onclick=()=>screenCanvas.toBlob(b=>save(b,'tardi-frame.png'));
$('save').onclick=()=>{
  if(busy||!draw) return;
  const shot={frame:0,look,color:$('tint').value,anchor:keys};
  for(const s of sliders)shot[s.id]=+s.value;
  if(pictureFile){shot.video=pictureFile.name;shot.tail='hold';}
  const recipe={version:1,width:1080,height:1920,fps,music:musicFile?.name||'score.wav',shots:[shot]};
  save(new Blob([JSON.stringify(recipe,null,2)+'\n'],{type:'application/json'}),'film.json');
};
try{
  draw=makeRenderer(screenCanvas);
  for(const b of buttons) makeRenderer(b.querySelector('canvas'))(.25,[.25,.3,.1],[.5,.5],b.dataset.look,.82,null);
  audio.currentTime=.125;
  update();tick();window.addEventListener('resize',paint);
}catch(err){notice(err.message);}
