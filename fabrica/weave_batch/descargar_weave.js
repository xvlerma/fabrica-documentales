// Descarga del carrusel del nodo Flux Fast de Weave como UN SOLO ZIP, sin dialogos.
// (Chrome bloquea las descargas automaticas multiples; "Download all" abre un "Guardar como" imposible de pulsar sin humano.)
// Uso (Chrome externo, pestana del flujo; javascript_tool de Claude in Chrome):
//  1) pasar el raton por la imagen del nodo Flux (aparece el contador "k / N", con left>650)
//  2) definir ANTES de pegar:  window.__cfg={start:<primera posicion 1-based>, name:'weave_xxx.zip', prefix:'t3_'}
//     (start = total-N+1 para bajar solo la ultima tanda; el carrusel ACUMULA resultados)
//  3) pegar el script (corre en 2o plano; el tool corta a 45 s). Progreso: JSON.stringify(window.__dl)
//  Descarga UN zip (store, sin compresion) con prefix01.jpg.. en Descargas. NUNCA devuelve URLs firmadas.
// Luego: device_stage_files de C:\Users\verge\Downloads\<name> -> unzip -> importar.py. Antes de volver a bajar, mirar el
// registro (ESTADO/PRESUPUESTO): no se descarga dos veces lo ya bueno.
window.__dl={n:0,done:false,err:null};
(async()=>{try{
const cfg=window.__cfg||{start:1,name:'weave_lote.zip',prefix:'w_'};
const sleep=ms=>new Promise(r=>setTimeout(r,ms));
const ev=t=>{for(const ty of ['pointerdown','mousedown','pointerup','mouseup','click'])t.dispatchEvent(new MouseEvent(ty,{bubbles:true,cancelable:true,view:window}));};
const counter=()=>[...document.querySelectorAll('*')].find(e=>e.children.length==0&&/^\d+ \/ \d+$/.test(e.textContent.trim()));
const btn=a=>document.querySelector(`button[aria-label="${a}"]`);
const idx=()=>+counter().textContent.split('/')[0], total=+counter().textContent.split('/')[1];
let g=0; while(idx()>cfg.start&&g++<400){ev(btn('Previous item'));await sleep(120);}
g=0; while(idx()<cfg.start&&g++<400){ev(btn('Next item'));await sleep(120);}
let last='';
const full=async()=>{for(let t=0;t<80;t++){const im=[...document.querySelectorAll('img')].find(i=>i.naturalWidth>=1000&&i.complete&&i.src!==last);if(im){last=im.src;return im;}await sleep(250);}throw new Error('sin imagen NUEVA full-res en '+idx());};
const T=new Uint32Array(256).map((_,n)=>{for(let k=0;k<8;k++)n=n&1?0xEDB88320^(n>>>1):n>>>1;return n>>>0;});
const crc=u=>{let c=~0;for(const b of u)c=T[(c^b)&255]^(c>>>8);return ~c>>>0;};
const files=[]; const vistos=new Set(); const N=total-cfg.start+1;
for(let k=0;k<N;k++){
  await sleep(600); const im=await full();
  const u=new Uint8Array(await (await fetch(im.src)).arrayBuffer());
  const hh=u.length+'_'+u[1000]+'_'+u[5000]+'_'+u[20000]; if(vistos.has(hh))throw new Error('duplicado en '+idx()); vistos.add(hh);
  files.push({name:cfg.prefix+String(k+1).padStart(2,'0')+'.jpg',u,c:crc(u)});
  window.__dl.n=k+1; if(k<N-1){ev(btn('Next item'));await sleep(400);}
}
const enc=new TextEncoder(), parts=[], cd=[]; let off=0;
const w16=(v,x)=>v.push(x&255,x>>8&255), w32=(v,x)=>v.push(x&255,x>>8&255,x>>16&255,x>>>24&255);
for(const f of files){const nm=enc.encode(f.name), h=[];
  w32(h,0x04034b50);w16(h,20);w16(h,0);w16(h,0);w16(h,0);w16(h,0x21);w32(h,f.c);w32(h,f.u.length);w32(h,f.u.length);w16(h,nm.length);w16(h,0);
  parts.push(new Uint8Array(h),nm,f.u);
  const c=[];w32(c,0x02014b50);w16(c,20);w16(c,20);w16(c,0);w16(c,0);w16(c,0);w16(c,0x21);w32(c,f.c);w32(c,f.u.length);w32(c,f.u.length);w16(c,nm.length);w16(c,0);w16(c,0);w16(c,0);w16(c,0);w32(c,0);w32(c,off);
  cd.push(new Uint8Array(c),nm); off+=h.length+nm.length+f.u.length;}
let cs=0; for(const p of cd){parts.push(p);cs+=p.length;}
const e=[];w32(e,0x06054b50);w16(e,0);w16(e,0);w16(e,files.length);w16(e,files.length);w32(e,cs);w32(e,off);w16(e,0); parts.push(new Uint8Array(e));
const a=document.createElement('a'); a.href=URL.createObjectURL(new Blob(parts,{type:'application/zip'})); a.download=cfg.name;
document.body.appendChild(a); a.click(); a.remove(); window.__dl.done=true;}catch(e){window.__dl.err=String(e)}})();
'lanzado'
