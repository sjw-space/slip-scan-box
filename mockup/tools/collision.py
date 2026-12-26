# 목업의 모든 부품·전선·전표가 움직이는 동안 서로 닿는지 검사하는 페이지를 만든다.
# 실행하면 build/collision.html 이 생긴다. 크롬에서 뒤에 구간을 붙여 열면 결과가 페이지 맨 아래에 나온다.
#   build/collision.html#clash-cas-0-9    4장 연속의 0~9초 (전체 0~42.5)
#   build/collision.html#clash-back-0-9   실패했을 때의 0~9초 (전체 0~28.7)
# CPU를 많이 쓴다. 한 번에 한 구간만 연다.
from pathlib import Path
HERE=Path(__file__).resolve().parent
s=(HERE.parent/'index.html').read_text(encoding='utf-8')
chk=r"""
{const [,m0,a0,a1]=/^clash-(cas|back)-([\d.]+)-([\d.]+)$/.exec(location.hash.slice(1));playing=false;mode=m0;
const grp=new Map([[AR,'arm'],[SHAFT[0],'shaft 1'],[SHAFT[1],'shaft 2'],[DOOR,'door'],[DRW,'drawer']]),slips=new Set([...SS,...HS.flat(),...BS.flat()]);
const own=o=>{for(let p=o;p;p=p.parent){if(slips.has(p))return'slip';if(grp.has(p))return grp.get(p)}return'fixed'};
const inPoly=(P,x,y)=>{let c=false;for(let i=0,j=P.length-1;i<P.length;j=i++){const a=P[i],b=P[j];if((a.y>y)!==(b.y>y)&&x<(b.x-a.x)*(y-a.y)/(b.y-a.y)+a.x)c=!c}return c};
const S=[],lin=(a,b,h)=>{const n=Math.max(1,Math.ceil((b-a)/h));return Array.from({length:n+1},(_,i)=>a+(b-a)*i/n)};
sc.updateMatrixWorld(true);
W.traverse(o=>{if(!o.isMesh||o===zone||o===cone||o.name==='ray')return;const w=own(o);if(w==='slip')return;const g=o.geometry,q=g.parameters,e=.35;let f,pts=[],nm=o.name;
 if(g.type==='BoxGeometry'){const h=[q.width/2,q.height/2,q.depth/2];f=(x,y,z)=>Math.min(h[0]-Math.abs(x),h[1]-Math.abs(y),h[2]-Math.abs(z));const L=h.map(a=>lin(-a+e,a-e,12));for(const x of L[0])for(const y of L[1])for(const z of L[2])pts.push([x,y,z])}
 else if(g.type==='CylinderGeometry'){const R=q.radiusTop,h=q.height/2;f=(x,y,z)=>Math.min(R-Math.hypot(x,z),h-Math.abs(y));for(const y of lin(-h+e,h-e,6))for(let a=0;a<360;a+=20)pts.push([(R-e)*Math.cos(a*rad),y,(R-e)*Math.sin(a*rad)])}
 else if(g.type==='ExtrudeGeometry'){const sh=q.shapes,P=sh.getPoints(8),H=sh.holes.map(h=>h.getPoints(16)),d=q.options.depth;const inn=(x,y)=>inPoly(P,x,y)&&!H.some(h=>inPoly(h,x,y));const seg=(x,y)=>{let q=1e9;for(const R of [P,...H])for(let i=0,j=R.length-1;i<R.length;j=i++){const a=R[j],b=R[i],ux=b.x-a.x,uy=b.y-a.y,l=ux*ux+uy*uy,k=l?Math.min(1,Math.max(0,((x-a.x)*ux+(y-a.y)*uy)/l)):0;q=Math.min(q,Math.hypot(x-a.x-k*ux,y-a.y-k*uy))}return q};f=(x,y,z)=>{if(!inn(x,y))return -1;const k=Math.min(z,d-z);return k<=.3?k:Math.min(k,seg(x,y))};const X=P.map(p=>p.x),Y=P.map(p=>p.y);if(d>50||w==='fixed'&&Math.max(...X)-Math.min(...X)>400)return;for(const x of lin(Math.min(...X)+e,Math.max(...X)-e,5))for(const y of lin(Math.min(...Y)+e,Math.max(...Y)-e,5))if(inn(x,y))for(const z of [e,d/2,d-e])pts.push([x,y,z])}
 else if(g.type==='TubeGeometry'){const a=g.attributes.position;f=()=>-1;for(let i=0;i<a.count;i+=2)pts.push([a.getX(i),a.getY(i),a.getZ(i)])}
 else return;
 g.computeBoundingSphere();nm=nm||g.type.slice(0,3)+' '+['x','y','z'].map(k=>o.position[k].toFixed(0)).join(',')+(q.width?' size '+[q.width,q.height,q.depth].map(a=>a.toFixed(0)).join('x'):'');S.push({o,w,f,pts,id:w+' '+nm,see:o.material===m.bin,inv:new THREE.Matrix4(),r:g.boundingSphere.radius,c:new THREE.Vector3(),c0:g.boundingSphere.center})});
const upd=b=>{b.inv.copy(b.o.matrixWorld).invert();b.c.copy(b.c0).applyMatrix4(b.o.matrixWorld);const e=b.o.matrixWorld.elements;b.wp=new Float32Array(b.pts.length*3);b.pts.forEach((p,i)=>{for(let k=0;k<3;k++)b.wp[3*i+k]=e[k]*p[0]+e[4+k]*p[1]+e[8+k]*p[2]+e[12+k]})};S.forEach(upd);
const bad={},add=(k,d)=>{const b=bad[k]=bad[k]||{n:0,max:0,t0:t,t1:t};b.n++;b.max=Math.max(b.max,d);b.t1=t};let frames=0;
const test=(A,wp,n,B,name)=>{const e=B.inv.elements;let mx=0;for(let i=0;i<n;i++){const x=wp[3*i],y=wp[3*i+1],z=wp[3*i+2];const dx=x-B.c.x,dy=y-B.c.y,dz=z-B.c.z;if(dx*dx+dy*dy+dz*dz>B.r*B.r)continue;const d=B.f(e[0]*x+e[4]*y+e[8]*z+e[12],e[1]*x+e[5]*y+e[9]*z+e[13],e[2]*x+e[6]*y+e[10]*z+e[14]);if(d>mx)mx=d}if(mx>.3)add(name+' x '+B.id,mx)};
const NEW=/cable|signal|sensor|LED|jack|board (5V|GND)|servo|switch|strip/,out=[];
S.forEach(b=>{if(b.o.geometry.type==='TubeGeometry')out.push('LEN '+b.o.name+' '+b.o.userData.len.toFixed(0))});
{const W5=S.filter(b=>b.o.geometry.type==='TubeGeometry'),near=(b)=>{const c=new THREE.Vector3().copy(b.c);I.worldToLocal(c);return c};
 for(const a of W5)for(const b of S){if(b===a||b.w!=='fixed'||b.o.geometry.type==='TubeGeometry')continue;let mx=0,at=0;const e=b.inv.elements,n=a.pts.length;for(let i=0;i<n;i++){const k=i/n;if(k<.06||k>.94)continue;const x=a.wp[3*i],y=a.wp[3*i+1],z=a.wp[3*i+2],d=b.f(e[0]*x+e[4]*y+e[8]*z+e[12],e[1]*x+e[5]*y+e[9]*z+e[13],e[2]*x+e[6]*y+e[10]*z+e[14]);if(d>mx){mx=d;at=k}}if(mx>.3)out.push('WIREHIT '+a.o.name+' in '+b.id+' depth '+mx.toFixed(1)+' at '+at.toFixed(2))}
 const el=S.filter(b=>{const p=near(b);return b.w==='fixed'&&p.z<-118&&p.z>-141&&b.o.geometry.type==='BoxGeometry'});
 for(const a of el)for(const b of S){if(a===b||b.w!=='fixed'||b.o.geometry.type==='TubeGeometry'||a.o.parent===b.o.parent&&a.o.parent!==I)continue;const e=b.inv.elements;let mx=0;for(let i=0;i<a.pts.length;i++){const x=a.wp[3*i],y=a.wp[3*i+1],z=a.wp[3*i+2];mx=Math.max(mx,b.f(e[0]*x+e[4]*y+e[8]*z+e[12],e[1]*x+e[5]*y+e[9]*z+e[13],e[2]*x+e[6]*y+e[10]*z+e[14]))}if(mx>.3)out.push('PARTHIT '+a.id+' in '+b.id+' '+mx.toFixed(1))}}
const wpts=[];S.filter(b=>b.o.geometry.type==='TubeGeometry').forEach(b=>{for(let i=0;i<b.wp.length;i+=9){const z=b.wp[i+2];if(z>-96&&z<96)wpts.push([b.wp[i],b.wp[i+1],z,b.o.name])}});out.push('wire points inside the slip width '+wpts.length);
const mov=S.filter(b=>b.w!=='fixed'),fix=S.filter(b=>b.w==='fixed');
for(t=+a0;t<Math.min(+a1,total()-.001);t+=.05){frames++;const p=pose();place(p);W.updateMatrixWorld(true);mov.forEach(upd);
 for(const a of mov)for(const b of S){if(a.w===b.w||a.c.distanceTo(b.c)>a.r+b.r)continue;test(a,a.wp,a.pts.length,b,a.id);if(b.w==='fixed')test(b,b.wp,b.pts.length,a,b.id)}
 for(const g of [...SS,...HS.flat(),...BS.flat()]){if(!g.visible)continue;const at=g.geo.attributes.position,n=at.count/2,nm=(g.k===BIG?'large ':'small ')+(SS.includes(g)?'moving slip':HS.flat().includes(g)?'waiting slip':'stored slip'),wp=new Float32Array(41*47*3),v=new THREE.Vector3();let q=0;
  for(let i=0;i<=40;i++){const f=i/40*(n-1),k=Math.min(n-2,Math.floor(f)),u=f-k;for(let z=0;z<=46;z++){const w=z/46,X=c=>at['get'+c](k)*(1-u)*(1-w)+at['get'+c](k+1)*u*(1-w)+at['get'+c](k+n)*(1-u)*w+at['get'+c](k+n+1)*u*w;v.set(X('X'),X('Y'),X('Z'));g.children[0].localToWorld(v);wp[q++]=v.x;wp[q++]=v.y;wp[q++]=v.z}}
  for(const b of S)test(g,wp,q/3,b,nm);if(frames%6===0)for(const [x,y,z,wn] of wpts)for(let i=0;i<q;i+=3){const d=Math.hypot(wp[i]-x,wp[i+1]-y,wp[i+2]-z);if(d<7)add(nm+' x wire '+wn,7-d)}}}
const e=document.createElement('pre');e.textContent='CLASH '+m0+' frames '+frames+' parts '+S.length+'\n'+Object.entries(bad).map(([k,b])=>k+'  n='+b.n+' depth='+b.max.toFixed(1)+' t='+b.t0.toFixed(1)+'..'+b.t1.toFixed(1)).join('\n')+'\n'+out.join('\n')+'\nENDCLASH';document.body.append(e)}
"""
s=s.replace('requestAnimationFrame(frame)','0');i=s.rindex('}}\n</script>');(HERE/'build').mkdir(exist_ok=True);(HERE/'build'/'collision.html').write_text(s[:i]+chk+s[i:],encoding='utf-8')
