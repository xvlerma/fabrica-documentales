// Descarga TODAS las imagenes del nodo Flux Fast de Weave, una a una, SIN dialogos
// ("Download all" abre un "Guardar como" nativo que solo un humano puede pulsar).
// Uso (Chrome externo, pestana del flujo; tool javascript_tool de Claude in Chrome):
//  1) pasar el raton por la imagen del nodo Flux (hace aparecer el contador "k / N")
//  2) pegar este script: corre en segundo plano (el tool corta a los 45 s); consultar el progreso con
//     JSON.stringify({n:window.__dl.n,done:window.__dl.done,err:window.__dl.err})
//  Deja weave_01.jpg ... weave_NN.jpg (1344x768) en Descargas. No devuelve URLs firmadas.
// OJO: el contador del iterador ("50/50") tambien casa con la regex; se descarta por posicion (left>650).
window.__dl={n:0,done:false,err:null,sizes:[]};
(async()=>{try{
const sleep=ms=>new Promise(r=>setTimeout(r,ms));
const ev=t=>{for(const ty of ['pointerdown','mousedown','pointerup','mouseup','click'])t.dispatchEvent(new MouseEvent(ty,{bubbles:true,cancelable:true,view:window}));};
const counter=()=>[...document.querySelectorAll('*')].find(e=>e.children.length==0&&/^\d+\s*\/\s*\d+$/.test(e.textContent.trim())&&e.getBoundingClientRect().left>650);
const prev=()=>document.querySelector('button[aria-label="Previous item"]'), next=()=>document.querySelector('button[aria-label="Next item"]');
const idx=()=>+counter().textContent.split('/')[0], total=+counter().textContent.split('/')[1];
let g=0; while(idx()>1&&g++<200){ev(prev());await sleep(120);}
for(let k=1;k<=total;k++){
  await sleep(600);
  const im=[...document.querySelectorAll('img')].find(i=>i.naturalWidth==1344);
  const b=await (await fetch(im.src)).blob();
  const a=document.createElement('a'); a.href=URL.createObjectURL(b);
  a.download='weave_'+String(idx()).padStart(2,'0')+'.jpg'; document.body.appendChild(a); a.click(); a.remove();
  window.__dl.n=k; window.__dl.sizes.push(b.size); await sleep(300); if(k<total) ev(next());
}
window.__dl.done=true;}catch(e){window.__dl.err=String(e)}})();
'lanzado'
