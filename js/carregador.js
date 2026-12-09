// Henry Ateliê · carregador de bibliotecas externas (cdnjs com espelho jsDelivr)
// Arquivo separado do index.html (Refino 5).
const JS={};
const LIBS={three:[['https://cdnjs.cloudflare.com/ajax/libs/three.js/r128/three.min.js'],['https://cdn.jsdelivr.net/npm/three@0.128.0/build/three.min.js']],
 jspdf:[['https://cdnjs.cloudflare.com/ajax/libs/jspdf/2.5.1/jspdf.umd.min.js'],['https://cdn.jsdelivr.net/npm/jspdf@2.5.1/dist/jspdf.umd.min.js']],
 qrcode:[['https://cdnjs.cloudflare.com/ajax/libs/qrcode-generator/1.4.4/qrcode.min.js'],['https://cdn.jsdelivr.net/npm/qrcode-generator@1.4.4/qrcode.js']],
opentype:[['https://cdnjs.cloudflare.com/ajax/libs/opentype.js/1.3.4/opentype.min.js'],['https://cdn.jsdelivr.net/npm/opentype.js@1.3.4/dist/opentype.min.js']],
 pdfjs:[['https://cdnjs.cloudflare.com/ajax/libs/pdf.js/2.16.105/pdf.min.js','https://cdnjs.cloudflare.com/ajax/libs/pdf.js/2.16.105/pdf.worker.min.js'],['https://cdn.jsdelivr.net/npm/pdfjs-dist@2.16.105/build/pdf.min.js','https://cdn.jsdelivr.net/npm/pdfjs-dist@2.16.105/build/pdf.worker.min.js']]},
 LIBOK={opentype:()=>window.opentype,three:()=>window.THREE,jspdf:()=>window.jspdf,qrcode:()=>window.qrcode,pdfjs:()=>window.pdfjsLib},LIBP={};
function loadLib(k){if(LIBOK[k]())return Promise.resolve();return LIBP[k]||(LIBP[k]=(async()=>{for(const set of LIBS[k]){try{for(const u of set)await loadJS(u);if(LIBOK[k]())return}catch(e){}}delete LIBP[k];throw new Error('lib '+k)})())}
function loadJS(u){return JS[u]||(JS[u]=new Promise((ok,no)=>{const s=document.createElement('script');s.src=u;s.onload=ok;s.onerror=()=>{delete JS[u];no(new Error('load'))};document.head.append(s)}))}
