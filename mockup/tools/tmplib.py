import math
rad=math.radians
INK,MUTE,CUT,G,LITE,SL='#111','#666','#d8402a','#e3e3e3','#f3f3f3','#e8842c'
pages=[];o=[]
def el(s): o.append(s)
def text(x,y,t,size=4,w=400,col=INK,a='start',rot=0): el(f'<text x="{x:.2f}" y="{y:.2f}" font-size="{size}" font-weight="{w}" fill="{col}" text-anchor="{a}"'+(f' transform="rotate({rot} {x:.2f} {y:.2f})"' if rot else '')+f'>{t}</text>')
def line(x1,y1,x2,y2,col=INK,w=.3,d=''): el(f'<line x1="{x1:.2f}" y1="{y1:.2f}" x2="{x2:.2f}" y2="{y2:.2f}" stroke="{col}" stroke-width="{w}"'+(f' stroke-dasharray="{d}"' if d else '')+'/>')
def rect(x,y,w,h,col=CUT,sw=.35,f='none',d=''): el(f'<rect x="{x:.2f}" y="{y:.2f}" width="{w:.2f}" height="{h:.2f}" fill="{f}" stroke="{col}" stroke-width="{sw}"'+(f' stroke-dasharray="{d}"' if d else '')+'/>')
def circ(x,y,r,col=CUT,sw=.35,f='none',d=''): el(f'<circle cx="{x:.2f}" cy="{y:.2f}" r="{r}" fill="{f}" stroke="{col}" stroke-width="{sw}"'+(f' stroke-dasharray="{d}"' if d else '')+'/>')
def poly(p,col=INK,w=.3,f='none',close=False,d=''): el(f'<{"polygon" if close else "polyline"} points="'+' '.join(f'{x:.3f},{y:.3f}' for x,y in p)+f'" fill="{f}" stroke="{col}" stroke-width="{w}" stroke-linejoin="round"'+(f' stroke-dasharray="{d}"' if d else '')+'/>')
def width(s,size): return sum(size*(.3 if c==' ' else .55 if ord(c)<128 else .9) for c in s)
def para(x,y,t,size=3.9,w=400,col=INK,maxw=168,gap=None):             # wrapped text, returns the next y
    gap=gap or size*1.45;ind=0;cur=''
    for word in t.split(' '):
        if cur and width(cur+' '+word,size)>maxw-ind: text(x+ind,y,cur,size,w,col);y+=gap;cur=word;ind=size*1.15 if t.split(' ')[0][-1:]==')' else 0
        else: cur=(cur+' '+word) if cur else word
    text(x+ind,y,cur,size,w,col);return y+gap
def steps(y,items):
    for s in items:
        if s.split(' ')[0][-1:]==')': y=para(14,y,s)+1.4
        else: y=para(14,y+2,s,4.8,700)+1.2
    return y
def head(n,t,sub):
    text(12,16,f'{n}. {t}',6.5,700);text(12,23,sub,3.6,400,MUTE)
def scale():
    line(12,287,62,287,INK,.4);line(12,284.5,12,289.5,INK,.4);line(62,284.5,62,289.5,INK,.4);text(65,288.3,'이 선이 정확히 50 mm여야 합니다. 인쇄할 때 "실제 크기(100%)"를 고르세요.',3.4)
def page(): 
    global o; pages.append(''.join(o)); o=[]
