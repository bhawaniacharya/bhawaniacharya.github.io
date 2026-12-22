"""Present Prototype B using the user's connected power-sheet layout.
Preserve every existing B component UUID and pin/net function for PCB parity.
"""
from cadutil import *
import copy,math
out=Path(__file__).resolve().parent.parent;stem='Power_Module_Prototype_B'
old=parse((out/'sources/connected_layout_template.kicad_sch').read_text())
b=parse((out/(stem+'.kicad_sch')).read_text());rootid=get(b,'uuid')[1]
bs={next(p[2] for p in kids(s,'property') if p[1]=='Reference'):s for s in kids(b,'symbol')}
blibs={s[1]:s for s in kids(get(b,'lib_symbols'),'symbol')}
olibs={s[1]:s for s in kids(get(old,'lib_symbols'),'symbol')}
refs={'J101':'J1','F101':'F1','CR101':'CR1','C101':'C12','L101':'L2','R103':'R7','C102':'C10','C103':'C1','C104':'C3','C105':'C2','U101':'U1','R106':'R1','R107':'R2','R108':'R3','R110':'R11','C106':'C4','C107':'C7','C108':'C8','L102':'L1','R111':'R4','R112':'R5','R113':'R6','C109':'C9','C110':'C13','C111':'C14','C112':'C15','C113':'C19','NT101':'NT1','TP1':'TP1','TP2':'TP2','TP3':'TP3'}
def props(s):return {str(p[1]):p for p in kids(s,'property')}
def cp(x):return copy.deepcopy(x)
# Use the earlier IC's connected-circuit pin arrangement, retaining B's electrical pin types.
icu=cp(next(s for s in olibs.values() if 'LM70880QRRXRQ1' in s[1]))
key='LM70880QRRXRQ1';icu[1]=Q('BenchPower:'+key)
ptype={str(get(p,'number')[1]):p[1] for p in walk(blibs['BenchPower:'+key]) if isinstance(p,list) and p and p[0]=='pin'}
for u in kids(icu,'symbol'):u[1]=Q(key+'_'+str(u[1]).rsplit('_',2)[1]+'_'+str(u[1]).rsplit('_',2)[2])
for p in walk(icu):
 if isinstance(p,list) and p and p[0]=='pin':p[1]=ptype[str(get(p,'number')[1])]
liblist=[cp(s) for s in kids(get(b,'lib_symbols'),'symbol') if s[1]!='BenchPower:'+key]+[icu]
root=['kicad_sch',cp(get(b,'version')),['generator',Q('eeschema')],['uuid',rootid],['paper',Q('A3')],cp(get(b,'title_block')),['lib_symbols']+liblist]
items={};powerpoints=[]
# Preserve the user's connected wire positions. Replace the front end and the erroneous C109 FB branch below.
for w in kids(old,'wire'):
 pts=get(w,'pts');a,c=[tuple(map(float,p[1:])) for p in pts[1:]]
 if max(a[0],c[0])<=182.88 and min(a[1],c[1])<130:continue
 if (a[0]==299.72 and a[1]>=149.86 and a[1]<=153.67) or (c[0]==299.72 and c[1]>=149.86 and c[1]<=153.67):continue
 if min(a[1],c[1])>210:continue
 root.append(cp(w))
for j in kids(old,'junction'):
 x,y=map(float,get(j,'at')[1:]);
 if x<=182.88 and y<130:continue
 if x==299.72 and y>=149.86:continue
 if y>210:continue
 root.append(cp(j))
attributes=json.loads((out/'sources/connected_reference.json').read_text())['symbol_attributes']
def instance(s,ref,x=None,y=None,a=None):
 s=cp(s);base=bs[ref];sp=props(s);bp=props(base)
 for attr,value in attributes[ref].items():
  if get(s,attr):get(s,attr)[1]=value
  else:s.append([attr,value])
 # Keep position and orientation from earlier drawing, but values and identity from B.
 if x is not None:get(s,'at')[:]=['at',str(x),str(y),str(a)]
 get(s,'lib_id')[1]=get(base,'lib_id')[1]
 get(s,'uuid')[1]=get(base,'uuid')[1]
 for prop in list(kids(s,'property')):s.remove(prop)
 xx,yy,ang=map(float,get(s,'at')[1:])
 for name,p in bp.items():
  q=cp(p)
  if x is None and name in sp and name in ['Reference','Value']:
   get(q,'at')[:]=cp(get(sp[name],'at'));q[2]=bp[name][2]
  elif name in ['Reference','Value']:
   get(q,'at')[:]=['at',str(xx+3),str(yy+(-1.3 if name=='Reference' else 1.3)),str(int(ang)%180)]
  else:get(q,'at')[:]=['at',str(xx),str(yy),'0']
  s.append(q)
 for p in list(kids(s,'instances'))+list(kids(s,'pin')):s.remove(p)
 for p in kids(base,'pin'):s.append(cp(p))
 s.append(['instances',['project',Q(stem),['path',Q('/'+str(rootid)),['reference',Q(ref)],['unit','1']]]])
 root.append(s);items[ref]=s;return s
for s in kids(old,'symbol'):
 ps=props(s);ref=str(ps['Reference'][2]);x,y,a=map(float,get(s,'at')[1:])
 if ref in refs:
  inst=instance(s,refs[ref])
  if ref=='CR101':
   get(inst,'at')[3]='270'
   for name,yy in [('Reference',100.33),('Value',102.87)]:
    pr=props(inst)[name];get(pr,'at')[:]=['at','46.99',str(yy),'90'];get(pr,'effects')[:]=['effects',['font',['size','1','1']],['justify','left']]
 elif ref in ['R104','R105','R109']:
  # Replace each zero-ohm option by a direct wire between its former terminals.
  pass
 elif ref.startswith('#PWR') and y<210 and not(x<=182.88 and y<130):
  val=str(ps['Value'][2]);powerpoints.append((x,y,'PGND' if val=='GND' else val))
def wire(a,c):
 if a==c:return
 root.append(['wire',['pts',['xy',str(a[0]),str(a[1])],['xy',str(c[0]),str(c[1])]],['stroke',['width','0'],['type','default']],['uuid',Q(uid('connected-wire-'+repr((a,c))))]])
def path(*pts):
 for a,c in zip(pts,pts[1:]):wire(a,c)
def junction(x,y):root.append(['junction',['at',str(x),str(y)],['diameter','0'],['color','0','0','0','0'],['uuid',Q(uid('connected-junction'+repr((x,y))))]])
def label(net,x,y,justify='left'):
 root.append(['label',Q(net),['at',str(x),str(y),'0'],['effects',['font',['size','0.9','0.9']],['justify',justify,'bottom']],['uuid',Q(uid('connected-label'+net+repr((x,y))))]])
def ground(x,y,net='PGND'):
 # A conventional ground glyph, with a local net label so original PCB net names stay identical.
 label(net,x,y)
 root.append(['polyline',['pts',['xy',str(x),str(y)],['xy',str(x),str(y+1.27)],['xy',str(x-1.27),str(y+1.27)],['xy',str(x+1.27),str(y+1.27)],['xy',str(x),str(y+2.54)],['xy',str(x-1.27),str(y+1.27)]],['stroke',['width','0.254'],['type','default']],['fill',['type','none']],['uuid',Q(uid('ground-glyph'+net+repr((x,y))))]])
def text(t,x,y,size=1.2):root.append(['text',Q(t),['at',str(x),str(y),'0'],['effects',['font',['size',str(size),str(size)]],['justify','left']],['uuid',Q(uid('connected-text'+t))]])
# Continuous input circuit: terminal -> fuse -> one diode -> input filter -> VIN pins.
d=instance(bs['D2'],'D2',60.96,86.36,180)
p=props(d)
for name,yy in [('Reference',81.28),('Value',83.82)]:get(p[name],'at')[:]=['at','60.96',str(yy),'0'];get(p[name],'effects')[:]=['effects',['font',['size','1','1']]]
path((25.4,59.69),(20.32,59.69),(20.32,86.36),(33.02,86.36))
path((25.4,62.23),(25.4,67.31));ground(25.4,67.31)
# F1 terminals are 33.02 and 40.64; diode terminals are 57.15 and 64.77.
for a,c in [((40.64,86.36),(43.18,86.36)),((43.18,86.36),(57.15,86.36)),((64.77,86.36),(86.36,86.36)),((86.36,86.36),(92.71,86.36))]:wire(a,c)
path((43.18,86.36),(43.18,97.79));path((43.18,105.41),(43.18,123.19))
path((86.36,86.36),(86.36,109.22));path((86.36,116.84),(86.36,123.19))
xs=[100.33,106.68,121.92,140.97,157.48,165.1,182.88]
for x,X in zip(xs,xs[1:]):wire((x,86.36),(X,86.36))
path((106.68,86.36),(106.68,93.98));path((106.68,101.6),(106.68,109.22));path((106.68,116.84),(106.68,123.19))
for x in [121.92,140.97,157.48]:
 path((x,86.36),(x,109.22));path((x,116.84),(x,123.19))
for x,X in zip([43.18,86.36,106.68,121.92,140.97],[86.36,106.68,121.92,140.97,157.48]):wire((x,123.19),(X,123.19))
path((121.92,123.19),(121.92,127));ground(121.92,127)
ys=[86.36,111.76,114.3,116.84,119.38,121.92,124.46,137.16]
for y,Y in zip(ys,ys[1:]):wire((182.88,y),(182.88,Y))
for x,y in [(43.18,86.36),(86.36,86.36),(106.68,86.36),(121.92,86.36),(140.97,86.36),(157.48,86.36),(165.1,86.36),(86.36,123.19),(106.68,123.19),(121.92,123.19),(140.97,123.19)]+[(182.88,y) for y in ys[1:-1]]:junction(x,y)
# The three former zero-ohm resistor locations.
wire((186.69,137.16),(194.31,137.16));wire((186.69,144.78),(194.31,144.78));wire((257.81,147.32),(265.43,147.32))
# C9 (earlier C109): output bypass, never connected to FB.
path((299.72,149.86),(299.72,153.67));ground(299.72,153.67)
# Standalone output terminal wired directly to the output bus.
j=instance(bs['J2'],'J2',396.24,127,0)
for name,yy in [('Reference',125.73),('Value',128.27)]:get(props(j)[name],'at')[:]=['at','399.24',str(yy),'0'];get(props(j)[name],'effects')[:]=['effects',['font',['size','1','1']],['justify','left']]
wire((381,127),(391.16,127));path((391.16,129.54),(391.16,137.16));ground(391.16,137.16)
# Preserve local analog/PGND labels from the earlier circuit, replacing power symbols graphically.
for x,y,net in powerpoints:ground(x,y,net)
for l in kids(old,'label'):
 x,y,a=map(float,get(l,'at')[1:])
 if str(l[1])=='AGND':label('AGND',x,y)
# Name signal rails once; most electrical paths are visibly connected wires.
anchors={'VIN_IN':(20.32,86.36),'VIN_FUSED':(43.18,86.36),'VIN_PROTECTED':(86.36,86.36),'VIN_FILTERED':(165.1,86.36),'DAMP':(106.68,105.41),'VOUT_5V1':(381,127),'SW':(265.43,127),'ISNS':(288.29,127),'CBOOT':(248.92,111.76),'BOOT_R':(260.35,111.76),'SW_BOOT':(260.35,121.92),'VCC':(166.37,132.08),'VDDA':(162.56,175.26),'CONFIG':(187.96,160.02),'RT':(194.31,182.88),'COMP':(180.34,154.94),'FB':(284.48,153.67)}
for net,(x,y) in anchors.items():label(net,x,y)
# Existing B flags and extra ground probe, placed near the connected circuit.
for ref,x,y,net in [('#FLG01',177.8,86.36,'VIN_FILTERED'),('#FLG02',121.92,123.19,'PGND'),('#FLG03',266.7,187.96,'AGND')]:
 s=instance(bs[ref],ref,x,y,0);wire((x,y),(x,y))
 if ref=='#FLG01':junction(x,y)
# TP4 shares the explicit return of the output terminal.
s=instance(bs['TP4'],'TP4',391.16,143.51,0)
# TestPoint pin 1 is at the symbol origin; wire up to the output return.
wire((391.16,137.16),(391.16,143.51))
# Hide redundant probe values, and keep flag metadata beside their relocated symbol.
for ref,sym in items.items():
 ps=props(sym);xx,yy,ang=map(float,get(sym,'at')[1:])
 if ref.startswith('#'):
  for name in ['Reference','Value']:
   eff=get(ps[name],'effects')
   for h in list(kids(eff,'hide')):eff.remove(h)
   eff.append(['hide','yes'])
 if ref.startswith('TP'):
  get(ps['Value'],'effects').append(['hide','yes'])
  get(ps['Reference'],'at')[:]=['at',str(xx+3.81),str(yy+(5.08 if ang==180 else -3.81)),str(int(ang)%180)]
  get(ps['Reference'],'effects')[:]=['effects',['font',['size','1','1']],['justify','left']]
# Clear typography around the connected passive branches.
for ref in ['R5','R6','R3','R7']:
 sym=items[ref];xx,yy,ang=map(float,get(sym,'at')[1:]);ps=props(sym)
 for name,dy in [('Reference',-1.27),('Value',1.27)]:
  get(ps[name],'at')[:]=['at',str(xx+3.0),str(yy+dy),str(int(ang)%180)]
  get(ps[name],'effects')[:]=['effects',['font',['size','1','1']],['justify','left']]
for ref in ['R3','R7']:
 ps=props(items[ref]);get(ps['Value'],'effects')[:]=['effects',['font',['size','1','1']],['justify','right']]
for ref in ['R5','R6']:
 sym=items[ref];xx,yy,ang=map(float,get(sym,'at')[1:]);pr=props(sym)['Value']
 get(pr,'at')[:]=['at',str(xx-3),str(yy+(-1.27 if ref=='R5' else 1.27)),'0']
# Restore all intended NC markers (U1 PG, U1 NC, diode unused third terminal).
for ref in ['U1','D2']:
 s=items[ref];lib=next(a for a in liblist if a[1]==get(s,'lib_id')[1]);x,y,ang=map(float,get(s,'at')[1:]);r=math.radians(ang)
 for pin in walk(lib):
  if isinstance(pin,list) and pin and pin[0]=='pin' and ((ref=='U1' and str(get(pin,'number')[1]) in ['7','10']) or (ref=='D2' and str(get(pin,'number')[1])=='3')):
   px,py,pa=map(float,get(pin,'at')[1:]);X=x+px*math.cos(r)-py*math.sin(r);Y=y-px*math.sin(r)-py*math.cos(r)
   root.append(['no_connect',['at',str(round(X,4)),str(round(Y,4))],['uuid',Q(uid('connected-nc'+ref+str(get(pin,'number')[1])))]] )
text('POWER MODULE PROTOTYPE B - CONNECTED CIRCUIT',20.32,25.4,2)
text('Input protection and filter',20.32,48.26,1.4)
text('LM70880-Q1 buck converter and output stage',195.58,99.06,1.4)
text('D2: one series Schottky diode. Anode toward fuse; cathode/tab toward filter.',20.32,139.7)
text('R1 = 100k to VDDA selects internal compensation. C9 returns to PGND.',20.32,146.05)
text('NT1 joins quiet AGND to PGND at the controller. All component values and PCB connections retained.',20.32,207.01)
text('Bench prototype: 18-32 V input; 5.106 V nominal output; 5 A target. Static CAD checks do not replace powered testing.',20.32,218.44)
# Remove exact duplicate wire and label primitives.
seen=set()
for el in list(root):
 if not isinstance(el,list) or not el or el[0] not in ['wire','label','junction']:continue
 if el[0]=='wire':k=('wire',tuple(sorted(tuple(p[1:]) for p in get(el,'pts')[1:])))
 elif el[0]=='label':k=('label',str(el[1]),tuple(get(el,'at')[1:]))
 else:k=('junction',tuple(get(el,'at')[1:]))
 if k in seen:root.remove(el)
 else:seen.add(k)
(out/(stem+'.kicad_sch')).write_text(dump(root)+'\n')
# Match the embedded IC drawing in the project-local symbol library.
lib=parse((out/'libraries/BenchPower.kicad_sym').read_text())
for sym in list(kids(lib,'symbol')):
 if sym[1]==key:lib.remove(sym)
c=cp(icu);c[1]=Q(key);lib.append(c);(out/'libraries/BenchPower.kicad_sym').write_text(dump(lib)+'\n')
print('Connected schematic:',len(items),'symbols,',len(kids(root,'wire')),'wires')
