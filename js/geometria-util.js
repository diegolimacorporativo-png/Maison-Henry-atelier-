// Henry Ateliê · geometria: polígonos, deslocamento de contorno e segmentos
// Arquivo separado do index.html (Refino 5). Funções puras, sem estado da aplicação.
function offsetConvex(p,o){let a=0;p.forEach(([x,y],i)=>{const[q,r]=p[(i+1)%p.length];a+=x*r-q*y});const s=a>0?-1:1,n=p.length,L=[];
 for(let i=0;i<n;i++){const[x1,y1]=p[i],[x2,y2]=p[(i+1)%n],dx=x2-x1,dy=y2-y1,l=Math.hypot(dx,dy),nx=s*dy/l,ny=-s*dx/l;L.push([x1+nx*o,y1+ny*o,dx,dy])}
 const out=[];for(let i=0;i<n;i++){const A=L[(i+n-1)%n],B=L[i],den=A[2]*B[3]-A[3]*B[2];if(Math.abs(den)<1e-9){out.push([B[0],B[1]]);continue}const t=((B[0]-A[0])*B[3]-(B[1]-A[1])*B[2])/den;out.push([A[0]+A[2]*t,A[1]+A[3]*t])}return out}
const ar=p=>p.reduce((s,[x,y],i)=>{const[q,r]=p[(i+1)%p.length];return s+x*r-q*y},0);
const segs=P=>P.slice(1).map((q,i)=>[P[i][0],P[i][1],q[0],q[1]]);
function circPoly(cx,cy,r,n=72){const p=[];for(let i=0;i<n;i++){const a=i/n*Math.PI*2;p.push([cx+Math.cos(a)*r,cy+Math.sin(a)*r])}return p}
function isConvexP(p){let sg=0;for(let i=0;i<p.length;i++){const[a,b]=p[i],[c2,d]=p[(i+1)%p.length],[e,f]=p[(i+2)%p.length],z=(c2-a)*(f-d)-(d-b)*(e-c2);if(Math.abs(z)<1e-9)continue;const t=Math.sign(z);if(sg&&t!==sg)return false;sg=t}return true}
