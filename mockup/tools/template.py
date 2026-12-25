# 폼보드 도안을 만든다. 실행하면 build/template.html 이 생기고, 크롬에서 열어 실제 크기(100%)로 PDF 저장한다.
from tmplib import *
import tmplib as T, json, re
from pathlib import Path
HERE=Path(__file__).resolve().parent
geo=json.loads((HERE/'geo.json').read_text());PLATE=[tuple(p) for p in geo['plate']];ARM=geo['arm']
OK,RED,GRY,BLU='#2f8f5b','#d8402a','#5d6f7a','#2447a8'
END,PT,FLOOR,TOP,GAP,OW,WALL,D,ZS=-229,224,231,371,15,107,93,50,2
PEG=-25.3;PHOTO=[-48,-134,-220];FZ=[-22,42]
PRONG=[(-12,-16),(12,-16),(12,30),(6,105),(6,175),(-6,175),(-6,105),(-12,30)]
A=rad(50);W=lambda u,v:(u*math.cos(A)-v*math.sin(A),u*math.sin(A)+v*math.cos(A))
def dim(x1,y1,x2,y2,t,off=3.2,size=3.3):                                   # dimension line with end ticks
    line(x1,y1,x2,y2,MUTE,.2);h=abs(y1-y2)<.01
    for x,y in((x1,y1),(x2,y2)): line(x-(0 if h else 1.2),y-(1.2 if h else 0),x+(0 if h else 1.2),y+(1.2 if h else 0),MUTE,.3)
    if h: text((x1+x2)/2,y1-1.2 if off>0 else y1+3.6,t,size,400,INK,'middle')
    else: text(x1-1.4 if off>0 else x1+3.8,(y1+y2)/2,t,size,400,INK,'middle',-90)
def cross(x,y,r=5): line(x-r,y,x+r,y,MUTE,.2);line(x,y-r,x,y+r,MUTE,.2)
def motorhole(cx,cy):                                                      # cy: body centre, shaft 8 mm above it, blue cap below
    a=math.asin(9/14.5);P=[(cx+14.5*math.sin(t),cy+14.5*math.cos(t)) for t in [a+(2*math.pi-2*a)*i/60 for i in range(61)]]
    poly([(cx-9,cy+18)]+[(cx+9,cy+18)]+P,CUT,.35,'#fff',True);cross(cx,cy-8,3);circ(cx,cy-8,2.5,MUTE,.25,'none','1 .8')
    for s in(-1,1): circ(cx+s*17.5,cy,1.6,MUTE,.3);line(cx+s*17.5-2.4,cy,cx+s*17.5+2.4,cy,MUTE,.2)
def plateXY(cx,cy,pos=0,k=1,q=0): return [(cx-k*r*math.sin(rad(a-pos+q)),cy-k*r*math.cos(rad(a-pos+q))) for r,a in PLATE]
def edge_r(a):                                                             # plate radius at angle a, straight edges
    a%=360;n=len(PLATE);S=sorted(PLATE,key=lambda p:p[1]);i=next((j for j,p in enumerate(S) if p[1]>a),0)
    (r0,a0),(r1,a1)=S[i-1],S[i];x=rad((a-a0)%360);w=rad((a1-a0)%360);return r0*r1*math.sin(w)/(r0*math.sin(x)+r1*math.sin(w-x))
def para(x,y,t,size=3.9,w=400,col=INK,maxw=172,gap=None): return T.para(x,y,re.sub(r'([\d%]) (mm|cm)',lambda m:m[1]+chr(160)+m[2],t),size,w,col,maxw,gap)
T.width=lambda s,size:1.05*sum(size*(.3 if c in ' \xa0' else .57 if ord(c)<128 else .9) for c in s)
def peg(cx,cy,a,k=1): c,q=math.cos(rad(a)),math.sin(rad(a));return [(cx-k*(r*q+t*c),cy-k*(r*c-t*q)) for r,t in((28,-5),(40,-5),(40,5),(28,5))]   # stop piece on the plate, 34 mm from the shaft
def foot(): T.scale()
def draw():
    # 1 ------------------------------------------------------------------ snail plate
    T.head(1,'달팽이 판 (실제 크기, 폼보드 5T 1장)','위(전표를 꽂는 쪽)에서 본 모습입니다. 모두 직선이라 자를 대고 자릅니다.')
    q=min(range(0,360,2),key=lambda q:max(p[0] for p in plateXY(0,0,0,1,q))-min(p[0] for p in plateXY(0,0,0,1,q)) + .3*(max(p[1] for p in plateXY(0,0,0,1,q))-min(p[1] for p in plateXY(0,0,0,1,q))))
    P=plateXY(0,0,0,1,q);xs=[p[0] for p in P];ys=[p[1] for p in P];wd,ht=max(xs)-min(xs),max(ys)-min(ys)
    cx,cy=105-(max(xs)+min(xs))/2,36-min(ys);print('plate on paper %.0f x %.0f mm, turned %d, from x %.0f to %.0f, y to %.0f'%(wd,ht,q,cx+min(xs),cx+max(xs),cy+max(ys)))
    poly(plateXY(cx,cy,0,1,q),CUT,.4,'#fff',True);circ(cx,cy,2.25);cross(cx,cy,8);circ(cx,cy,12,MUTE,.3,'none','1.5 1');text(cx,cy+17.5,'허브 붙이는 자리',3.4,400,MUTE,'middle')
    poly(peg(cx,cy,PEG+q),RED,.4,'none',True,'1.5 1');text(cx+9,cy-35,'걸림 조각 1 자리',3.4,700,RED);text(cx+9,cy-30.5,'(이 면에 붙임)',3.2,400,MUTE)
    for k,t in enumerate(['시작','1장','2장','3장','4장']):
        r=edge_r(60*k)-9;a=rad(60*k+q);x,y=cx-r*math.sin(a),cy-r*math.cos(a);text(x,y+1.5,t,4.6,700,OK,'middle')
        r1=edge_r(60*k);line(cx-(r1-3)*math.sin(a),cy-(r1-3)*math.cos(a),cx-r1*math.sin(a),cy-r1*math.cos(a),OK,.8)
    y=max(cy+max(ys)+12,234)
    y=para(12,y,'초록 글자는 그대로 옮겨 적으세요. 초록 눈금이 전표 칸 쪽(앞)을 향할 때가 그 단계입니다. "시작"이면 4장을 모두 받치고, "1장"이면 첫 장만 떨어집니다.',3.9)
    y=para(12,y+1.5,'구멍은 지름 4.5 mm로 조금 작게 뚫어 모터 축이 꽉 끼게 합니다. 3 mm까지 틀려도 되니 천천히 자르기만 하면 됩니다. 맞물리는 톱니는 없습니다. 걸림 조각은 빨간 점선에 맞춰 붙입니다. 판을 거꾸로 돌리면 모터판의 조각에 닿아 늘 같은 자리에서 멈춥니다.',3.9)
    print('page 1 text to',round(y));foot();T.page()
    # 2 ------------------------------------------------------------------ arm, hubs, motor board 1
    T.head(2,'사진 팔, 허브, 걸림 조각, 모터판 1 (실제 크기)','빨간 선을 따라 자릅니다. 점선은 자르지 말고, 붙이는 자리로 옮겨 그립니다.')
    for x,t,u in((28,'모터 쪽 팔','축 구멍 4.5 mm'),(66,'반대쪽 팔','구멍 없음')):
        cy=212;poly([(x+a,cy-b) for a,b in PRONG],CUT,.4,'#fff',True);cross(x,cy,4)
        if x==28: circ(x,cy,2.25);circ(x,cy,12-.4,MUTE,.3,'none','1.5 1')
        line(x-2.5,cy-35,x-2.5,cy-75,MUTE,.3,'1.5 1');line(x+2.5,cy-35,x+2.5,cy-75,MUTE,.3,'1.5 1');line(x-2.5,cy-35,x+2.5,cy-35,MUTE,.3,'1.5 1');line(x-2.5,cy-75,x+2.5,cy-75,MUTE,.3,'1.5 1')
        text(x,cy+22,t,4,700,INK,'middle');text(x,cy+27.4,u,3.4,400,MUTE,'middle')
    text(47,156,'가로대',3.4,400,MUTE,'middle');text(47,160.5,'자리',3.4,400,MUTE,'middle')
    rect(96,36,59,40,CUT,.4,'#fff');text(125.5,54,'가로대 1장',4,700,INK,'middle');text(125.5,59.5,'59 × 40 mm',3.4,400,MUTE,'middle')
    for i,t in enumerate(('허브 1','허브 2')): circ(172+0*i,48+30*i,12,CUT,.4,'#fff');circ(172,48+30*i,2.25);cross(172,48+30*i,4);text(188,49.4+30*i,t,3.7,700)
    text(156,97,'지름 24 mm, 구멍 4.5 mm',3.4,400,MUTE)
    for i in(0,1): rect(97+18*i,83,12,10,CUT,.4,'#fff');text(103+18*i,89.5,str(i+1),3.6,700,INK,'middle')
    text(97,81,'걸림 조각 2개 (10 × 12 mm)',3.4,700)
    x,y=104,112;rect(x,y,70,95,CUT,.4,'#fff');rect(x+30,y+10,10,12,RED,.4,'none','1.5 1');text(x+42,y+15,'걸림 조각 2',3.2,700,RED);text(x+42,y+19.4,'자리 (축 쪽 면)',3.1,400,MUTE);motorhole(x+35,y+58);line(x,y,x+70,y,BLU,1.1);text(x+35,y+5.6,'파란 변: 맨 뒤 칸막이에 붙임',3.4,700,BLU,'middle')
    text(x+35,y+29,'모터판 1 (1장)',4,700,INK,'middle');text(x+35,y+34.2,'70 × 95 mm',3.4,400,MUTE,'middle');text(x+35,y+41,'축이 이쪽',3.3,400,MUTE,'middle');text(x+35,y+84,'파란 뚜껑 자리',3.3,400,MUTE,'middle')
    for s in(0,1): line(x+(5 if s==0 else 65),y,x+(5 if s==0 else 65),y+70,MUTE,.3,'1.5 1')
    text(x+72,y+30,'점선: 버팀',3.2,400,MUTE);text(x+72,y+34.5,'붙이는 자리',3.2,400,MUTE)
    y=para(96,224,'허브 1은 달팽이 판 윗면에, 허브 2는 모터 쪽 팔의 바깥면(모터를 보는 면)에 구멍을 맞춰 붙입니다.',3.7,maxw=100)
    para(12,250,'모터 축에서 헛돌면 안 되는 곳은 이 두 구멍뿐입니다. 축을 끝까지 밀어 넣고 글루건으로 허브 둘레와 축 끝을 함께 채워 굳히세요. 순간접착제는 폼보드를 녹이니 쓰지 않습니다.',3.9)
    foot();T.page()
    # 3 ------------------------------------------------------------------ motor board 2, brace, how a motor sits in its board
    T.head(3,'모터판 2, 버팀 (실제 크기, 폼보드 5T)','')
    x,y=14,30;rect(x,y,90,160,CUT,.4,'#fff');motorhole(x+45,y+128);line(x,y,x+90,y,BLU,1.1);text(x+45,y+5.6,'파란 변: 촬영 판 뒷면에 붙임',3.4,700,BLU,'middle')
    text(x+45,y+40,'모터판 2 (1장)',4.4,700,INK,'middle');text(x+45,y+46,'90 × 160 mm',3.6,400,MUTE,'middle');text(x+45,y+107,'축이 이쪽',3.3,400,MUTE,'middle');text(x+45,y+154,'파란 뚜껑 자리',3.3,400,MUTE,'middle')
    dim(x+20,y,x+20,y+120,'120');line(x+20,y+120,x+45,y+120,MUTE,.2,'1 1')
    for a in(5,85): line(x+a,y,x+a,y+70,MUTE,.3,'1.5 1')
    x,y=122,30;poly([(x,y),(x+60,y),(x,y+70)],CUT,.4,'#fff',True);text(x+7,y+18,'버팀',4.2,700);text(x+7,y+24,'4장',3.6,400,MUTE);dim(x,y+74,x+60,y+74,'60',-1);dim(x+66,y,x+66,y+70,'70',-1)
    y=para(116,116,'버팀은 모터판 1과 2에 2장씩, 모터 몸통이 있는 면에 붙입니다. 모터판이 흔들리지 않게 잡아 줍니다.',3.7,maxw=78)
    # section through motor, board, hub and plate
    text(116,142,'모터를 끼우는 방법 (옆에서 본 단면)',4.2,700)
    ox,oy=158,176;B=lambda x0,x1,y0,y1,f,c='#555':rect(ox+x0,oy+y0,x1-x0,y1-y0,c,.3,f)
    B(-5,0,-28,-6.6,'#fff');B(-5,0,26,44,'#fff');B(-19,0,-6,22,'#aab4ba');B(0,.9,-9.5,25.5,'#6d7880');B(-18,-1.5,22,25,'#2f6fde');B(0,1.5,-4.5,4.5,'#6d7880');B(2,7,-12,12,'#f6c9c2',RED);B(7,12,-26,34,'#d5eadd',OK);B(0,10,-2.5,2.5,'#444')
    for px,py,tx,ty,t,rt in((-14,8,132,184,'모터 몸통',0),(-3,-20,132,158,'모터판',0),(-10,24,132,204,'파란 뚜껑, 전선',0),(9.5,-20,175,156,'달팽이 판 또는 팔',1),(4.5,-9,175,167,'허브',1),(8,0,175,177.2,'모터 축',1),(.5,18,175,196,'모터 귀',1)):
        line(ox+px,oy+py,tx-1 if rt else tx+1,ty-1.2,MUTE,.2);text(tx,ty,t,3.4,400,INK,'start' if rt else 'end')
    text(175,200.6,'(모터판 겉면에 걸침)',3,400,MUTE)
    y=para(12,234,'모터는 축 쪽에서 밀어 넣어 양쪽 귀가 모터판 겉면에 걸리게 합니다. 귀를 글루건이나 짧은 나사로 고정합니다. 허브와 모터 앞면 사이는 2 mm쯤 띄웁니다.',3.9)
    y=para(12,y+2,'모터 두 개 모두 축이 "파란 변"에 가까운 쪽입니다. 반대로 끼우면 높이가 16 mm 틀어지니 꼭 확인하세요.',3.9,700)
    print('page 3 text to',round(y));foot();T.page()
    # 4 ------------------------------------------------------------------ pieces cut with a ruler, 1:3
    T.head(4,'자로 재서 자를 조각 (3분의 1 크기 그림)','이 쪽은 실제 크기가 아닙니다. 적힌 숫자(mm)대로 자로 재서 자르세요.')
    k=1/3;ox,oy=30+OW*k,40+PT*k;v=lambda z,u:(ox+z*k,oy-u*k)
    def R(z0,z1,u0,u1,c=CUT,f='#fff',w=.4,d=''): (a,b),(e,g)=v(z0,u1),v(z1,u0);rect(a,b,e-a,g-b,c,w,f,d)
    text(12,33,'촬영 판 (앞면)',4.4,700)
    R(-OW,OW,60,PT);P=[(-OW,60),(OW,60),(OW,END)]
    for z in reversed(FZ): P+=[(z+5.5,END),(z+5.5,END+191),(z-5.5,END+191),(z-5.5,END)]
    poly([v(*p) for p in P+[(-OW,END)]],CUT,.4,'#fff',True)
    R(WALL,OW,END,104,SL,'#fbe3cf',.2);R(-OW,-WALL,END,104,SL,'#fbe3cf',.2);x,y=v(100,-60);text(x+1.2,y,'옆줄 (기준 벽)',3,700,'#b85f10','middle',-90);x,y=v(-100,-60);text(x+1.2,y,'옆줄',3,700,'#b85f10','middle',-90)
    R(-36.5,-31.5,-186,-96,BLU,'none',.4,'1.5 1');R(7.5,12.5,-215,-45,BLU,'none',.4,'1.5 1');R(-OW,OW,40,80,BLU,'none',.4,'1.5 1')
    for i,u in enumerate(PHOTO): a,b=v(-WALL,u),v(WALL,u);line(*a,*b,OK,.35,'2 1');text(b[0]-1,b[1]-1.2,f'{i+1}번',3,700,OK,'end')
    x,y=v(0,150);text(x,y,'위 조각',3.8,700,INK,'middle');x,y=v(0,0);text(x,y+1,'아래 조각',3.8,700,INK,'middle')
    a,b=v(-OW,PT),v(-OW,60);dim(a[0]-4,a[1],a[0]-4,b[1],'164');c=v(-OW,END);dim(c[0]-4,b[1],c[0]-4,c[1],'289');d=v(OW,PT);dim(a[0],a[1]-2.4,d[0],a[1]-2.4,'214')
    c=v(OW,END+191);e=v(OW,END);dim(e[0]+4,c[1],e[0]+4,e[1],'틈 191',-1)
    yb=e[1]+5
    for z0,z1,t in((-OW,FZ[0]-5.5,'79.5'),(FZ[0]-5.5,FZ[0]+5.5,'11'),(FZ[0]+5.5,FZ[1]-5.5,'53'),(FZ[1]-5.5,FZ[1]+5.5,'11'),(FZ[1]+5.5,OW,'52.5' if False else '59.5')): dim(v(z0,0)[0],yb,v(z1,0)[0],yb,t,-1,2.9)
    y=e[1]+17;y=para(12,y,'파란 점선은 뒷면에 붙이는 것: 위는 이음띠, 왼쪽은 모터판 2, 가운데는 세워 붙이는 보강대입니다.',3.5,400,BLU,maxw=88);y=para(12,y+.6,'초록 점선은 사진 찍을 때 전표 아래 끝이 멈추는 높이입니다. 연필로 옅게 그어 두세요. 판 아래 끝에서 9, 95, 181 mm입니다.',3.5,400,OK,maxw=88)
    y=para(12,y+.6,'모터판 2 자리: 왼쪽 끝에서 71 mm, 아래 끝에서 43~133 mm.',3.5,700,BLU,maxw=88);y=para(12,y+.6,'보강대 자리: 왼쪽 끝에서 115 mm, 아래 끝에서 14 mm.',3.5,700,BLU,maxw=88);y=para(12,y+.6,'두 틈의 위쪽 끝은 팔이 매번 닿는 기준점입니다. 찌그러지지 않게 테이프를 한 겹 감으세요.',3.5,700,RED,maxw=80);print('page 4 left text to',round(y))
    # right column: side plate, guide plate, stand
    x,y=110,38;text(x,33,'옆판 2장 (270 × 67)',4.4,700);P=[(0,0),(270,0),(270,67),(134,67),(134,46),(119,46),(119,67),(0,67)];poly([(x+a*k,y+b*k) for a,b in P],CUT,.4,'#fff',True)
    dim(x,y+67*k+4,x+119*k,y+67*k+4,'119',-1);dim(x+119*k,y+67*k+4,x+134*k,y+67*k+4,'15',-1);dim(x+134*k,y+67*k+4,x+270*k,y+67*k+4,'136',-1);text(x+126.5*k,y+13,'홈 깊이 21',3,400,MUTE,'middle');text(x+2,y+6,'아래(촬영 판) 쪽',3,400,MUTE);text(x+88,y+6,'위 쪽',3,400,MUTE,'end')
    y=80;text(x,y,'안내판 1장',4.4,700);rect(x,y+4,214*k,130*k,CUT,.4,'#fff');text(x+107*k,y+27,'214 × 130',3.6,400,INK,'middle')
    y=140;text(x,y,'시험 받침대: 세모 2장',4.4,700);x=99;lx,ly=291*k,347*k;poly([(x,y+4+ly),(x+lx,y+4+ly),(x+lx,y+4)],CUT,.4,'#fff',True);dim(x,y+8.5+ly,x+lx,y+8.5+ly,'291',-1);dim(x+lx+3,y+4,x+lx+3,y+4+ly,'347',-1);text(x+30,y+ly-2,'빗면 위에 촬영 판을 얹으면 50°',3.2,400,MUTE)
    text(x,y+ly+21,'받침대는 시험용입니다. 상자를 만들 때는 상자 벽에 붙입니다.',3.2,400,MUTE,)
    T.page()
    # 5 ------------------------------------------------------------------ cutting plan
    T.head(5,'A3 폼보드 6장에 배치하기','A3(297 × 420 mm) 5T 기준입니다. 서로 붙은 조각은 한 번만 자르면 됩니다. 연습용으로 1장 더 있으면 좋습니다.')
    SH=layout();check_layout(SH);k=.2;fills={'칸막이':'#e9eef1','촬영 판':'#d9e6f7','받침':'#f0ece2'}
    for i,(name,ps) in enumerate(SH):
        px,py=12+(i%3)*64,36+(i//3)*105;text(px,py-2,f'{i+1}번 판',4,700);rect(px,py,297*k,420*k,'#888',.3,'#fff')
        for p in ps:
            n,Q=p[0],p[1];poly([(px+a*k,py+b*k) for a,b in Q],CUT,.25,'#f3f3f3',True)
            cxx=px+(min(a for a,b in Q)+max(a for a,b in Q))/2*k;cyy=py+(min(b for a,b in Q)+max(b for a,b in Q))/2*k;ww=(max(a for a,b in Q)-min(a for a,b in Q))*k;hh=(max(b for a,b in Q)-min(b for a,b in Q))*k
            if len(p)>2: cxx,cyy=px+p[2][0]*k,py+p[2][1]*k
            if min(ww,hh)<2.3: continue
            sz=2.7;ls=n.split('/')
            if width(max(ls,key=len),sz)>ww-.6 and hh>ww: text(cxx+.9,cyy,n.replace('/',' '),min(sz,max(2,ww*.8)),400,INK,'middle',-90)
            else:
                for j,l in enumerate(ls): text(cxx,cyy+.9+(j-(len(ls)-1)/2)*3.2,l,min(sz,max(1.9,(ww-.4)/max(width(l,1),.1))),400,INK,'middle')
    y=252;text(12,y,'가는 조각',4.2,700);y=para(12,y+6,'1번 판의 가는 줄은 왼쪽부터 옆줄 2개(14 × 333), 사이띠 8개(14 × 140)입니다. 2번 판 오른쪽 끝은 덮개 2개(19 × 160), 3번 판 오른쪽 끝은 보강대(20 × 170)입니다. 6번 판 허브 옆의 작은 네모 2개는 걸림 조각(10 × 12)입니다.',3.7,maxw=178)
    y=para(12,y+1.5,'60 × 90 cm 큰 판을 사면 2장으로 됩니다. 1~4번, 5~6번 배치를 나란히 놓고 자르면 됩니다.',3.7,maxw=178);print('page 5 text to',round(y))
    T.page()
    # 6 ------------------------------------------------------------------ assembled
    assembled();T.page()
    # 7 ------------------------------------------------------------------ list and steps
    T.head(7,'조립과 시험 순서','')
    y=30;L=[('칸막이','214 × 140','8장','사이띠','14 × 140','8개'),('촬영 판 위, 아래','214 × 164, 214 × 289','1장씩','옆줄','14 × 333','2개'),('이음띠','214 × 40','1장','보강대','20 × 170','1장'),('덮개','19 × 160','2장','안내판','214 × 130','1장'),('옆판','270 × 67','2장','세모','291 × 347','2장'),('발','60 × 420','2장','가로판','204 × 85','1장')]
    for r in L:
        for x,t,wt in zip((13,45,89,108,130,170),r,(700,400,400,700,400,400)): text(x,y,t,3.6,wt)
        line(12,y+1.9,198,y+1.9,'#ccc',.2);y+=5.9
    text(13,y,'달팽이 판 1, 팔 2, 가로대 1, 허브 2, 걸림 조각 2, 모터판 1과 2, 버팀 4장은 1~3쪽의 실제 크기 도안을 씁니다.',3.5,400,MUTE)
    def st(y,items):
        for q in items:
            if q.split(' ')[0][-1:]==')': y=para(14,y,q,3.9,maxw=174)+1.1
            else: y=para(12,y+2.6,q,4.7,700)+.8
        return y
    y=para(12,y+7,'그 밖에 모터 세트 2개, 5V 어댑터, 글루건, 칼, 자, 책이 필요합니다. h2, p1 같은 영문은 8쪽 시험 프로그램의 명령입니다.',3.7)
    y=st(y+1,['먼저 미끄럼 시험부터 (모터 없이)',
     '1) 촬영 판 두 조각을 맞대고 뒷면에 이음띠와 보강대를 붙입니다. 앞면 양쪽에 옆줄을 붙입니다.',
     '2) 세모 2장 사이에 가로판을 세우고, 바깥쪽 아래에 발을 붙입니다. 발은 앞을 세모 끝에 맞추고 뒤로 13 cm 나오게 합니다. 판을 빗면에 얹어 붙이되, 판 위쪽 끝이 세모보다 1 cm 더 나오게 합니다. 달팽이 판이 지나는 자리입니다.',
     '3) 양쪽 발 밑에 책을 10 cm 넘게 쌓고 가운데는 비웁니다. 가운데로 전표가 나오고, 나중에 팔도 지나갑니다.',
     '4) 전표 아래 끝을 판 위쪽 끝에 대고 놓습니다. 1번 초록 선에 자를 대고 받습니다(약 27 cm). 큰 전표와 작은 전표를 10번씩 해서 모서리가 접히지 않으면 통과입니다. 자주 접히면 나머지 조각을 만들기 전에 받는 방법부터 바꿔야 합니다.',
     '사진 팔',
     '5) 팔 두 갈래를 가로대로 잇고 허브 2를 붙입니다. 모터판 2에 모터와 버팀을 달아 판 뒷면에 붙입니다. 모터 축이 틈 쪽을 봅니다. 팔을 축에 끼웠을 때 팔이 두 틈의 가운데로 지나가야 합니다. 두 틈의 위쪽 끝에는 테이프를 감습니다.',
     '6) 2+ 로 팔이 위로 가는지 보고(반대면 r2), h2 로 기준을 잡습니다. p1, p2, p3 이 초록 선과 다르면 2+1, 2-1 로 1°씩 옮긴 뒤 s1, s2, s3 으로 저장합니다. 전표를 떨어뜨리고 버튼을 누르는 것을 20번 되풀이합니다. 매번 같은 선에 멈추고, 팔이 숨으면 바로 미끄러져야 합니다.',
     '전표 칸과 달팽이 판',
     '7) 칸막이 1장, 2장, 2장, 2장, 1장 순서로 쌓고 그 사이 양쪽 끝에 사이띠를 넣어 붙입니다. 칸은 4개, 두께는 약 6 cm가 됩니다.',
     '8) 모터판 1과 버팀을 맨 뒤 칸막이의 뒷면에 붙입니다. 칸막이 아래 끝에서 6 mm 위, 기준 벽 쪽 끝에서 70 mm 자리입니다. 모터 축은 아래를 봅니다. 걸림 조각 2는 모터판의 축 쪽 면에 붙입니다.',
     '9) 걸림 조각 1을 붙인 달팽이 판을 축에 끼웁니다. 칸막이와 1~2 mm 떨어져 닿지 않고, 거꾸로 돌리면 두 걸림 조각이 닿아야 합니다.',
     '10) 옆판 2장으로 촬영 판과 칸막이 묶음을 잇습니다. 둘 사이는 7 mm 띄우고, 옆판의 홈이 그 틈에 아래로 오게 합니다. 안내판은 아래 끝을 옆줄에, 위 끝을 맨 앞 칸막이에 대고 붙입니다. 덮개는 옆줄 위에 붙입니다.',
     '11) 1+ 로 도는 방향을 보고(반대면 r1) h1 을 칩니다. "시작"이 앞을 안 보면 1+2, 1-2 로 맞추고 s0 으로 저장합니다. 전표 4장을 기준 벽에 붙여 꽂고 n 을 칠 때마다 한 장씩 떨어지면 성공입니다. 큰 것만, 작은 것만, 섞어서 5번씩 합니다.','12) h2 와 h1 을 하고 전표를 꽂은 뒤 g 를 치면 4장을 처음부터 끝까지 처리합니다.'])
    print('page 7 text to',round(y));T.page()
    wiring();T.page()
    finalwiring();T.page()
    H='<!DOCTYPE html><html lang="ko"><meta charset="utf-8"><title>전표 박스 모터 2개 폼보드 도안</title><style>@page{size:210mm 297mm;margin:0}body{margin:0}svg{display:block;width:210mm;height:297mm;break-after:page}svg:last-child{break-after:auto}text{font-family:"Malgun Gothic",sans-serif}</style>'+''.join(f'<svg viewBox="0 0 210 297">{p}</svg>' for p in T.pages)
    (HERE/'build').mkdir(exist_ok=True);(HERE/'build'/'template.html').write_text(H,encoding='utf-8')
def wiring():
    T.head(8,'배선과 시험 프로그램','시험할 때의 연결입니다. 카메라 보드는 PC에서, 모터는 어댑터에서 전기를 받습니다.')
    def bx(x,y,w,h,t,s='',f='#fff',c=INK):
        rect(x,y,w,h,c,.45,f);text(x+w/2,y+h/2+(1.4 if not s else -.6),t,3.9,700,INK,'middle')
        if s: text(x+w/2,y+h/2+4.4,s,3.1,400,MUTE,'middle')
    V5,GN,SI='#d8402a','#222','#2447a8'
    bx(14,34,38,16,'5V 3A 어댑터','','#fbe9e6');bx(66,33,34,8,'5V 커넥터','','#fbe9e6');bx(66,43,34,8,'GND 커넥터','','#e4e4e4');bx(14,88,38,16,'PC','USB 케이블','#eef2fa')
    bx(66,72,42,48,'카메라 보드','','#e6f0ea');bx(140,34,56,20,'모터 드라이버 1','ULN2003');bx(140,66,56,20,'모터 드라이버 2','ULN2003');bx(140,98,56,14,'시작 버튼','');
    line(52,37,66,37,V5,.8);line(52,47,66,47,GN,.8);line(100,37,140,37,V5,.8);line(100,47,140,47,GN,.8)
    poly([(118,37),(118,70),(140,70)],V5,.8);poly([(122,47),(122,78),(140,78)],GN,.8);circ(118,37,.8,V5,.3,V5);circ(122,47,.8,GN,.3,GN)
    poly([(81,51),(81,72)],GN,.8);text(83,62,'GND만 연결',3.3,700,GN);line(52,96,66,96,MUTE,1.1)
    for y0,y1,x,t in((82,51.5,130,'42, 41, 40, 39'),(88,82,134,'47, 21, 14, 1')): poly([(108,y0),(x,y0),(x,y1),(140,y1)],SI,.8)
    text(142,58.6,'IN1~IN4 = 42, 41, 40, 39번 핀',3.4,700,SI);text(142,90.6,'IN1~IN4 = 47, 21, 14, 1번 핀',3.4,700,SI);poly([(108,104),(140,104)],SI,.8);text(142,116.6,'한쪽 38번 핀, 다른 쪽 GND',3.4,700,SI)
    line(14,126,22,126,V5,.8);text(24,127.2,'5V',3.4);line(34,126,42,126,GN,.8);text(44,127.2,'GND',3.4);line(58,126,66,126,SI,.8);text(68,127.2,'신호선',3.4)
    y=para(12,135,'보드의 5V 핀에는 아무것도 연결하지 마세요. PC와 어댑터의 5V가 부딪힙니다. GND는 꼭 이어야 모터가 돕니다.',3.8,700)
    y=para(12,y+.8,'8구 커넥터는 레버를 올리고 전선을 끝까지 넣은 뒤 내립니다. 하나는 5V만, 하나는 GND만 꽂습니다. 시험 때는 브레드보드의 + 줄과 − 줄로 대신해도 됩니다. 완성한 상자는 9쪽처럼 연결합니다.',3.8)
    text(12,y+4,'프로그램 넣기',4.7,700);y+=10.4
    for q in ['1) VS Code에서 motor-test 폴더를 따로 열고 아래쪽 화살표(Upload)를 누릅니다.','2) 플러그 모양(Serial Monitor)을 누르고, 명령을 친 뒤 Enter를 누릅니다. ? 를 치면 명령 목록이 나옵니다.','3) 이 프로그램을 넣으면 보드의 카메라 프로그램이 지워집니다. 시험이 끝나면 원래 폴더를 열고 otg 환경으로 Upload 하면 돌아옵니다.']: y=para(14,y,q,3.8,maxw=174)+.8
    text(12,y+3.4,'시험 명령',4.7,700);y+=10
    for a,b in (('1+  2+','도는 방향 확인. 판은 위에서 볼 때 시계 방향, 팔은 위로 가야 합니다. 반대면 r1, r2'),('h2  h1','기준 잡기. 걸림턱에 닿아 "딱딱" 소리가 나도 정상입니다'),('p1  p2  p3  p0','팔을 사진 높이 세 곳, 숨는 자리로'),('2+1  2-1','팔을 1°씩 위, 아래로 (약 2~3 mm). 판은 1+1, 1-1'),('s1  s2  s3  s0','지금 자리를 사진 높이 1, 2, 3, 달팽이 판의 "시작"으로 저장'),('a 또는 버튼','팔 위의 전표 한 장 처리: 기준 잡기, 세 높이, 보관'),('n','달팽이 판을 한 칸 돌려 한 장 내리기'),('g','4장 전부'),('t1  t2','판 5바퀴, 팔 20번 되풀이. 끝난 뒤 표시와 맞는지 봅니다'),('x','움직이는 중에 멈추기 (버튼도 같음)')):
        text(14,y,a,3.7,700,BLU);text(50,y,b,3.6);line(12,y+1.9,198,y+1.9,'#ccc',.2);y+=6.1
    print('page 8 text to',round(y))
def finalwiring():
    T.head(9,'완성한 상자의 배선','어댑터 하나로 보드, 모터, 조명을 모두 켭니다. 시험 때(8쪽)와 달리 PC USB는 빼 둡니다.')
    V5,GN,SI='#d8402a','#222','#2447a8'
    def bx(x,y,w,h,t,s='',f='#fff'):
        rect(x,y,w,h,INK,.45,f);text(x+w/2,y+h/2+(1.4 if not s else -.6),t,3.9,700,INK,'middle')
        if s: text(x+w/2,y+h/2+4.4,s,3.1,400,MUTE,'middle')
    # power: adapter, jack terminal, two 8-way connectors with every hole named
    bx(22,30,40,14,'DC 단자','나사 +, −');bx(80,30,42,14,'5V 3A 어댑터','','#fbe9e6');line(62,37,80,37,INK,1.4)
    x0,cw=22,21.5
    def conn(y,name,f,c,cells):
        text(x0+8*cw,y-2.2,name,4.2,700,c,'end');rect(x0,y,8*cw,11,INK,.45,f)
        for i,(a,b) in enumerate(cells):
            X=x0+cw*(i+.5);u=a!='비움';circ(X,y+5.5,2.6,INK,.35,c if u else '#fff')
            if i: line(x0+cw*i,y,x0+cw*i,y+11,'#999',.2)
            if u and i: line(X,y+5.5,X,y+15.5,c,.8)
            text(X,y+19.6,a,3.2,700 if u else 400,INK if u else MUTE,'middle');text(X,y+23.6,b,2.9,400,MUTE,'middle')
    A,B='전선 60 cm','점퍼선 1개'
    conn(56,'5V 커넥터','#fbe9e6',V5,[('DC 단자 +',A),('드라이버 1 +',B),('드라이버 2 +',B),('보드 5V 핀',A),('모듈 전원 +','전선 35 cm'),('비움',''),('비움',''),('비움','')])
    conn(94,'GND 커넥터','#e4e4e4',GN,[('DC 단자 −',A),('드라이버 1 −',B),('드라이버 2 −',B),('보드 GND',A),('모듈 전원 −','전선 35 cm'),('모듈 신호 GND',B),('버튼 한쪽','점퍼선 2개'),('비움','')])
    X=x0+cw/2;line(X,44,X,61.5,V5,.8);poly([(27,44),(27,49),(16,49),(16,99.5),(X,99.5)],GN,.8);text(X+2,52,'+',4.5,700,V5);text(20,47.6,'−',4.5,700,GN)
    # lamp switch module and strip
    text(12,131,'조명 스위치 모듈과 LED 띠',4.7,700);text(76,131,'자리는 실물과 다를 수 있으니 모듈에 인쇄된 글자를 보고 맞춥니다.',3.4,400,MUTE)
    rect(66,146,56,36,INK,.45,'#e6f0ea');text(94,169.5,'D4184 모듈',3.9,700,INK,'middle')
    for x,y,t,a in((66,161,'전원 +','start'),(66,175,'전원 −','start'),(122,161,'출력 +','end'),(122,175,'출력 −','end')): rect(x-3,y-3,6,6,INK,.35,'#cfd6da');text(x+(5 if a=='start' else -5),y+1.3,t,3.4,700,INK,a)
    for x,t in((84,'신호'),(104,'GND')): circ(x,148.6,1.2,INK,.35,'#cfd6da');text(x,153.8,t,3.4,700,INK,'middle')
    line(84,147.4,84,140,SI,.8);line(104,147.4,104,140,GN,.8);text(85,138.4,'보드 2번 핀',3.4,700,SI,'end');text(103,138.4,'GND 커넥터',3.4,700,GN)
    line(40,161,63,161,V5,.8);text(38.5,162.2,'5V 커넥터',3.4,700,V5,'end');line(40,175,63,175,GN,.8);text(38.5,176.2,'GND 커넥터',3.4,700,GN,'end')
    poly([(150,178),(150,144),(191,144),(191,178)],INK,4.4);poly([(150,177.6),(150,144),(191,144),(191,177.6)],'#fff3c4',3.6)
    poly([(125,161),(138,161),(138,183),(149,183),(149,178)],V5,.8);poly([(125,175),(133,175),(133,187),(151.4,187),(151.4,178)],GN,.8)
    text(170.5,150,'24 cm (전표 칸 쪽)',3.4,700,INK,'middle');text(154,166,'30 cm',3.4,700);text(187,166,'30 cm',3.4,700,INK,'end');text(170.5,159,'LED 띠 1 m',3.6,700,INK,'middle');text(170.5,175,'빛은 전표 쪽으로',3.2,400,MUTE,'middle')
    y=195
    for q in ['1) 신호 구멍 2개에 2핀 헤더를 납땜합니다. 그 위에 점퍼선을 꽂습니다.','2) 띠는 터치 센서와 띠 사이의 전선을 잘라 피복을 벗깁니다. 띠의 5V+ 쪽은 출력 +, − 쪽은 출력 −에 연결합니다.','3) 띠의 − 선을 GND 커넥터에 꽂으면 조명이 꺼지지 않습니다. 반드시 모듈의 출력 − 에 연결합니다.']: y=para(14,y,q,3.7,maxw=178)+.5
    text(12,y+3.4,'신호선 (점퍼선)',4.7,700);y+=9.6
    for a,b,c in (('드라이버 1  IN1~IN4','42, 41, 40, 39번 핀','30 cm 점퍼선 2개씩 이음'),('드라이버 2  IN1~IN4','47, 21, 14, 1번 핀','30 cm 점퍼선 2개씩 이음'),('스위치 모듈 신호','2번 핀','30 cm 점퍼선 2개 이음'),('시작 버튼 다른 쪽','38번 핀','30 cm 점퍼선 1개')):
        text(14,y,a,3.7,700,BLU);text(70,y,b,3.7);text(124,y,c,3.7);line(12,y+1.9,198,y+1.9,'#ccc',.2);y+=6.1
    text(12,y+2.8,'꼭 지킬 것',4.7,700);y+=9
    for q in ['1) 드라이버는 모터 바로 옆 벽에 붙입니다. 모터선이 약 24 cm뿐입니다.','2) 5V와 GND를 한 커넥터에 섞지 않습니다. 어댑터를 꽂기 전에 두 커넥터를 한 번 더 봅니다.','3) 프로그램을 다시 넣을 때는 어댑터를 뽑고 5V 커넥터에서 보드 선을 뺀 다음 USB를 꽂습니다.','4) "전선"은 22 AWG 빨강·검정입니다. 보드 핀 쪽 끝은 점퍼선의 암(구멍) 쪽을 짧게 잘라 납땜해서 꽂습니다.']: y=para(14,y,q,3.7,maxw=178)+.5
    print('page 9 text to',round(y))
def layout():
    r=lambda n,x,y,w,h:(n,[(x,y),(x+w,y),(x+w,y+h),(x,y+h)])
    div=lambda i,n:r(f'칸막이/214 × 140',0,140*i,214,140)
    S1=[div(i,0) for i in range(3)]+[r('옆줄',214+14*i,0,14,333) for i in range(2)]+[r('사이띠',242+14*c,140*j,14,140) for c in range(3) for j in range(3)][:8]
    S2=[div(i,0) for i in range(3)]+[r('발/60 × 420',214,0,60,420)]+[r('덮개',274,160*i,19,160) for i in range(2)]
    S3=[div(i,0) for i in range(2)]+[r('안내판/214 × 130',0,280,214,130),r('발/60 × 420',214,0,60,420),r('보강대',274,0,20,170)]
    x0=lambda z:z+OW
    low=[(0,0),(214,0),(214,289)]
    for z in reversed(FZ): low+=[(x0(z+5.5),289),(x0(z+5.5),98),(x0(z-5.5),98),(x0(z-5.5),289)]
    S4=[('촬영 판 아래/214 × 289',low+[(0,289)],(107,50)),r('이음띠 214 × 40',0,289,214,40),r('가로판 204 × 85',0,329,204,85)]
    side=lambda x,y,v:[(x+a,y+b) if not v else (x+b,y+a) for a,b in [(0,0),(270,0),(270,67),(134,67),(134,46),(119,46),(119,67),(0,67)]]
    S4+=[('옆판 270 × 67',side(214,0,True)),r('모터판/1',214,270,70,95)]
    S5=[('세모',[(0,347),(291,347),(291,0)],(200,250)),('세모',[(0,347),(291,0),(0,0)],(95,100)),('옆판 270 × 67',side(0,347,False))]
    P=[(-r_*math.sin(rad(a)),-r_*math.cos(rad(a))) for r_,a in PLATE];best=None
    for q in range(0,360,2):
        c,s=math.cos(rad(q)),math.sin(rad(q));Q=[(x*c-y*s,x*s+y*c) for x,y in P];w=max(p[0] for p in Q)-min(p[0] for p in Q);h=max(p[1] for p in Q)-min(p[1] for p in Q)
        if h<=191 and (best is None or w<best[0]): best=(w,Q,q,h)
    print('plate in the layout %.0f x %.0f'%(best[0],best[3]));Q=best[1];mx,my=min(p[0] for p in Q),min(p[1] for p in Q);w=best[0]
    S6=[r('촬영 판 위/214 × 164',0,0,214,164),('달팽이 판',[(x-mx,y-my+165) for x,y in Q])]
    for i in range(2): S6.append(('팔',[(w+13+25*i+a,165+16+b) for a,b in PRONG]))
    S6.append(r('모터판 2/90 × 160',0,0,90,160));S6[-1]=('모터판 2',[(a,b) for a,b in [(w+51,165),(w+141,165),(w+141,325),(w+51,325)]])
    for i in range(2): S6+=[('버팀',[(215,70*i),(275,70*i),(215,70*i+70)],(234,70*i+24)),('버팀',[(275,70*i),(275,70*i+70),(215,70*i+70)],(257,70*i+50))]
    S6+=[r('걸림',150+20*i,370,12,10) for i in(0,1)]
    S6+=[r('가로대',0,360,59,40)]+[('허브',[(80+30*i+12*math.cos(t/24*2*math.pi),380+12*math.sin(t/24*2*math.pi)) for t in range(24)]) for i in range(2)]
    return [('S%d'%(i+1),s) for i,s in enumerate((S1,S2,S3,S4,S5,S6))]
def check_layout(SH):
    def ins(p,P):
        c=False
        for (x1,y1),(x2,y2) in zip(P,P[1:]+P[:1]):
            if (y1>p[1])!=(y2>p[1]) and p[0]<(x2-x1)*(p[1]-y1)/(y2-y1)+x1: c=not c
        return c
    from collections import Counter
    n=Counter()
    for name,ps in SH:
        for p in ps:
            Q=p[1];n[p[0].split('/')[0].split(' 2')[0]]+=1
            if min(a for a,b in Q)<-.01 or min(b for a,b in Q)<-.01 or max(a for a,b in Q)>297.01 or max(b for a,b in Q)>420.01: print('OUTSIDE',name,p[0],[round(f(c[i] for c in Q)) for i in(0,1) for f in(min,max)])
        bad=set()
        for X in range(0,297,2):
            for Y in range(0,420,2):
                h=[i for i,p in enumerate(ps) if ins((X+.7,Y+.9),p[1])]
                if len(h)>1: bad.add(tuple(ps[i][0] for i in h))
        print(name,'overlap',bad or 'none','used %.0f %%'%(100*sum(abs(sum(a[0]*b[1]-b[0]*a[1] for a,b in zip(p[1],p[1][1:]+p[1][:1])))/2 for p in ps)/297/420))
    print(dict(n))
def assembled():
    T.head(6,'조립한 모습','이 쪽은 실제 크기가 아닙니다. 자세한 움직임은 3D 목업에서 볼 수 있습니다.')
    k=.25;ox,oy=112,135;p=lambda u,v:(ox+k*W(u,v)[0],oy-k*W(u,v)[1]);w=lambda x,y:(ox+k*x,oy-k*y)
    def S(P,c,f,lw=.35,d=''): poly([p(*a) for a in P],c,lw,f,True,d)
    def box(u0,u1,v0,v1,c='#555',f='#fff',lw=.3): S([(u0,v0),(u1,v0),(u1,v1),(u0,v1)],c,f,lw)
    text(12,33,'옆에서 본 모습',4.6,700)
    bx,by=W(-239,-5);tx,ty=W(214,-5);bot=by;a,b=w(bx-85,bot),w(bx+175,bot);
    q=w(-150,bot);rect(q[0],q[1],420*k,100*k,'#bbb',.3,'#f5f5f5')
    text(w(190,0)[0],w(0,bot-55)[1],'책 (양쪽 발 밑에만)',3.4,400,MUTE,'middle')
    t0=w(-300,bot-100);line(t0[0],t0[1],w(330,0)[0],t0[1],MUTE,.4)
    poly([w(bx,by),w(tx,by),w(tx,ty)],'#8a7a50',.35,'#f6f1e2',True);q=w(-150,bot+60);rect(q[0],q[1],420*k,60*k,'#8a7a50',.35,'#ece4cc')
    box(END,PT,-5,0,'#333','#c9d0d6')
    for i in range(5): box(FLOOR,TOP,GAP*i-5 if i else 0,GAP*i+5 if i<4 else 60,'#888','#e9eef1')
    S([(104,5),(221,62),(219,66),(102,9)],'#555','#fff');box(-60,100,5,10,'#b85f10','#fbe3cf');box(END,104,0,5,'#b85f10','#fbe3cf')
    box(237,242,-95,0);S([(242,0),(302,0),(242,-70)],'#555','#fff');box(237,256,-72,-44,'#444','#aab4ba');box(225,230,-D-65,-D+111,OK,'#bfe3cd',.5);box(230,235,-62,-38,RED,'#f6c9c2')
    box(-186,-96,-165,-5,'#555','#fff');cu,cv=ARM['c'],-ARM['d'];m=p(cu,cv-8);circ(*m,14*k,'#444',.3,'#aab4ba')
    def arm(x,c,f,lw=.4,d=''): s,q=math.sin(rad(x)),math.cos(rad(x));S([(cu+a*q+b*s,cv-a*s+b*q) for a,b in PRONG],c,f,lw,d)
    for x in geo['ang'][:1]+geo['ang'][2:]+[ARM['off']]: arm(x,'#d9978c','none',.3,'1.5 1')
    arm(geo['ang'][1],RED,'#f6c9c2',.5)
    for n,g in((3,268),(2,210),(1,268)): line(*p(FLOOR,GAP*n+7),*p(FLOOR+g,GAP*n+7),SL,.7)
    line(*p(PHOTO[1],1.6),*p(PHOTO[1]+268,1.6),SL,1)
    def tag(q,x,y,t,s='',c=INK):
        rt=x>q[0];line(*q,x,y-1.2,MUTE,.2);x+=1 if rt else -1;an='start' if rt else 'end';text(x,y,t,3.7,700,c,an)
        if s: text(x,y+4.3,s,3,400,MUTE,an)
    tag(p(330,60),52,62,'전표 칸 (칸막이 8장)');tag(p(170,40),52,82,'안내판');tag(p(40,10),52,98,'덮개');tag(p(PHOTO[1]+120,2),52,112,'전표','2번 사진 높이에서 멈춤',SL);tag(p(cu+10,cv+130),52,134,'사진 팔','점선: 1번, 3번, 숨은 위치',RED)
    tag(p(228,-D-55),172,120,'달팽이 판','',OK);tag(p(250,-60),172,106,'모터 1');tag(m,164,152,'모터 2');tag(w(230,bot+30),184,166,'발','')
    tag(w(120,40),164,140,'세모');tag(p(300,-2),172,92,'맨 뒤 칸막이')
    # slots from above
    text(12,215,'전표 칸을 위에서 본 모습 (첫 장이 떨어진 직후)',4.6,700);k2=.38;cx,cy=106,269;V=lambda z,v:(cx-k2*(z-ZS),cy-k2*(v+D))
    poly(plateXY(cx,cy,60,k2),OK,.5,'#d5eadd',True)
    for i in range(5): v0,v1=(GAP*i-5 if i else 0),(GAP*i+5 if i<4 else 60);a=V(OW,v1);rect(a[0],a[1],214*k2,(v1-v0)*k2,'#888',.25,'#ffffff')
    for i in range(4):
        for z in(OW,-WALL): a=V(z,GAP*i+10);rect(a[0],a[1],14*k2,5*k2,'#b85f10',.2,'#fbe3cf')
        g=182 if i in(3,1) else 148;line(*V(WALL-1,GAP*i+7.5),*V(WALL-1-g,GAP*i+7.5),SL,1,'2.5 1.6' if i==3 else '')
    poly(peg(cx,cy,PEG-60,k2),RED,.35,'#f6c9c2',True);poly(peg(cx,cy,0,k2),RED,.35,RED,True)
    circ(cx,cy,12*k2,RED,.35,'#f6c9c2');circ(cx,cy,2.5*k2,INK,.3,'#444');a=V(ZS+35,0);rect(a[0],a[1],70*k2,95*k2,GRY,.3,'none','1.5 1');text(cx,cy+14.5,'점선: 모터판 1',3,400,MUTE,'middle')
    a=V(0,75);text(a[0],a[1],'앞',4.2,700,INK,'middle');a=V(OW,75);text(a[0]-1,a[1],'기준 벽 쪽',3.6,700,'#b85f10');a=V(-OW,75);text(a[0]+1,a[1],'점선: 방금 떨어진 전표',3.6,700,SL,'end')
    def tg(q,x,y,t,s,c): rt=x>q[0];line(*q,x,y-1.2,MUTE,.2);an='start' if rt else 'end';x+=1 if rt else -1;text(x,y,t,3.7,700,c,an);text(x,y+4.3,s,3,400,MUTE,an)
    tg(V(ZS+60,-55),48,268,'달팽이 판','60°씩 시계 방향',OK);tg(V(-104,32),164,246,'칸막이','1, 2, 2, 2, 1장',INK);tg(V(-100,52.5),164,234,'사이띠','칸 폭 5 mm','#b85f10');tg(V(ZS-2,-17),164,262,'걸림 조각','짙은 쪽이 모터판에 붙음',RED)
if __name__=='__main__': draw()
