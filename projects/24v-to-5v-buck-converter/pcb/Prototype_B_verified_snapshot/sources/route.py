import json,math,heapq,time
from pathlib import Path
import numpy as np
out=Path(__file__).resolve().parent.parent;geo=json.loads((out/'sources/geometry.json').read_text());pads=geo['pads'];tracks=geo['tracks'];step=.05;NX=1761;NY=1121;layers=[0,2,6];routes=[]
def point(r,n):return next(p for p in pads if p['ref']==r and p['number']==str(n))
def key(p):return (round(p['x']/step),round(p['y']/step))
def paint_rect(a,box,inflate):
 x1,y1,x2,y2=box;ix1=max(0,math.floor((x1-inflate)/step));iy1=max(0,math.floor((y1-inflate)/step));ix2=min(NX,math.ceil((x2+inflate)/step)+1);iy2=min(NY,math.ceil((y2+inflate)/step)+1);a[iy1:iy2,ix1:ix2]=True
def paint_line(a,aa,bb,width):
 x1,y1=aa;x2,y2=bb;r=width/2
 ix1=max(0,math.floor((min(x1,x2)-r)/step));iy1=max(0,math.floor((min(y1,y2)-r)/step));ix2=min(NX,math.ceil((max(x1,x2)+r)/step)+1);iy2=min(NY,math.ceil((max(y1,y2)+r)/step)+1)
 X=np.arange(ix1,ix2)[None,:]*step;Y=np.arange(iy1,iy2)[:,None]*step;dx=x2-x1;dy=y2-y1;den=dx*dx+dy*dy
 t=np.clip(((X-x1)*dx+(Y-y1)*dy)/(den or 1),0,1);mask=(X-x1-t*dx)**2+(Y-y1-t*dy)**2<=(r+.012)**2;a[iy1:iy2,ix1:ix2]|=mask

def maps(net,width):
 blocked=np.zeros((3,NY,NX),dtype=np.bool_);via=np.zeros((NY,NX),dtype=np.bool_)
 for p in pads:
  if p['net']==net:continue
  # Every hole restricts all routing layers; surface lands restrict front only.
  ls=range(3) if p['through'] else [0]
  for l in ls:paint_rect(blocked[l],p['bbox'],width/2+.17)
  paint_rect(via,p['bbox'],.30+.17)
 for t in tracks:
  if t['net']==net:continue
  if t['via']:
   for l in range(3):paint_line(blocked[l],(t['x'],t['y']),(t['x'],t['y']),t['w']+width+.34)
   paint_line(via,(t['x'],t['y']),(t['x'],t['y']),t['w']+.6+.34)
  else:
   if t['layer'] in layers:paint_line(blocked[layers.index(t['layer'])],t['a'],t['c'],t['w']+width+.34)
   paint_line(via,t['a'],t['c'],t['w']+.6+.34)
 # Keep tracks off board edges and away from mounting holes through geometry.
 blocked[:,:12,:]=True;blocked[:,-12:,:]=True;blocked[:,:,:12]=True;blocked[:,:,-12:]=True
 return blocked,via

def route(r1,p1,r2,p2,w=.2):
 a=point(r1,p1);b=point(r2,p2);net=a['net'];assert net==b['net'],(r1,p1,r2,p2)
 if not net:return
 ax,ay=key(a);bx,by=key(b);blocked,vm=maps(net,w)
 # Rounded pad centers remain inside pad copper. Both may connect at F or any layer if PTH.
 starts=[(ax,ay,l) for l in (range(3) if a['through'] else [0])];goals={(bx,by,l) for l in (range(3) if b['through'] else [0])}
 # Own footprints and own routes already clear; inspect impossible target rather than bulldozing.
 for x,y,l in starts+list(goals):
  if blocked[l,y,x]:print('BLOCKED END',r1,p1,r2,p2,net,x*step,y*step,l,flush=True);return False
 def h(x,y,l):return max(abs(x-bx),abs(y-by))+.4142*min(abs(x-bx),abs(y-by))+(0 if (l==0 or b['through']) else 35)
 q=[];dist={};prev={}
 for s in starts:dist[s]=0;heapq.heappush(q,(h(*s),0,s))
 finish=None;count=0;start=time.time();maxexpand=180000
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
  if (x%4==0 and y%4==0) and not vm[y,x]:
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
# Explicit routes preserve Kelvin sensing at the resistor pads.
plan=[('U1', 19, 'C4', 1, 0.25), ('U1', 18, 'C7', 1, 0.2), ('U1', 13, 'R2', 2, 0.2), ('U1', 16, 'R5', 1, 0.2), ('R5', 1, 'R6', 2, 0.2), ('R1', 1, 'C7', 1, 0.2), ('U1', 11, 'R4', 1, 0.2), ('U1', 12, 'R4', 2, 0.2), ('R5', 2, 'R4', 2, 0.2), ('U1', 6, 'U1', 8, 0.2), ('U1', 8, 'NT1', 1, 0.25), ('R2', 1, 'R3', 1, 0.25), ('R3', 1, 'R6', 1, 0.25), ('R6', 1, 'C7', 2, 0.25), ('C7', 2, 'NT1', 1, 0.25), ('U1', 3, 'U1', 2, 0.25), ('U1', 9, 'U1', 3, 0.2), ('R7', 2, 'L2', 2, 0.8), ('TP2', 1, 'C1', 1, 0.4), ('C1', 1, 'C3', 1, 1), ('R4', 2, 'C9', 1, 1.5), ('C9', 1, 'C13', 1, 1.2), ('C9', 1, 'C14', 1, 1.2), ('C14', 1, 'C15', 1, 1.2), ('C15', 1, 'TP3', 1, 0.4), ('C15', 1, 'C19', 1, 1.2), ('D2', 2, 'L2', 1, 1.5), ('D2', 2, 'C12', 1, 1), ('F1', 2, 'D2', 1, 1.5), ('F1', 2, 'CR1', 1, 1.5), ('R7', 1, 'C10', 1, 0.8), ('J1', 1, 'F1', 1, 1.5), ('J1', 1, 'TP1', 1, 0.4)]
failed=[]
for a in plan:
 if not route(*a):failed.append(a)
(out/'sources/routes.json').write_text(json.dumps(routes));(out/'routing_failures.json').write_text(json.dumps(failed));print('FINISHED',len(routes),'objects','failed',failed)
