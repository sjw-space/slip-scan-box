#pragma once
static const char page[]=R"HTML(<!doctype html>
<html lang="ko"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>스캐너 · 단일 촬영</title>
<style>
body{margin:0;background:#101917;color:#f2f7f4;font:16px/1.55 system-ui}
main{max-width:820px;margin:auto;padding:26px 5%}
header,section,nav{display:flex;align-items:center;justify-content:space-between;gap:12px;flex-wrap:wrap}
small,p{color:#acbdb6}small{letter-spacing:2px}h1{margin:4px 0;font-size:26px}
section{background:#1b2b27;border-radius:14px;padding:18px;margin:22px 0}
strong{font-size:26px;color:#8ae7be;font-variant-numeric:tabular-nums}
button,select,a{border:none;background:#30453e;color:white;border-radius:9px;padding:12px;font:inherit}
button{background:#90edc3;color:#10261e;flex:1;font-weight:bold;cursor:pointer}
button:disabled{opacity:.55}img{width:100%;border-radius:12px;display:block}a{text-decoration:none}
</style><main>
<header><div><small>OV5640 · QSXGA</small><h1>사진 한 장 촬영</h1></div>2560 × 1920</header>
<section><div>ESP32 칩 내부 온도<br><strong id="temp">—</strong></div><div>측정 최고값<br><strong id="peak">—</strong></div></section>
<p>카메라 모듈 온도는 측정되지 않습니다. 온도는 촬영 중 표시가 잠시 멈춥니다.</p>
<nav><select aria-label="JPEG 품질" id="quality"><option value="4">Q4 · 최고 화질</option><option value="8">Q8 · 고화질</option><option value="12">Q12 · 용량 절약</option></select>
<select id="skip" aria-label="준비 프레임"><option value="0">즉시 촬영</option><option selected value="1">준비 1장</option><option value="2">준비 2장</option><option value="4">준비 4장 · 기존</option></select>
<button id="shot">촬영하기</button><a hidden id="save">원본 저장</a></nav>
<p role="status" id="info">숫자가 작을수록 압축이 적습니다.</p>
<div id="times" style="white-space:pre-line;margin-bottom:16px"></div>
<img id="photo" hidden alt="">
</main><script>
const el=id=>document.getElementById(id);
let busy=false,url;
async function update(){
 if(busy)return;
 try{
  const r=await fetch('/temperature',{cache:'no-store'});
  const t=await r.json();
  for(const [id,v] of [['temp',t.chip],['peak',t.peak]])el(id).textContent=v.toFixed(1)+' °C';
 }catch{el('temp').textContent='연결 확인'}
}
update();setInterval(update,3000);
el('shot').onclick=async()=>{
 const q=el('quality').value;
 busy=el('shot').disabled=el('quality').disabled=true;
 el('save').hidden=true;
 el('photo').removeAttribute('src');
 el('info').textContent='노출을 조정하고 촬영하는 중…';
 try{
  el('times').textContent='';
  const start=performance.now();
  const r=await fetch('/capture?q='+q+'&skip='+el('skip').value,{method:'POST'});
  const headers=performance.now();
  if(!r.ok)throw Error(await r.text());
  const b=await r.blob();
  const done=performance.now();
  const t=JSON.parse(r.headers.get('X-Timing'));
  const frames=t.frames.slice(),last=frames.pop();
  el('times').textContent=[
   '초기화 '+t.init+' ms',
   '준비 프레임 '+(frames.length?frames.join(' + ')+' ms':'없음'),
   '최종 프레임 수신 '+last+' ms',
   '센서 조회 및 복사 '+t.copy+' ms · 절전 및 정리 '+t.stop+' ms',
   '노출 추정값 '+(t.exposure>0?t.exposure+' ms':'확인 불가')+' (수신 직후 센서 기준)',
   '본체 처리 '+r.headers.get('X-Time')+' ms · 응답 본문 수신 '+Math.round(done-headers)+' ms',
   '요청부터 수신 완료까지 '+Math.round(done-start)+' ms'
  ].join('\n');
  if(url)URL.revokeObjectURL(url);
  url=URL.createObjectURL(b);
  const img=el('photo');
  img.src=url;await img.decode();img.hidden=false;
  el('save').href=url;el('save').download='scan-'+Date.now()+'-Q'+q+'.jpg';el('save').hidden=false;
  el('info').textContent=img.naturalWidth+' × '+img.naturalHeight+' · '+(b.size/1024).toFixed(0)+' KiB · '+r.headers.get('X-Time')+' ms · Q'+q+(r.headers.get('X-Standby')==='ok'?'':' · 절전 전환 확인 필요');
 }catch(e){el('info').textContent='촬영 실패 · '+e.message}
 finally{busy=el('shot').disabled=el('quality').disabled=false;update()}
};
</script></html>)HTML";
