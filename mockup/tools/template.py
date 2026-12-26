# 폼보드 도안을 만든다. 실행하면 build/template.html 이 생기고, 크롬에서 열어 실제 크기(100%)로 PDF 저장한다.
from tmplib import *
import tmplib as T, json, re
from pathlib import Path
HERE=Path(__file__).resolve().parent
geo=json.loads((HERE/'geo.json').read_text());HM=geo['half'];ARM=geo['arm']
OK,RED,GRY,BLU,SLIP='#2f8f5b','#d8402a','#5d6f7a','#2447a8','#e8842c'
END,PT,LOW,FLOOR,LIP,TIP,BACK,GAP,DEEP,OW,WALL=-229,229,230,250,361,480,15,25,90,107,93   # LOW: lower end of the dividers, FLOOR: here the slips stand, LIP: here the straight part of the slots ends and the slopes begin, TIP: upper end of the longest slope, BACK: how far a slope leans back, GAP: slot to slot, DEEP: all slots
TOP=lambda n:TIP-10*n                                                         # upper end of the slope of tray n+1: 10 mm shorter from tray to tray, tray 1 is the rear one
LEAN=lambda u:(u-LIP)*BACK/(TIP-LIP)
ROD=HM['rod']
PHOTO=[-48,-134,-220];FZ=[-22,42];EYE=(271,238,20)                          # light beams: height of 1 and 2, distance from the middle
NOTCH,NTOP,CORNER=6.5,FLOOR+22,(FLOOR+20,-95)                               # notches for the half-moon pieces, corner cut off for hub and horn
DIV=[(TIP,-OW),(TIP,OW),(LOW,OW)]
for z in HM['z']: DIV+=[(LOW,z+NOTCH),(NTOP,z+NOTCH),(NTOP,z-NOTCH),(LOW,z-NOTCH)]
DIV+=[(LOW,CORNER[1]),CORNER,(CORNER[0],-OW)]
PRONG=[(-12,-16),(12,-16),(12,30),(6,105),(6,175),(-6,175),(-6,105),(-12,30)]
MOON=[(HM['r']*math.cos(math.pi/2+math.pi*i/48),HM['r']*math.sin(math.pi/2+math.pi*i/48)) for i in range(49)]+[(HM['hub']*math.cos(-math.pi/2+math.pi*i/12),HM['hub']*math.sin(-math.pi/2+math.pi*i/12)) for i in range(13)]   # flat side to the right
A=rad(50);W=lambda u,v:(u*math.cos(A)-v*math.sin(A),u*math.sin(A)+v*math.cos(A))
def dim(x1,y1,x2,y2,t,off=3.2,size=3.3):                                   # dimension line with end ticks
    line(x1,y1,x2,y2,MUTE,.2);h=abs(y1-y2)<.01
    for x,y in((x1,y1),(x2,y2)): line(x-(0 if h else 1.2),y-(1.2 if h else 0),x+(0 if h else 1.2),y+(1.2 if h else 0),MUTE,.3)
    if h: text((x1+x2)/2,y1-1.2 if off>0 else y1+3.6,t,size,400,INK,'middle')
    else: text(x1-1.4 if off>0 else x1+3.8,(y1+y2)/2,t,size,400,INK,'middle',-90)
def cross(x,y,r=5): line(x-r,y,x+r,y,MUTE,.2);line(x,y-r,x,y+r,MUTE,.2)
def servohole(x,y,a=0):                                                    # cut-out for the servo body; x, y: shaft; a: direction of the long side in degrees (0 = right, 90 = down)
    c,q=math.cos(rad(a)),math.sin(rad(a));t=lambda u,v:(x+u*c-v*q,y+u*q+v*c)
    poly([t(*p) for p in((-6.4,-6.6),(17.4,-6.6),(17.4,6.6),(-6.4,6.6))],CUT,.4,'#fbe9e6',True);circ(x,y,2.4,MUTE,.3,'none','1 .8');cross(x,y,3)
    poly([t(*p) for p in((-10.6,-6.1),(21.6,-6.1),(21.6,6.1),(-10.6,6.1))],MUTE,.25,'none',True,'1.2 1')
    for u in(-8.5,19.5): circ(*t(u,0),1,MUTE,.3)
def para(x,y,t,size=3.9,w=400,col=INK,maxw=172,gap=None): return T.para(x,y,re.sub(r'([\d%]) (mm|cm)',lambda m:m[1]+chr(160)+m[2],t),size,w,col,maxw,gap)
T.width=lambda s,size:1.05*sum(size*(.3 if c in ' \xa0' else .57 if ord(c)<128 else .9) for c in s)
def foot(): T.scale()
def draw():
    # 1 ------------------------------------------------------------------ lower end of a divider, half-moon pieces, hubs
    T.head(1,'칸막이 아래쪽, 반달 조각, 허브 (실제 크기, 폼보드 5T)','폭 214 벽 8장(뒤쪽 250·240·230·220, 앞쪽 205 3장과 131 1장)의 아래쪽 6 cm에 대고 자릅니다.')
    X=lambda u:14+(u-LOW);Y=lambda z:29+(OW-z);E=292
    poly([(X(min(u,E)),Y(z)) for u,z in DIV],CUT,.4,'#fff',True);line(X(E),Y(OW)-1,X(E),Y(-OW)+1,'#fff',1.2);line(X(E),Y(OW),X(E),Y(-OW),MUTE,.3,'2 1.5')
    line(X(FLOOR),Y(OW),X(FLOOR),Y(-95),OK,.35,'2 1');text(X(FLOOR)-1.4,Y(2),'전표가 서는 높이 = 축 높이',3.4,700,OK,'middle',-90)
    for z in(WALL,-WALL): line(X(LOW),Y(z),X(E),Y(z),SLIP,.3,'1.5 1')
    for b,t in zip(EYE,('빛 구멍 1','빛 구멍 2')): circ(X(b),Y(EYE[2]),4,CUT,.4,'#fbe9e6');cross(X(b),Y(EYE[2]),6);text(X(b),Y(EYE[2])-6.4,t,3.1,700,RED,'middle')
    for z in HM['z']: text(X(274),Y(z)+1.2,'홈 13 × 42',3.4,700,CUT)
    text(X(273),Y(-101)+1.2,'잘라 냄',3.3,700,CUT);text(X(273),Y(-101)+5.4,'12 × 40',3.1,400,MUTE)
    text(X(276),Y(100)+1.2,'기준 벽 쪽',3.2,700,'#b85f10');text(X(286),Y(-8),'칸막이 8장',5,700,INK,'middle',-90);text(X(LOW)-2,Y(20),'아래 끝',3.4,400,MUTE,'middle',-90)
    for z0,z1,t in((OW,78.5,'28.5'),(65.5,-29.5,'95'),(-42.5,-95,'52.5')): dim(X(LOW)+27,Y(z0),X(LOW)+27,Y(z1),t,-1,2.9)
    x0=92;text(x0,33,'반달 조각 4장',4.6,700)
    for i in range(4):
        x,y=x0+20+(i%2)*32,57+(i//2)*41;poly([(x+a,y-b) for a,b in MOON],CUT,.4,'#fff',True);circ(x,y,ROD,CUT,.4,'#fbe9e6');cross(x,y,5.4)
    text(x0+68,47,'반지름 19.5 mm',3.4,400,MUTE);text(x0+68,52,'가운데 혹 반지름 7',3.4,400,MUTE);text(x0+68,57,'구멍 지름 8 mm',3.4,400,MUTE);text(x0+68,65,'곧은 면에 전표가',3.4,700,OK);text(x0+68,70,'섭니다',3.4,700,OK)
    text(x0,123,'허브 3장',4.6,700)
    for i in range(3): x,y=x0+16+i*35,142.5;circ(x,y,15,CUT,.4,'#fff');circ(x,y,ROD,CUT,.4,'#fbe9e6');cross(x,y,5.4)
    text(x0,163,'지름 30, 구멍 8 mm. 축 2개에 1장씩, 사진 팔에 1장.',3.4,400,MUTE)
    # one shaft, reduced
    k=.47;y=189;x1=x0+3;text(x0,171.5,'축 조립 (2개, 줄여 그림)',4.6,700);rect(x1,y-ROD*k,216*k,2*ROD*k,'#8a6a2a',.3,'#ecd5a4');rect(x1,y-15*k,5*k,30*k,CUT,.35,'#f6c9c2')
    for c in(174.5,66.5): rect(x1+(c-2.5)*k,y,5*k,HM['r']*k,CUT,.35,'#f6c9c2');rect(x1+(c-2.5)*k,y-HM['hub']*k,5*k,HM['hub']*k,CUT,.35,'#f6c9c2')
    dim(x1,y+13,x1+66.5*k,y+13,'66.5',-1,3);dim(x1+66.5*k,y+13,x1+174.5*k,y+13,'108',-1,3);dim(x1,y-10,x1+216*k,y-10,'216 mm',1,3)
    text(x1+8*k,y+10.6,'허브',3.1,700);text(x1-1,y+21.6,'왼쪽 끝: 서보',3.2,400,MUTE);text(x1+216*k,y+21.6,'오른쪽 끝: 옆판 구멍',3.2,400,MUTE,'end')
    y=para(x0,220,'축은 지름 8 mm 목봉입니다. 반달 조각 2장은 곧은 면이 같은 방향을 보게 하고, 양쪽 둘레를 글루건으로 굳힙니다.',3.6,maxw=104)
    y=para(x0,y+.6,'곧은 면이 서로 5°쯤 어긋나는 것은 괜찮습니다.',3.6,maxw=104)
    y=para(12,254,'홈과 구멍은 3 mm까지 틀어져도 됩니다. 다만 8장을 겹쳤을 때 서로 맞아야 하므로, 첫 장을 본으로 삼아 나머지를 따라 그리세요. 주황 점선 안쪽(폭 186 mm)이 전표가 들어가는 자리입니다.',3.8)
    print('page 1 text to',round(y));foot();T.page()
    # 2 ------------------------------------------------------------------ photo arm, servo plate
    T.head(2,'사진 팔, 서보판 1 (실제 크기)','빨간 선을 따라 자릅니다. 점선은 자르지 말고, 붙이는 자리로 옮겨 그립니다.')
    for x,t in((28,'서보 쪽 팔'),(66,'반대쪽 팔')):
        cy=212;poly([(x+a,cy-b) for a,b in PRONG],CUT,.4,'#fff',True);circ(x,cy,ROD,CUT,.4,'#fbe9e6');cross(x,cy,6)
        if x==28: circ(x,cy,15,MUTE,.3,'none','1.5 1')
        for q in((-2.5,-35,-2.5,-75),(2.5,-35,2.5,-75),(-2.5,-35,2.5,-35),(-2.5,-75,2.5,-75)): line(x+q[0],cy+q[1],x+q[2],cy+q[3],MUTE,.3,'1.5 1')
        text(x,cy+22,t,4,700,INK,'middle');text(x,cy+27.4,'구멍 8 mm',3.4,400,MUTE,'middle')
    text(47,156,'가로대',3.4,400,MUTE,'middle');text(47,160.5,'자리',3.4,400,MUTE,'middle')
    rect(94,30,59,40,CUT,.4,'#fff');text(123.5,49,'가로대 1장',4,700,INK,'middle');text(123.5,54.5,'59 × 40 mm',3.4,400,MUTE,'middle')
    rect(160,30,30,89,CUT,.4,'#fff');text(175,72,'밑막대 1장',4,700,INK,'middle');text(175,77.5,'30 × 89 mm',3.4,400,MUTE,'middle')
    # servo plate: u 215..300 to the right, v -5..90 upwards
    x,y=100,130;U=lambda u:x+(u-215);V=lambda v:y+(DEEP-v);rect(x,y,85,95,CUT,.4,'#fff')
    for v in HM['ax']: servohole(U(FLOOR),V(v))
    line(U(215),V(0),U(PT),V(0),BLU,.4,'1.5 1');line(U(LOW),V(-5),U(LOW),V(DEEP),BLU,.4,'1.5 1');text(U(258),V(44),'서보판 1 (덧판, 1장)',4.2,700,INK,'middle');text(U(258),V(38.4),'85 × 95 mm',3.4,400,MUTE,'middle')
    text(U(217),V(2),'촬영 판',3,400,BLU);text(U(276),V(20)+1.2,'서보 1',3.7,700);text(U(276),V(70)+1.2,'서보 2',3.7,700);text(x+42,y-2.4,'앞쪽(4번 칸)',3.4,700,OK,'middle');text(x+42,y+99.4,'뒤쪽(1번 칸)',3.4,700,OK,'middle');text(x-2.4,y+47,'← 아래',3.4,700,OK,'middle',-90)
    text(x,y+106,'점 두 개는 나사 자리, 점선은 서보 귀입니다. 네모 구멍은',3.4);text(x,y+111,'서보마다 조금씩 다르니 대어 보고 맞춥니다.',3.4)
    y=para(12,253,'서보판 1은 왼쪽 옆판의 바깥면에 겹쳐 붙입니다. 두 장을 붙인 다음 네모 구멍을 한 번에 뚫으면 잘 맞습니다. 서보는 바깥쪽에서 끼우고 귀를 나사로 고정합니다.',3.8)
    para(12,y+.8,'사진 팔은 가로대로 두 갈래를 잇고, 길이 85 mm 목봉을 두 구멍에 꿰어 굳힙니다. 목봉은 서보 쪽으로 5 mm, 반대쪽으로 11 mm 나오게 합니다. 허브는 서보 쪽 팔의 바깥면에 붙입니다.',3.8)
    foot();T.page()
    # 3 ------------------------------------------------------------------ servo board of the arm, support, brace, how a servo sits in its board
    T.head(3,'서보판 2, 팔 받침판, 버팀 (실제 크기, 폼보드 5T)','')
    x,y=14,28;rect(x,y,90,150,CUT,.4,'#fff');servohole(x+45,y+120,90);line(x,y,x+90,y,BLU,1.1);text(x+45,y+5.6,'파란 변: 촬영 판 뒷면에 붙임',3.4,700,BLU,'middle')
    text(x+45,y+56,'서보판 2 (1장)',4.4,700,INK,'middle');text(x+45,y+62,'90 × 150 mm',3.6,400,MUTE,'middle');dim(x+16,y,x+16,y+120,'120');line(x+16,y+120,x+38,y+120,MUTE,.2,'1 1')
    for a in(5,85): line(x+a,y,x+a,y+70,MUTE,.3,'1.5 1')
    text(x+80,y+76,'점선: 버팀',3.2,400,MUTE,'end');line(x+30,y+145,x+60,y+145,MUTE,.3,'1.5 1');text(x+45,y+149,'밑막대 자리',3,400,MUTE,'middle')
    x=116;rect(x,y,40,150,CUT,.4,'#fff');circ(x+20,y+120,ROD+.25,CUT,.4,'#fbe9e6');cross(x+20,y+120,6);line(x,y,x+40,y,BLU,1.1);text(x+20,y+56,'팔 받침판',4.4,700,INK,'middle');text(x+20,y+62,'(1장)',4,700,INK,'middle');text(x+20,y+68,'40 × 150 mm',3.6,400,MUTE,'middle');text(x+20,y+131,'구멍 8.5 mm',3.3,400,MUTE,'middle');line(x+5,y+145,x+35,y+145,MUTE,.3,'1.5 1');text(x+20,y+149,'밑막대 자리',3,400,MUTE,'middle')
    x,y=14,188;poly([(x,y),(x+60,y),(x,y+70)],CUT,.4,'#fff',True);text(x+7,y+18,'버팀',4.2,700);text(x+7,y+24,'2장',3.6,400,MUTE);dim(x,y+74,x+60,y+74,'60',-1);dim(x+66,y,x+66,y+70,'70',-1)
    # section through servo, board, horn, hub
    text(96,192,'서보를 끼우는 방법 (옆에서 본 단면)',4.2,700)
    ox,oy=138,214;B=lambda x0,x1,y0,y1,f,c='#555':rect(ox+x0,oy+y0,x1-x0,y1-y0,c,.3,f)
    B(0,5,-20,-6.4,'#fff');B(0,5,17.4,36,'#fff');B(-18.4,4.3,-5.9,16.9,'#8fa3c4');B(-2.5,0,-10.6,21.6,'#6d80a3');B(4.3,8.3,-5.8,5.8,'#8fa3c4');B(8.3,11,-2.4,2.4,'#ddd');B(11,14.5,-3.6,3.6,'#fff');B(13,14.5,-14,14,'#fff');B(14.5,19.5,-15,15,'#f6c9c2',RED);B(14.5,44,-ROD,ROD,'#ecd5a4','#8a6a2a')
    for px,py,tx,ty,t,rt in((-12,8,112,226,'서보 몸통',0),(-1.2,-9,112,206,'서보 귀, 나사',0),(3,30,112,246,'서보판',0),(14,-12,172,204,'서보 혼(날개)',1),(18,11,172,232,'허브',1),(38,0,186,217,'목봉',1)):
        line(ox+px,oy+py,tx-1 if rt else tx+1,ty-1.2,MUTE,.2);text(tx,ty,t,3.4,400,INK,'start' if rt else 'end')
    y=para(92,257,'목봉 끝을 칼로 2 mm쯤 뾰족하게 깎아 혼 가운데의 나사 구멍에 맞추면 축이 가운데로 옵니다.',3.6,maxw=104)
    y=para(12,275,'순서: z 명령으로 서보를 한가운데로 보낸 다음 혼을 끼웁니다. 순간접착제는 폼보드를 녹이니 쓰지 않습니다.',3.8,700)
    print('page 3 text to',round(y));foot();T.page()
    # 4 ------------------------------------------------------------------ pieces cut with a ruler
    T.head(4,'자로 재서 자를 조각 (줄여 그린 그림)','이 쪽은 실제 크기가 아닙니다. 적힌 숫자(mm)대로 자로 재서 자르세요.')
    k=1/3;ox,oy=30+OW*k,40+PT*k;v=lambda z,u:(ox+z*k,oy-u*k)
    def R(z0,z1,u0,u1,c=CUT,f='#fff',w=.4,d=''): (a,b),(e,g)=v(z0,u1),v(z1,u0);rect(a,b,e-a,g-b,c,w,f,d)
    text(12,33,'촬영 판 (앞면)',4.4,700)
    R(-OW,OW,60,PT);P=[(-OW,60),(OW,60),(OW,END)]
    for z in reversed(FZ): P+=[(z+5.5,END),(z+5.5,END+191),(z-5.5,END+191),(z-5.5,END)]
    poly([v(*p) for p in P+[(-OW,END)]],CUT,.4,'#fff',True)
    R(WALL,OW,END,104,SLIP,'#fbe3cf',.2);R(-OW,-WALL,END,104,SLIP,'#fbe3cf',.2);x,y=v(100,-60);text(x+1.2,y,'옆줄 (기준 벽)',3,700,'#b85f10','middle',-90);x,y=v(-100,-60);text(x+1.2,y,'옆줄',3,700,'#b85f10','middle',-90)
    R(-44,-39,-186,-96,BLU,'none',.4,'1.5 1');R(50,55,-161,-121,BLU,'none',.4,'1.5 1');R(7.5,12.5,-215,-45,BLU,'none',.4,'1.5 1');R(-OW,OW,40,80,BLU,'none',.4,'1.5 1')
    for i,u in enumerate(PHOTO): a,b=v(-WALL,u),v(WALL,u);line(*a,*b,OK,.35,'2 1');text(b[0]-1,b[1]-1.2,f'{i+1}번',3,700,OK,'end')
    x,y=v(0,150);text(x,y,'위 조각',3.8,700,INK,'middle');x,y=v(0,0);text(x,y+1,'아래 조각',3.8,700,INK,'middle')
    a,b=v(-OW,PT),v(-OW,60);dim(a[0]-4,a[1],a[0]-4,b[1],'169');c=v(-OW,END);dim(c[0]-4,b[1],c[0]-4,c[1],'289');d=v(OW,PT);dim(a[0],a[1]-2.4,d[0],a[1]-2.4,'214')
    c=v(OW,END+191);e=v(OW,END);dim(e[0]+4,c[1],e[0]+4,e[1],'틈 191',-1)
    yb=e[1]+5
    for z0,z1,t in((-OW,FZ[0]-5.5,'79.5'),(FZ[0]-5.5,FZ[0]+5.5,'11'),(FZ[0]+5.5,FZ[1]-5.5,'53'),(FZ[1]-5.5,FZ[1]+5.5,'11'),(FZ[1]+5.5,OW,'59.5')): dim(v(z0,0)[0],yb,v(z1,0)[0],yb,t,-1,2.9)
    y=e[1]+16;y=para(12,y,'파란 점선은 뒷면에 붙이는 것입니다. 위는 이음띠, 왼쪽은 서보판 2, 가운데는 세워 붙이는 보강대, 오른쪽은 팔 받침판입니다.',3.4,400,BLU,maxw=88);y=para(12,y+.4,'초록 점선은 사진 찍을 때 전표 아래 끝이 멈추는 높이입니다. 판 아래 끝에서 9, 95, 181 mm입니다.',3.4,400,OK,maxw=88)
    y=para(12,y+.4,'서보판 2: 왼쪽에서 63, 아래에서 43~133 mm. 보강대: 왼쪽에서 115, 아래에서 14 mm. 팔 받침판: 왼쪽에서 157, 아래에서 68~108 mm.',3.4,700,BLU,maxw=88);print('page 4 left text to',round(y))
    # right column: side plates, strips, stand
    k=.23;x,y=111,39;text(x,33,'옆판 2장 (379 × 110)',4.4,700);SP=[(0,0),(LIP-101,0),(TIP-101,-BACK),(TOP(3)-101,DEEP+5-LEAN(TOP(3))),(LIP-101,DEEP+5),(0,DEEP+5)]
    for j,t in enumerate(('왼쪽 (서보가 달리는 쪽, 바깥에서 봄)','오른쪽 (기준 벽 쪽, 바깥에서 봄)')):
        yy=y+j*37;fx=(lambda a:x+a*k) if j==0 else (lambda a:x+(379-a)*k);fy=lambda b:yy+(95-b)*k
        poly([(fx(a),fy(b)) for a,b in SP],CUT,.4,'#fff',True);text(x,yy+110*k+4,t,3.2,700)
        for n in range(4): line(fx(LIP-101),fy(GAP*n+10),fx(TOP(n)-101),fy(GAP*n+10-LEAN(TOP(n))),SLIP,.45)
        line(fx(LIP-101),fy(0),fx(LIP-101),fy(95),MUTE,.25,'1 .8')
        if j==0:
            rect(fx(114),yy,85*k,95*k,BLU,.35,'none','1.5 1')
            for b in(18.4,68.4): rect(fx(142.6),fy(b+13.2),23.8*k,13.2*k,CUT,.35,'#fbe9e6')
            text(fx(203),fy(46),'서보판 1',2.8,400,BLU);text(fx(4),fy(46),'아래',3,400,MUTE)
        else:
            for b in(25,75): circ(fx(149),fy(b),1.1,CUT,.35,'#fbe9e6')
            text(fx(143)+1.4,fy(25)+1,'구멍 2개',3,400,RED);text(fx(4),fy(46),'아래',3,400,MUTE,'end')
    y=para(x,115,'아래 끝에서 260 mm까지는 폭 95 mm로 곧고, 그 위는 판 쪽으로 15 mm 기웁니다. 위 끝은 판 쪽 모서리와 반대쪽 모서리에서 30 mm 내려온 점을 이어 비스듬히 자릅니다. 주황 선 4개는 비탈 앞면이 닿는 자리입니다. 꺾이는 곳에서는 판 쪽 변에서 10, 35, 60, 85 mm이고, 그 위는 옆판의 변과 나란합니다.',3.3,maxw=84)+.8
    y=para(x,y,'왼쪽 네모 구멍은 아래 끝에서 142.6~166.4 mm, 판 쪽 변에서 18.4~31.6 mm와 68.4~81.6 mm입니다. 서보판 1(파란 점선)은 아래 끝에서 114 mm 자리에 붙입니다. 오른쪽 구멍은 지름 8.5 mm이고 아래 끝에서 149 mm, 판 쪽 변에서 25 mm와 75 mm입니다. "판 쪽 변"은 그림의 아래 변입니다.',3.3,maxw=84);print('page 4 right text to',round(y))
    y=max(y+4,151);text(x,y,'칸막이와 안내판',4.4,700);y=para(x,y+6,'뒤쪽 벽은 폭 214 mm에 길이가 칸마다 다릅니다. 1번 칸(맨 뒤)부터 250, 240, 230, 220 mm입니다. 아래 끝에서 131 mm 위쪽은 뒤로 꺾어 비탈로 씁니다(7쪽 7번). 앞쪽 벽은 214 × 205 mm 3장과 214 × 131 mm 1장입니다. 모두 1쪽 그림대로 홈을 냅니다. 안내판은 214 × 148 mm 한 장이고 구멍이 없습니다.',3.3,maxw=84)
    y=max(y+3,176);text(x,y,'시험 받침대: 세모 2장',4.4,700);k=.2;lx,ly=291*k,347*k;x0=x+1;y-=4;poly([(x0,y+4+ly),(x0+lx,y+4+ly),(x0+lx,y+4)],CUT,.4,'#fff',True);dim(x0,y+8.5+ly,x0+lx,y+8.5+ly,'291',-1);dim(x0+lx+3,y+4,x0+lx+3,y+4+ly,'347',-1);text(x0+lx-2,y-5+ly,'빗면 위에 촬영 판을',3.2,400,MUTE,'end');text(x0+lx-2,y+ly,'얹으면 50°',3.2,400,MUTE,'end');print('page 4 stand to',round(y+8.5+ly))
    T.page()
    # 5 ------------------------------------------------------------------ cutting plan
    T.head(5,'A3 폼보드 8장에 배치하기','A3(297 × 420 mm) 5T 기준입니다. 서로 붙은 조각은 한 번만 자릅니다. 1번과 4번 판은 검은색, 1장은 여분.')
    SH=layout();check_layout(SH);k=.152
    for i,(name,ps) in enumerate(SH):
        px,py=12+(i%4)*47.6,37+(i//4)*75;text(px,py-2,f'{i+1}번 판',4,700);rect(px,py,297*k,420*k,'#888',.3,'#fff')
        for p in ps:
            n,Q=p[0],p[1];poly([(px+a*k,py+b*k) for a,b in Q],CUT,.25,'#f3f3f3',True)
            cxx=px+(min(a for a,b in Q)+max(a for a,b in Q))/2*k;cyy=py+(min(b for a,b in Q)+max(b for a,b in Q))/2*k;ww=(max(a for a,b in Q)-min(a for a,b in Q))*k;hh=(max(b for a,b in Q)-min(b for a,b in Q))*k
            if len(p)>2: cxx,cyy=px+p[2][0]*k,py+p[2][1]*k
            if min(ww,hh)<2.6: continue
            sz=2.5;ls=n.split('/')
            if width(max(ls,key=len),sz)>ww-.6 and hh>ww: text(cxx+.9,cyy,n.replace('/',' '),min(sz,max(1.9,ww*.8)),400,INK,'middle',-90)
            else:
                for j,l in enumerate(ls): text(cxx,cyy+.9+(j-(len(ls)-1)/2)*2.9,l,min(sz,max(1.8,(ww-.4)/max(width(l,1),.1))),400,INK,'middle')
    y=192;text(12,y,'가는 조각',4.2,700);y+=6
    for q in ['1번과 4번 판에는 촬영 판이 들어 있어 검은색 폼보드를 씁니다. 판이 검어야 사진에서 전표와 구분됩니다.','1번 판 오른쪽 끝: 덮개 2개(19 × 160). 2번 판 오른쪽 끝: 보강대(20 × 170).','3번 판 오른쪽: 사진 팔 2개, 밑막대, 가로대, 반달 조각 4장.','4번 판 오른쪽: 옆줄 2개(14 × 333), 팔 받침판, 허브 3장.','6번 판 오른쪽 위: 사이띠 나 3개(14 × 208, 198, 188).','7번 판 오른쪽: 사이띠 가 4개(14 × 250, 240, 230, 220). 아래: 사이띠 다(14 × 89) 12개, 사이띠 나(14 × 178) 1개.','8번 판 오른쪽: 버팀 2장. 옆판은 네모로 자른 뒤 비스듬한 부분을 잘라 냅니다.']: y=para(12,y,q,3.7,maxw=178)+.8
    y=para(12,y+1.5,'60 × 90 cm 큰 판을 사면 검은색 1장(1~4번 배치)과 흰색 1장(5~8번 배치)으로 됩니다.',3.7,maxw=178);print('page 5 text to',round(y))
    T.page()
    assembled();T.page()
    # 7 ------------------------------------------------------------------ list and steps
    T.head(7,'조립과 시험 순서','')
    y=28;L=[('뒤쪽 벽 (비탈까지)','214 × 250/240/230/220','1장씩','앞쪽 벽','214 × 205 / 131','3장 / 1장'),('사이띠 가, 나','가 250~220, 나 208~178','4개씩','사이띠 다','14 × 89','12개'),('촬영 판 위, 아래','214 × 169, 214 × 289','1장씩','옆판','379 × 110','2장'),('이음띠, 안내판','214 × 40, 214 × 148','1장씩','옆줄','14 × 333','2개'),('덮개','19 × 160','2장','보강대','20 × 170','1장'),('발','60 × 420','2장','세모','291 × 347','2장'),('가로판','204 × 80','1장','','','')]
    for r in L:
        for x,t,wt in zip((13,45,89,112,134,172),r,(700,400,400,700,400,400)): text(x,y,t,3.5,wt)
        line(12,y+1.8,198,y+1.8,'#ccc',.2);y+=5.4
    text(13,y,'반달 조각, 허브, 사진 팔, 서보판, 받침판, 버팀은 1~3쪽의 실제 크기 도안을 씁니다.',3.4,400,MUTE)
    def st(y,items):
        for q in items:
            if q.split(' ')[0][-1:]==')': y=para(14,y,q,3.55,maxw=176)+.6
            else: y=para(12,y+1.6,q,4.3,700)+.4
        return y
    y=para(12,y+5.2,'그 밖에 SG90 서보 3개, 목봉(지름 8 mm) 60 cm, 5V 어댑터, 빛 센서 2개와 LED 2개, 1 kΩ 저항 2개, 글루건, 칼, 자, 책이 필요합니다. z1, p1 같은 영문은 8쪽의 명령입니다.',3.45)
    y=st(y+.2,['먼저 미끄럼 시험부터 (서보 없이)',
     '1) 촬영 판 두 조각을 맞대고 뒷면에 이음띠와 보강대를 붙입니다. 앞면 양쪽에 옆줄을 붙입니다.',
     '2) 세모 2장 사이에 가로판을 세우고, 바깥쪽 아래에 발을 붙입니다. 발은 앞을 세모 끝에 맞추고 뒤로 13 cm 나오게 합니다. 판을 빗면에 얹어 붙이되, 판 위쪽 끝이 세모보다 1.5 cm 더 나오게 합니다. 양쪽 발 밑에 책을 10 cm 넘게 쌓고 가운데는 비웁니다.',
     '3) 전표 아래 끝을 판 위쪽 끝보다 2 cm 높게 들고 놓습니다. 1번 초록 선에 자를 대고 받습니다(약 30 cm). 큰 전표와 작은 전표를 10번씩 해서 모서리가 접히지 않으면 통과입니다. 자 대신 폭 5 mm 폼보드 두 조각으로 받아 눌리는지도 봅니다. 자주 접히면 나머지를 만들기 전에 받는 방법부터 바꿔야 합니다.',
     '서보 확인',
     '4) 서보를 하나씩 연결하고 w1, w2, w3 을 칩니다. 180° 가까이 돌아야 합니다. 160°보다 적게 도는 서보는 쓰지 않습니다. 그다음 z1, z2, z3 으로 한가운데에 세워 둡니다.',
     '사진 팔',
     '5) 2쪽대로 팔을 만들고, 서보판 2에 서보 3과 버팀을 답니다. 서보판 2와 팔 받침판을 판 뒷면에 붙이고 밑막대로 잇습니다. 팔을 판과 직각으로 세운 채 허브를 혼에 붙입니다. 팔이 두 틈의 가운데로 지나가야 합니다.',
     '6) 3+ 로 팔이 위로 가는지 봅니다(반대면 r3). p1, p2, p3 이 초록 선과 다르면 3+1, 3-1 로 옮긴 뒤 s1, s2, s3 으로 저장합니다. t2 로 20번 되풀이한 뒤에도 2번 선에 있어야 합니다.',
     '전표 칸과 반달 조각',
     '7) 뒤쪽 벽은 1번 칸(맨 뒤)이 250, 2번 240, 3번 230, 4번(맨 앞) 220입니다. 네 장 모두 아래 끝에서 131 mm 자리를 뒤로 꺾습니다. 뒷면(전표가 닿지 않는 면)에 1 mm 간격으로 두 줄을 긋고 그 사이 종이를 떼어 낸 뒤 꺾습니다. 앞면 종이는 자르지 않습니다. 사이띠 가와 나도 같은 자리를 꺾어 벽 앞면 양쪽 끝에 붙입니다. 기준 벽 쪽이 가(벽과 같은 길이), 반대쪽이 나(42 mm 짧음)이고 위 끝을 맞춥니다.',
     '8) 뒤에서부터 뒤쪽 벽, 앞쪽 벽 순서로 8장을 쌓습니다. 짧은 앞쪽 벽(131)이 맨 앞입니다. 칸과 칸 사이 틈에는 양쪽 끝에 사이띠 다를 두 겹 넣고, 위 끝을 꺾은 자리에 맞춥니다. 긴 앞쪽 벽(205)의 위 끝을 다음 칸 비탈의 뒷면에 붙이면 비탈 각도가 저절로 맞습니다.',
     '9) 축 2개를 아래에서 2번째와 6번째 틈으로 밀어 넣습니다. 축을 틈 가운데(양쪽 여유 1 mm)에 두고 옆판을 대어 구멍 자리를 표시한 뒤 뚫습니다. 옆판을 붙일 때 비탈 양 끝도 함께 붙입니다. 맨 뒤 비탈은 옆판에 그린 선에 맞춥니다. 반달 조각의 곧은 면을 위(전표 쪽)로 향하게 한 다음 허브를 혼에 붙입니다.',
     '10) 옆판 사이에 촬영 판과 안내판을 붙입니다. 칸막이 아래 끝과 촬영 판 위 끝은 1 mm쯤 띄웁니다. 안내판은 덮개 바로 위에서 맨 앞 칸막이 아래 끝까지 비스듬히 붙입니다.',
     '11) n2 를 쳐서 2번 칸이 열리는지 봅니다. 1번 칸이 열리면 r1 입니다. n4 로 서보 2도 봅니다(반대면 r2). n1~n4 를 차례로 열어 전표를 떨어뜨려 봅니다. 걸리면 1+2 처럼 옮긴 뒤 m1~m4 로 저장합니다.',
     '빛 센서와 자동 동작',
     '12) 9쪽 아래처럼 LED와 빛 센서를 붙입니다. 칸을 비우고 c, 전표를 한 장 꽂고 b 를 칩니다. "가려짐"으로 나와야 합니다. 가장 얇은 전표를 1번과 4번 칸에 꽂아 봅니다. LED는 끝이 칸 안으로 나오지 않게 끼웁니다.',
     '13) g 를 치고 아무 칸에나 전표를 꽂습니다. 2초 뒤 스스로 시작해 한 장씩 처리하면 성공입니다. 찍는 동안 다른 칸에도 꽂아 보고, 큰 것과 작은 것을 섞어 봅니다.'])
    print('page 7 text to',round(y));T.page()
    wiring();T.page()
    finalwiring();T.page()
    H='<!DOCTYPE html><html lang="ko"><meta charset="utf-8"><title>전표 박스 폼보드 도안</title><style>@page{size:210mm 297mm;margin:0}body{margin:0}svg{display:block;width:210mm;height:297mm;break-after:page}svg:last-child{break-after:auto}text{font-family:"Malgun Gothic",sans-serif}</style>'+''.join(f'<svg viewBox="0 0 210 297">{p}</svg>' for p in T.pages)
    (HERE/'build').mkdir(exist_ok=True);(HERE/'build'/'template.html').write_text(H,encoding='utf-8')
def wiring():
    T.head(8,'배선과 시험 프로그램','시험할 때의 연결입니다. 카메라 보드는 PC에서, 서보는 어댑터에서 전기를 받습니다.')
    def bx(x,y,w,h,t,s='',f='#fff',c=INK):
        rect(x,y,w,h,c,.45,f);text(x+w/2,y+h/2+(1.4 if not s else -.6),t,3.9,700,INK,'middle')
        if s: text(x+w/2,y+h/2+4.4,s,3.1,400,MUTE,'middle')
    V5,GN,SI='#d8402a','#222','#2447a8'
    bx(14,34,38,16,'5V 3A 어댑터','','#fbe9e6');bx(66,33,34,8,'5V 커넥터','','#fbe9e6');bx(66,43,34,8,'GND 커넥터','','#e4e4e4');bx(14,88,38,16,'PC','USB 케이블','#eef2fa')
    bx(66,72,42,40,'카메라 보드','','#e6f0ea')
    for y0,t,b in((32,'서보 1','1·2번 칸'),(50,'서보 2','3·4번 칸'),(68,'서보 3','사진 팔')): bx(146,y0,50,14,t,b)
    bx(146,86,50,10,'빛 센서 1 (칸)');bx(146,99,50,10,'빛 센서 2 (출구)');bx(146,113,50,10,'LED 2개, 1 kΩ씩')
    line(52,37,66,37,V5,.8);line(52,47,66,47,GN,.8);line(100,37,146,37,V5,.8);line(100,47,122,47,GN,.8)
    poly([(118,37),(118,116),(146,116)],V5,.8);poly([(122,47),(122,120),(146,120)],GN,.8)
    for y0 in(55,73): line(118,y0,146,y0,V5,.8);circ(118,y0,.8,V5,.3,V5)
    for y0 in(41,59,77,93,106): line(122,y0,146,y0,GN,.8);circ(122,y0,.8,GN,.3,GN)
    circ(118,37,.8,V5,.3,V5);circ(122,47,.8,GN,.3,GN);line(122,41,122,47,GN,.8)
    poly([(81,51),(81,72)],GN,.8);text(83,62,'GND만 연결',3.3,700,GN);line(52,96,66,96,MUTE,1.1)
    for y0,y1,x in((78,44.4,128),(82,62.4,132),(86,80.4,136)): poly([(108,y0),(x,y0),(x,y1),(146,y1)],SI,.8)
    for y1 in(89.5,102.5): line(108,y1,146,y1,SI,.8)
    for y0,t in((44.4,'21번'),(62.4,'47번'),(80.4,'14번'),(89.5,'1번'),(102.5,'2번')): text(145,y0+(3.5 if y0<85 else -1),t,3.3,700,SI,'end')
    line(14,120,22,120,V5,.8);text(24,121.2,'5V',3.4);line(34,120,42,120,GN,.8);text(44,121.2,'GND',3.4);line(58,120,66,120,SI,.8);text(68,121.2,'신호선',3.4)
    y=para(12,133,'보드의 5V 핀에는 아무것도 연결하지 마세요. PC와 어댑터의 5V가 부딪힙니다. GND는 꼭 이어야 서보가 신호를 알아듣습니다.',3.8,700)
    y=para(12,y+.8,'SG90의 선은 보통 갈색이 GND, 빨강이 5V, 주황이 신호입니다. 거꾸로 꽂으면 서보가 망가질 수 있으니 색을 한 번 더 봅니다. 8구 커넥터는 레버를 올리고 전선을 끝까지 넣은 뒤 내립니다. 시험 때는 브레드보드의 + 줄과 − 줄로 대신해도 됩니다.',3.8)
    text(12,y+4,'프로그램 넣기',4.7,700);y+=10.4
    for q in ['1) VS Code에서 motor-test 폴더를 따로 열고 아래쪽 화살표(Upload)를 누릅니다.','2) 플러그 모양(Serial Monitor)을 누르고, 명령을 친 뒤 Enter를 누릅니다. ? 를 치면 명령 목록이 나옵니다.','3) 이 프로그램을 넣으면 보드의 카메라 프로그램이 지워집니다. 시험이 끝나면 원래 폴더를 열고 otg 환경으로 Upload 하면 돌아옵니다.']: y=para(14,y,q,3.8,maxw=174)+.6
    text(12,y+3,'시험 명령',4.7,700);y+=9.4
    for a,b in (('w1, w2, w3','서보가 얼마나 도는지 보기. 아무것도 붙이기 전에 합니다. 160°보다 적으면 쓰지 않습니다'),('z1, z2, z3','서보를 한가운데로. 이 상태에서 축과 팔을 붙입니다'),('1+, 2-, 3+2','그 서보를 5° 또는 적은 각도만큼 돌리기'),('r1, r2, r3','반대로 도는 서보의 방향 뒤집기'),('n1 ~ n4, n0','그 칸만 열기, 모두 닫기. 1번이 맨 뒤, 4번이 맨 앞 칸입니다'),('p1, p2, p3, p0','팔을 사진 높이 세 곳, 숨는 자리로'),('m1 ~ m4, k1, k2','지금 각도를 칸이 열린 자리, 축이 닫힌 자리로 저장'),('s1 ~ s3, s0','지금 각도를 사진 높이, 숨는 자리로 저장'),('c, b','칸을 비우고 빛 센서의 기준 잡기, 지금 값 보기'),('a, g','팔 위의 전표 한 장 처리, 자동으로 스스로 시작'),('t1, t2','칸 5번, 팔 20번 되풀이'),('l','조명 켜고 끄기. 20초 뒤 저절로 꺼집니다'),('o, x','서보 힘 빼기, 움직이는 중에 멈추기')):
        text(14,y,a,3.6,700,BLU);text(50,y,b,3.5);line(12,y+1.8,198,y+1.8,'#ccc',.2);y+=5.6
    print('page 8 text to',round(y))
def finalwiring():
    T.head(9,'완성한 상자의 배선','어댑터 하나로 보드, 서보, 조명을 모두 켭니다. 시험 때(8쪽)와 달리 PC USB는 빼 둡니다.')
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
    A,B='전선 60 cm','점퍼선 1개';A2='전선 60 cm 2겹'
    conn(52,'5V 커넥터','#fbe9e6',V5,[('DC 단자 +',A2),('서보 1 +',B),('서보 2 +',B),('서보 3 +',B),('보드 5V 핀',A),('모듈 전원 +','전선 35 cm'),('LED 2개 +','묶어서'),('비움','')])
    conn(85,'GND 커넥터','#e4e4e4',GN,[('DC 단자 −',A2),('서보 1·2 −','묶어서'),('서보 3 −',B),('보드 GND',A),('모듈 전원 −','전선 35 cm'),('모듈 신호 GND',B),('LED 2개 −','묶어서'),('빛 센서 2개','묶어서')])
    X=x0+cw/2;line(X,44,X,57.5,V5,.8);poly([(27,44),(27,48),(16,48),(16,90.5),(X,90.5)],GN,.8);text(X+2,49.6,'+',4.5,700,V5);text(20,46.8,'−',4.5,700,GN)
    T.el('<g transform="translate(0 -16)">')
    # lamp switch module and strip
    text(12,131,'조명 스위치 모듈과 LED 띠',4.7,700);text(76,131,'자리는 실물과 다를 수 있으니 모듈에 인쇄된 글자를 보고 맞춥니다.',3.4,400,MUTE)
    rect(66,146,56,36,INK,.45,'#e6f0ea');text(94,169.5,'D4184 모듈',3.9,700,INK,'middle')
    for x,y,t,a in((66,161,'전원 +','start'),(66,175,'전원 −','start'),(122,161,'출력 +','end'),(122,175,'출력 −','end')): rect(x-3,y-3,6,6,INK,.35,'#cfd6da');text(x+(5 if a=='start' else -5),y+1.3,t,3.4,700,INK,a)
    for x,t in((84,'신호'),(104,'GND')): circ(x,148.6,1.2,INK,.35,'#cfd6da');text(x,153.8,t,3.4,700,INK,'middle')
    line(84,147.4,84,140,SI,.8);line(104,147.4,104,140,GN,.8);text(85,138.4,'보드 48번 핀',3.4,700,SI,'end');text(103,138.4,'GND 커넥터',3.4,700,GN)
    line(40,161,63,161,V5,.8);text(38.5,162.2,'5V 커넥터',3.4,700,V5,'end');line(40,175,63,175,GN,.8);text(38.5,176.2,'GND 커넥터',3.4,700,GN,'end')
    poly([(150,178),(150,144),(191,144),(191,178)],INK,4.4);poly([(150,177.6),(150,144),(191,144),(191,177.6)],'#fff3c4',3.6)
    poly([(125,161),(138,161),(138,183),(149,183),(149,178)],V5,.8);poly([(125,175),(133,175),(133,187),(151.4,187),(151.4,178)],GN,.8)
    text(170.5,150,'24 cm (전표 칸 쪽)',3.4,700,INK,'middle');text(154,166,'30 cm',3.4,700);text(187,166,'30 cm',3.4,700,INK,'end');text(170.5,159,'LED 띠 1 m',3.6,700,INK,'middle');text(170.5,175,'빛은 전표 쪽으로',3.2,400,MUTE,'middle')
    T.el('</g>');y=177
    for q in ['1) 신호 구멍 2개에 2핀 헤더를 납땜하고, 뒷면에서 두 핀 사이에 10 kΩ 저항을 답니다. 보드가 켜지는 동안 조명이 켜지지 않게 합니다.','2) 띠는 터치 센서와 띠 사이의 전선을 잘라 피복을 벗깁니다. 띠의 5V+ 쪽은 출력 +, − 쪽은 출력 −에 연결합니다.','3) 띠의 − 선을 GND 커넥터에 꽂으면 조명이 꺼지지 않습니다. 반드시 모듈의 출력 − 에 연결합니다.']: y=para(14,y,q,3.5,maxw=180)+.2
    text(12,y+3.4,'신호선 (점퍼선)',4.7,700);y+=9.6
    for a,b,c in (('서보 1 (1·2번 칸), 2 (3·4번 칸)','21번 핀, 47번 핀','30 cm 점퍼선 2개씩 이음'),('서보 3 (사진 팔)','14번 핀','30 cm 점퍼선 2개 이음'),('스위치 모듈 신호','48번 핀','30 cm 점퍼선 2개 이음'),('빛 센서 1 (칸), 2 (출구)','1번 핀, 2번 핀','30 cm 점퍼선 3개씩 이음')):
        text(14,y,a,3.6,700,BLU);text(70,y,b,3.6);text(124,y,c,3.6);line(12,y+1.8,198,y+1.8,'#ccc',.2);y+=5.2
    text(12,y+2.4,'빛 센서와 LED',4.7,700);y+=8.2
    for q in ['1) LED는 긴 다리에 1 kΩ 저항을 이어 5V 커넥터에, 짧은 다리는 GND 커넥터에 연결합니다.','2) LED는 맨 앞 칸막이, 빛 센서는 맨 뒤 칸막이의 구멍에 끼웁니다. 위쪽 구멍이 1번(칸), 아래쪽 구멍이 2번(출구)입니다. 빛 센서는 방향이 없습니다. 두 다리 사이에 104 콘덴서를 달고, 뒤를 검은 테이프로 덮습니다.']: y=para(14,y,q,3.5,maxw=180)+.2
    text(12,y+2.4,'꼭 지킬 것',4.7,700);y+=8.2
    for q in ['1) 서보에 달린 선은 약 25 cm입니다. 서보 플러그에 점퍼선의 핀 쪽을 꽂아 커넥터와 보드까지 잇습니다.','2) 5V와 GND를 한 커넥터에 섞지 않습니다. 어댑터를 꽂기 전에 두 커넥터를 한 번 더 봅니다.','3) 프로그램을 다시 넣을 때는 어댑터를 뽑고 5V 커넥터에서 보드 선을 뺀 다음 USB를 꽂습니다.','4) 보드 5V 핀으로 켜지지 않는 보드도 있습니다. 그때는 USB-C 케이블을 잘라 빨강은 5V, 검정은 GND 커넥터에 꽂고 보드의 USB 포트로 켭니다.','5) "전선"은 22 AWG 빨강·검정입니다. 보드 핀 쪽 끝은 점퍼선의 암(구멍) 쪽을 짧게 잘라 납땜해서 꽂습니다.']: y=para(14,y,q,3.5,maxw=180)+.1
    print('page 9 text to',round(y))
def layout():
    r=lambda n,x,y,w,h,*c:(n,[(x,y),(x+w,y),(x+w,y+h),(x,y+h)],*c)
    circle=lambda n,x,y,q:(n,[(x+q*math.cos(t/12*math.pi),y+q*math.sin(t/12*math.pi)) for t in range(24)])
    A=lambda n:r(f'뒤쪽 벽 {n}번/214 × {260-10*n}',0,0,214,260-10*n)
    B=lambda y:r('앞쪽 벽/214 × 205',0,y,214,205)
    S1=[A(4),r('촬영 판 위/214 × 169',0,220,214,169),r('발/60 × 420',214,0,60,420)]+[r('덮개',274,160*i,19,160) for i in range(2)]
    S2=[A(2),r('안내판/214 × 148',0,240,214,148),r('발/60 × 420',214,0,60,420),r('보강대',274,0,20,170)]
    S3=[B(0),B(205)]+[('팔',[(232+26*i+a,176-b) for a,b in PRONG]) for i in range(2)]+[r('밑막대/30 × 89',214,196,30,89),r('가로대',246,196,40,59)]
    S3+=[('반달',[(268+a,280+40*i-b) for a,b in MOON],(260,280+40*i)) for i in range(4)]
    low=[(0,0),(214,0),(214,289)];x0=lambda z:z+OW
    for z in reversed(FZ): low+=[(x0(z+5.5),289),(x0(z+5.5),98),(x0(z-5.5),98),(x0(z-5.5),289)]
    S4=[('촬영 판 아래/214 × 289',low+[(0,289)],(107,50)),r('앞쪽 벽/214 × 131',0,289,214,131)]+[r('옆줄',214+14*i,0,14,333) for i in range(2)]+[r('받침판/40 × 150',244,0,40,150)]+[circle('허브',264,170+32*i,15) for i in range(3)]
    S5=[('세모',[(0,347),(291,347),(291,0)],(200,250)),('세모',[(0,347),(291,0),(0,0)],(95,100))]
    S6=[r('뒤쪽 벽 3번/230 × 214',0,0,230,214),B(214),r('가로판/80 × 204',214,214,80,204)]+[r('사이띠 나',230+14*i,0,14,208-10*i) for i in range(3)]
    S7=[A(1),r('서보판 2/150 × 90',0,250,150,90),r('서보판 1/85 × 95',150,250,85,95)]+[r('사이띠 가',214+14*i,0,14,250-10*i) for i in range(4)]+[r('사이띠 다',89*(i%3),345+14*(i//3),89,14) for i in range(12)]+[r('사이띠 나',0,401,178,14)]
    S8=[('옆판/110 × 379',[(110*i+a,b) for a,b in((15,379),(110,379),(110,119),(98.8,30),(0,0),(15,119))],(110*i+60,220)) for i in range(2)]+[r('이음띠 214 × 40',0,380,214,40)]+[('버팀',[(226,0),(286,0),(226,70)],(243,20)),('버팀',[(291.5,2),(291.5,72),(231.5,72)],(273,55))]
    return [('S%d'%(i+1),s) for i,s in enumerate((S1,S2,S3,S4,S5,S6,S7,S8))]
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
    k=.235;ox,oy=112,131;p=lambda u,v:(ox+k*W(u,v)[0],oy-k*W(u,v)[1]);w=lambda x,y:(ox+k*x,oy-k*y)
    def S(P,c,f,lw=.35,d=''): poly([p(*a) for a in P],c,lw,f,True,d)
    def box(u0,u1,v0,v1,c='#555',f='#fff',lw=.3): S([(u0,v0),(u1,v0),(u1,v1),(u0,v1)],c,f,lw)
    text(12,33,'옆에서 본 모습 (앞쪽 옆판은 그리지 않음)',4.6,700)
    bx,by=W(-239,-5);tx,ty=W(214,-5);bot=by
    q=w(-150,bot);rect(q[0],q[1],420*k,100*k,'#bbb',.3,'#f5f5f5')
    text(w(190,0)[0],w(0,bot-55)[1],'책 (양쪽 발 밑에만)',3.4,400,MUTE,'middle')
    t0=w(-300,bot-100);line(t0[0],t0[1],w(330,0)[0],t0[1],MUTE,.4)
    poly([w(bx,by),w(tx,by),w(tx,ty)],'#8a7a50',.35,'#f6f1e2',True);q=w(-150,bot+60);rect(q[0],q[1],420*k,60*k,'#8a7a50',.35,'#ece4cc')
    S([(101,-5),(LIP,-5),(TIP,-5-BACK),(TOP(3),DEEP-LEAN(TOP(3))),(LIP,DEEP),(101,DEEP)],'#9fb0c8','#eef3fb',.3)
    box(END,PT,-5,0,'#333','#c9d0d6')
    for i in range(4): box(LOW,LIP if i==3 else LOW+205,GAP*i+10,GAP*i+15,'#777','#cfd6da')
    for i in range(4): S([(LOW,GAP*i),(LIP,GAP*i),(TOP(i),GAP*i-LEAN(TOP(i))),(TOP(i),GAP*i+5-LEAN(TOP(i))),(LIP,GAP*i+5),(LOW,GAP*i+5)],'#777','#ecd5a4',.3)
    a=math.atan2(81.6,123);c,q=math.cos(a),math.sin(a);S([(106,10),(106+148*c,10+148*q),(106+148*c-5*q,10+148*q+5*c),(106-5*q,10+5*c)],'#555','#fff');box(-60,100,5,10,'#b85f10','#fbe3cf');box(END,104,0,5,'#b85f10','#fbe3cf')
    def moon(v,t): S([(FLOOR+a*math.cos(rad(t))-b*math.sin(rad(t)),v+a*math.sin(rad(t))+b*math.cos(rad(t))) for a,b in MOON],RED,'#f6c9c2',.4)
    moon(HM['ax'][0],0);moon(HM['ax'][1],90)
    box(-186,-96,-155,-5,'#555','#fff');cu,cv=ARM['c'],-ARM['d'];mo=p(cu,cv);S([(cu-6,cv+6),(cu+6,cv+6),(cu+6,cv-17),(cu-6,cv-17)],'#444','#aab4ba')
    def arm(x,c,f,lw=.4,d=''): s,q=math.sin(rad(x)),math.cos(rad(x));S([(cu+a*q+b*s,cv-a*s+b*q) for a,b in PRONG],c,f,lw,d)
    for x in geo['ang'][:1]+geo['ang'][2:]+[ARM['off']]: arm(x,'#d9978c','none',.3,'1.5 1')
    arm(geo['ang'][1],RED,'#f6c9c2',.5)
    for n_,g in((1,268),(0,210)): poly([p(FLOOR+1,GAP*n_+6.4),p(LIP,GAP*n_+6.4),p(FLOOR+g,GAP*n_+6.4-(FLOOR+g-LIP)*BACK/(TIP-LIP))],SLIP,.7)
    line(*p(PHOTO[1],1.6),*p(PHOTO[1]+268,1.6),SLIP,1)
    for u in EYE[:2]: line(*p(u,-1),*p(u,DEEP+1),'#17a05e',.5,'1 .7')
    def tag(q,x,y,t,s='',c=INK):
        rt=x>q[0];line(*q,x,y-1.2,MUTE,.2);x+=1 if rt else -1;an='start' if rt else 'end';text(x,y,t,3.7,700,c,an)
        if s: text(x,y+4.3,s,3,400,MUTE,an)
    tag(p(TOP(3)-25,DEEP-20),66,48,'전표 칸 4개','입구 20 mm, 안쪽 5 mm');tag(p(EYE[0],DEEP+1),66,61,'빛 1','전표가 꽂혔는지 봄','#17a05e');tag(p(FLOOR+4,HM['ax'][1]+12),58,73,'반달 조각','축마다 2개. 4번 칸이 열린 모습',RED);tag(p(EYE[1],DEEP),52,85,'빛 2','전표가 지나가는지 봄','#17a05e');tag(p(150,37),52,97,'안내판');tag(p(40,10),52,107,'덮개');tag(p(PHOTO[1]+120,2),52,117,'전표','2번 사진 높이에서 멈춤',SLIP);tag(p(cu+10,cv+130),52,138,'사진 팔','점선: 1번, 3번, 숨은 위치',RED)
    tag(p(LIP+25,-1),180,68,'비탈','앞 칸일수록 짧음',"#a8741a");tag(p(FLOOR-8,HM['ax'][0]-10),172,90,'반달 조각','닫힌 모습',RED);tag(p(130,-3),172,106,'촬영 판');tag(mo,164,156,'서보 3');tag(w(230,bot+30),184,170,'발','');tag(w(120,40),164,144,'세모')
    # the four trays, shut and with one open; drawn upright
    text(12,204.5,'반달 조각이 여는 방법 (전표 칸을 세워서 그린 단면)',4.6,700);k2=.6
    for j,(x0,t,ang,free) in enumerate(((14,'모두 닫힘',(0,0),None),(80,'2번 칸만 열림',(90,0),1),(146,'1번 칸만 열림',(-90,0),0))):
        y0=248.5;V=lambda v,u:(x0+v*k2,y0-(u-FLOOR)*k2)
        def B(v0,v1,u0,u1,c,f,lw=.3): a=V(v0,u1);rect(a[0],a[1],(v1-v0)*k2,(u1-u0)*k2,c,lw,f)
        for a,b in((0,5),(10,30),(35,55),(60,80),(85,90)): B(a,b,LOW,FLOOR+40,'#777','#cfd6da')
        for v,g in zip(HM['ax'],ang):
            q=rad(g);poly([V(v+a*math.sin(q)+b*math.cos(q),FLOOR+a*math.cos(q)-b*math.sin(q)) for a,b in MOON],RED,.4,'#f6c9c2',True);circ(*V(v,FLOOR),ROD*k2,INK,.2,'#ecd5a4')
        for n in range(4):
            v=GAP*n+7.5;h=FLOOR;x=v-HM['ax'][n//2];g=ang[n//2]
            if n==free: u0,u1=FLOOR-34,FLOOR+22
            else: u0=FLOOR+(math.sqrt(HM['r']**2-x*x) if g else 0)+.8;u1=FLOOR+48
            line(*V(v,u0),*V(v,u1),SLIP,1)
            text(V(v,0)[0],y0-37,str(n+1),3.6,700,OK if n==free else INK,'middle')
        if free is not None: a=V(GAP*free+7.5,FLOOR-34);poly([(a[0]-1.6,a[1]-2.6),(a[0],a[1]+.6),(a[0]+1.6,a[1]-2.6)],SLIP,.6)
        text(x0+45*k2,y0+30,t,4.2,700,OK if free is not None else INK,'middle')
    para(12,285,'조각은 칸막이에 낸 홈으로 드나듭니다. 전표는 떨어질 때까지 양옆이 칸막이에 막혀 있습니다. 한 축에 딸린 두 칸은 함께 열릴 수 없습니다.',3.7,maxw=186)
if __name__=='__main__': draw()
