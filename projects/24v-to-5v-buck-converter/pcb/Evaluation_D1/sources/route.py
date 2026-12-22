import json,math,heapq,time
from pathlib import Path
import numpy as np
out=Path(__file__).parents[1];geo=json.loads((out/'sources/geometry.json').read_text());pads=geo['pads'];tracks=geo['tracks'];step=.05;NX=1601;NY=1101;layers=[0,6,2];routes=[]
def point(r,n):return next(p for p in pads if p['ref']==r and p['number']==str(n))
def key(p):return (round(p['x']/step),round(p['y']/step))
def paint_rect(a,box,inflate):
 x1,y1,x2,y2=box;ix1=max(0,math.floor((x1-inflate)/step));iy1=max(0,math.floor((y1-inflate)/step));ix2=min(NX,math.ceil((x2+inflate)/step)+1);iy2=min(NY,math.ceil((y2+inflate)/step)+1);a[iy1:iy2,ix1:ix2]=True
def paint_line(a,aa,bb,width):
 x1,y1=aa;x2,y2=bb;r=width/2
 ix1=max(0,math.floor((min(x1,x2)-r)/step));iy1=max(0,math.floor((min(y1,y2)-r)/step));ix2=min(NX,math.ceil((max(x1,x2)+r)/step)+1);iy2=min(NY,math.ceil((max(y1,y2)+r)/step)+1)
 X=np.arange(ix1,ix2)[None,:]*step;Y=np.arange(iy1,iy2)[:,None]*step;dx=x2-x1;dy=y2-y1;den=dx*dx+dy*dy
 t=np.clip(((X-x1)*dx+(Y-y1)*dy)/(den or 1),0,1);mask=(X-x1-t*dx)**2+(Y-y1-t*dy)**2<=(r+.012)**2;a[iy1:iy2,ix1:ix2]|=mask

def maps(net,width,kelvin=None):
 blocked=np.zeros((3,NY,NX),dtype=np.bool_);via=np.zeros((NY,NX),dtype=np.bool_)
 for p in pads:
  if p['ref'] in ['KELVIN_PLUS','KELVIN_MINUS','COMP_ESCAPE','FB_ESCAPE']:continue
  if p['net']==net and (not kelvin or (p['ref']=='R111' and p['number']==str(kelvin)) or (p['ref']=='U101' and p['number'] in ['11','12'])):continue
  # Every hole restricts all routing layers; surface lands restrict front only.
  ls=range(3) if p['through'] else [0]
  for l in ls:paint_rect(blocked[l],p['bbox'],width/2+.17)
  paint_rect(via,p['bbox'],.30+.17)
 for t in tracks:
  if t['net']==net:
   if kelvin and not t['via'] and t['w']>=1.0 and t['layer'] in layers:
    paint_line(blocked[layers.index(t['layer'])],t['a'],t['c'],t['w']+width+.34)
   if t['via']:paint_line(via,(t['x'],t['y']),(t['x'],t['y']),1.18)
   continue
  if t['via']:
   for l in range(3):paint_line(blocked[l],(t['x'],t['y']),(t['x'],t['y']),t['w']+width+.34)
   paint_line(via,(t['x'],t['y']),(t['x'],t['y']),t['w']+.6+.34)
  else:
   if t['layer'] in layers:paint_line(blocked[layers.index(t['layer'])],t['a'],t['c'],t['w']+width+.34)
   paint_line(via,t['a'],t['c'],t['w']+.6+.34)
 # A Kelvin sense trace contacts its selected shunt pad, not a power track.
 if kelvin:
  pp=point('R111',kelvin);x1,y1,x2,y2=pp['bbox']
  blocked[0,math.ceil(y1/step):math.floor(y2/step)+1,math.ceil(x1/step):math.floor(x2/step)+1]=False
 # Keep signal vias and tracks away from the switching power loop on every layer.
 if net not in ['/SW','/SW_BOOT'] and width<=.3:
  for l in range(3):paint_rect(blocked[l],[50.8,25.8,60.9,29.6],.2)
  paint_rect(via,[50.8,25.8,60.9,29.6],.3)
 # Keep tracks off board edges and away from mounting holes through geometry.
 blocked[:,:12,:]=True;blocked[:,-12:,:]=True;blocked[:,:,:12]=True;blocked[:,:,-12:]=True
 # Reuse existing same-net through-vias at their exact centers.
 for t in tracks:
  if t['via'] and t['net']==net:
   x,y=round(t['x']/step),round(t['y']/step)
   if not any(blocked[l,y,x] for l in range(3)):via[y,x]=False
 return blocked,via

def route(r1,p1,r2,p2,w=.2,front=False,kelvin=None):
 a=point(r1,p1);b=point(r2,p2);net=a['net'];assert net==b['net'],(r1,p1,r2,p2)
 if not net:return
 ax,ay=key(a);bx,by=key(b);blocked,vm=maps(net,w,kelvin)
 # Rounded pad centers remain inside pad copper. Both may connect at F or any layer if PTH.
 starts=[(ax,ay,l) for l in ([a['start_layer']] if 'start_layer' in a else range(3) if a['through'] and not front else [0])];goals={(bx,by,l) for l in (range(3) if b['through'] and not front else [0])}
 # Own footprints and own routes already clear; inspect impossible target rather than bulldozing.
 for x,y,l in starts+list(goals):
  if blocked[l,y,x]:print('BLOCKED END',r1,p1,r2,p2,net,x*step,y*step,l,flush=True);return False
 def h(x,y,l):return max(abs(x-bx),abs(y-by))+.4142*min(abs(x-bx),abs(y-by))+(0 if (l==0 or b['through']) else 35)
 q=[];dist={};prev={}
 for s in starts:dist[s]=0;heapq.heappush(q,(h(*s),0,s))
 finish=None;count=0;start=time.time();maxexpand=500000
 while q:
  _,g,s=heapq.heappop(q)
  if dist.get(s)!=g:continue
  if s in goals:finish=s;break
  x,y,l=s;count+=1
  if count>maxexpand:break
  for dx,dy,cost in [(1,0,1),(-1,0,1),(0,1,1),(0,-1,1),(1,1,1.4142),(1,-1,1.4142),(-1,1,1.4142),(-1,-1,1.4142)]:
   X=x+dx;Y=y+dy
   if X<1 or Y<1 or X>=NX-1 or Y>=NY-1 or blocked[l,Y,X]:continue
   if dx and dy and (blocked[l,y,X] or blocked[l,Y,x]):continue
   t=(X,Y,l);ng=g+cost*(1 if l==0 else 1.08)
   if ng<dist.get(t,1e99):dist[t]=ng;prev[t]=s;heapq.heappush(q,(ng+h(*t)*1.06,ng,t))
  # Full through-vias have clearance on every layer. Space via choices every 0.2mm for speed.
  if not front and (x%4==0 and y%4==0) and not vm[y,x]:
   for L in range(3):
    if L==l or blocked[L,y,x]:continue
    t=(x,y,L);ng=g+65
    if ng<dist.get(t,1e99):dist[t]=ng;prev[t]=s;heapq.heappush(q,(ng+h(*t)*1.06,ng,t))
 if finish is None:print('FAIL',r1,p1,r2,p2,net,count,flush=True);return False
 seq=[finish]
 while seq[-1] in prev:seq.append(prev[seq[-1]])
 seq.reverse();runs=[];cur=[seq[0]]
 for i in range(1,len(seq)):
  if seq[i][2]!=seq[i-1][2]:
   runs.append(cur);cur=[seq[i]];t={'via':True,'net':net,'x':seq[i][0]*step,'y':seq[i][1]*step,'w':.6};tracks.append(t);routes.append(t)
  else:cur.append(seq[i])
 runs.append(cur)
 for j,run in enumerate(runs):
  compact=[run[0]]
  for i in range(1,len(run)-1):
   if (run[i][0]-run[i-1][0],run[i][1]-run[i-1][1])!=(run[i+1][0]-run[i][0],run[i+1][1]-run[i][1]):compact.append(run[i])
  compact.append(run[-1]);pts=[(x*step,y*step) for x,y,l in compact]
  if j==0:pts[0]=(a['x'],a['y'])
  if j==len(runs)-1:pts[-1]=(b['x'],b['y'])
  for aa,bb in zip(pts,pts[1:]):
   if aa==bb:continue
   t={'via':False,'net':net,'a':aa,'c':bb,'w':w,'layer':layers[run[0][2]]};tracks.append(t);routes.append(t)
 print('ROUTED',r1,p1,r2,p2,net,'steps',len(seq),'search',count,'s',round(time.time()-start,2),flush=True);return True

plan=[
('KELVIN_PLUS',1,'R111',1,.18,False,1),('KELVIN_MINUS',1,'R111',2,.18,False,2),
('J101',1,'F101',1,1.5,True),('F101',2,'Q101','D',1.5,True),('Q101','D','CR101',1,1.5,True),
('CR101',1,'D102',1,1.2,True),('D102',1,'D102',2,.8,True),('D102','K','R115',1,1.5,True),
('Q101',1,'Q101',2,.8,True),('Q101',2,'Q101',3,.8,True),('Q101',2,'R114',1,1.2,True),
('R114',2,'L101',1,1.5,True),('R115',2,'R114',2,1.2,True),('R115',2,'C101',1,1.2,True),
('R103',2,'C102',1,.8,True),
('Q101',1,'D101',1,.3),('D101',1,'R102',1,.3),('Q101',4,'D101',2,.25),('D101',2,'R102',2,.25),('R102',2,'R101',1,.3),
('U101',19,'C106',1,.25),('U101',18,'C107',1,.2),('FB_ESCAPE',1,'R112',2,.2),('R112',2,'R113',1,.2),
('R112',1,'C109',1,.2),('COMP_ESCAPE',1,'R106',2,.2),('R106',1,'C107',1,.2),
('U101',9,'R104',2,.2),('R104',1,'C103',1,.2),('U101',8,'R105',2,.2),('U101',6,'R109',1,.2),
('R113',2,'C107',2,.25),('R108',1,'C107',2,.25),('R107',1,'R108',1,.25),
('R105',1,'R107',1,.25),('R109',2,'R105',1,.25),('TP1',1,'CR101',1,.4),('TP2',1,'L101',2,.4)
]
failed=[]
for args in plan:
 if not route(*args):failed.append(args)
(out/'sources/routes.json').write_text(json.dumps(routes))
(out/'checks/routing_failures.json').write_text(json.dumps(failed,indent=2))
print('FINISHED',len(routes),'objects; failed',failed,flush=True)
