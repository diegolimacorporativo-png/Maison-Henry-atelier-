// Henry Ateliê · vetor: cores e limites da faca
// Arquivo separado do index.html (Refino 5). Funções puras, sem estado da aplicação.
function vcol(c){c=String(c).trim();let m=/^#([0-9a-f]{6})$/i.exec(c);if(m)return{rgb:[0,2,4].map(i=>parseInt(m[1].slice(i,i+2),16)),a:1};m=/^#([0-9a-f]{3})$/i.exec(c);if(m)return{rgb:[...m[1]].map(h=>parseInt(h+h,16)),a:1};
 m=/^rgba?\(\s*([\d.]+)[ ,]+([\d.]+)[ ,]+([\d.]+)(?:[ ,/]+([\d.]+))?\s*\)$/.exec(c);if(m)return{rgb:[+m[1],+m[2],+m[3]],a:m[4]===undefined?1:+m[4]};return{rgb:[0,0,0],a:1}}
function vecBounds(rec){let x0=1e9,y0=1e9,x1=-1e9,y1=-1e9;for(const pl of rec.cut)for(const[x,y]of pl){if(x<x0)x0=x;if(y<y0)y0=y;if(x>x1)x1=x;if(y>y1)y1=y}return x0<x1?[x0,y0,x1,y1]:null}
