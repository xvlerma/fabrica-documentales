// Descarga TODAS las imagenes del nodo Flux Fast de Weave, una a una, SIN dialogos
// ("Download all" abre un "Guardar como" nativo que solo un humano puede pulsar).
// Uso (Chrome externo, pestana del flujo, tool javascript_tool de Claude in Chrome):
//   pegar este script tal cual. Deja weave_01.jpg ... weave_NN.jpg en la carpeta Descargas.
// No devuelve ni escribe URLs firmadas (el tool las bloquea si salen en la salida).
const sleep=ms=>new Promise(r=>setTimeout(r,ms));
const ev=t=>{for(const ty of ['pointerdown','mousedown','pointerup','mouseup','click'])t.dispatchEvent(new MouseEvent(ty,{bubbles:true,cancelable:true,view:window}));};
const counter=()=>[...document.querySelectorAll('*')].find(e=>e.children.length==0&&/^\d+\s*\/\s*\d+$/.test(e.textContent.trim()));
// el contador "k / N" solo aparece al pasar el raton por la imagen del nodo (hover) o con el nodo seleccionado
const c=counter(); if(!c) throw new Error('sin contador: pasa el raton por la imagen del nodo');
let row=c.parentElement; for(let i=0;i<4&&row.querySelectorAll('button').length<3;i++) row=row.parentElement;
const btns=[...row.querySelectorAll('button')], rc=c.getBoundingClientRect();
const prev=btns.filter(b=>b.getBoundingClientRect().right<=rc.left+2).pop();
const next=btns.find(b=>b.getBoundingClientRect().left>=rc.right-2);
if(!prev||!next) throw new Error('botones no encontrados');
const idx=()=>+counter().textContent.split('/')[0], total=+counter().textContent.split('/')[1];
let g=0; while(idx()>1&&g++<200){ev(prev);await sleep(120);}
const out=[];
for(let k=1;k<=total;k++){
  await sleep(500);
  const im=[...document.querySelectorAll('img')].find(i=>i.naturalWidth==1344);   // version completa 1344x768
  const b=await (await fetch(im.src)).blob();
  const a=document.createElement('a'); a.href=URL.createObjectURL(b);
  a.download='weave_'+String(idx()).padStart(2,'0')+'.jpg'; document.body.appendChild(a); a.click(); a.remove();
  out.push(b.size); await sleep(250); if(k<total) ev(next);
}
'bajadas '+out.length+' min '+Math.min(...out)+' max '+Math.max(...out)
