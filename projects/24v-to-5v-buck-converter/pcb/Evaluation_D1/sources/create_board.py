from pathlib import Path
import sys,json,math,xml.etree.ElementTree as ET
import pcbnew as pcb
B=Path(__file__).parents[1];sys.path.insert(0,str(B))
from cadutil import *
stem='Power_Evaluation';pro=B/(stem+'.kicad_pro');saved=pro.read_text()
sch=parse((B/(stem+'.kicad_sch')).read_text());rootid=get(sch,'uuid')[1]
syms={next(p[2] for p in kids(s,'property') if p[1]=='Reference'):s for s in kids(sch,'symbol')}
# Assembly outlines belong on F.Fab; synchronize this project-local library change.
for p in (B/'libraries/CANHat_RevC.pretty').glob('*.kicad_mod'):
 a=parse(p.read_text())
 for z in walk(a):
  if z and z[0]=='layer' and z[1]=='F.SilkS':z[1]=Q('F.Fab')
 p.write_text(dump(a)+'\n')
nl=ET.parse(B/'checks/netlist.xml').getroot();node_net={}
for net in nl.find('nets'):
 for node in net.findall('node'):node_net[(node.get('ref'),node.get('pin'))]=net.get('name')
b=pcb.BOARD();b.SetCopperLayerCount(4);b.SetFileName(str(B/(stem+'.kicad_pcb')))
b.GetDesignSettings().m_MinClearance=pcb.FromMM(.15);b.GetDesignSettings().m_TrackMinWidth=pcb.FromMM(.18)
N={};F={}
def v(x,y):return pcb.VECTOR2I(pcb.FromMM(x),pcb.FromMM(y))
for name in sorted(set(node_net.values())):
 n=pcb.NETINFO_ITEM(b,name,len(N)+1);b.Add(n);N[name]=n
pos={
 'J101':(6,17,270),'F101':(13,12,0),'CR101':(18,31.5,90),
 'Q101':(25,13,180),'D101':(29,18,0),'R102':(29,24,0),'R101':(27,27,0),
 'R114':(36,13,0),'D102':(28.3,33,90),'R115':(36,37,0),
 'C101':(20,47.5,0),'L101':(46,12,0),'R103':(34.5,47.5,0),'C102':(42,47.5,0),
 'C103':(43.8,20.5,0),'C104':(51.7,20.5,180),'C105':(46.45,25,0),
 'U101':(47,30,0),'R110':(41,29.25,270),'C108':(41,31.8,0),
 'R109':(41.5,33.5,0),'R105':(41.5,35.6,0),'R104':(44.2,35.5,90),
 'R107':(47.5,36.5,90),'R108':(49,38.5,90),'R106':(45.9,39,90),
 'C106':(53.5,34.1,0),'C107':(51,36.8,90),'NT101':(50.8,32.15,0),
 'R112':(55,36.2,180),'R113':(55,38.2,0),
 'L102':(57,28,0),'R111':(65.2,28,0),
 'C109':(66,35,0),'C111':(66,39.5,0),'C112':(72,35,0),'C113':(72,39.5,0),'C110':(73,44,0),
 'J102':(75,29,90),'TP1':(7,32,0),'TP2':(55,14,0),'TP3':(76,39.5,0),'TP4':(76,45,0)
}
for c in nl.find('components'):
 ref=c.get('ref');fp=c.findtext('footprint');lib,name=fp.split(':');s=syms[ref]
 f=pcb.FootprintLoad(str(B/'libraries'/f'{lib}.pretty'),name);assert f,ref
 f.SetReference(ref);f.SetValue(c.findtext('value'));f.SetFPIDAsString(fp)
 f.SetPath(pcb.KIID_PATH('/'+rootid+'/'+get(s,'uuid')[1]));f.SetDNP(get(s,'dnp')[1]=='yes')
 f.SetAttributes(f.GetAttributes() & ~pcb.FP_EXCLUDE_FROM_BOM)
 for p in kids(s,'property'):
  if p[1] in ['Reference','Value','Footprint']:continue
  field=next((z for z in f.GetFields() if z.GetName()==str(p[1])),None)
  if field is None:
   field=pcb.PCB_FIELD(f,pcb.FIELD_T_USER);field.SetName(str(p[1]));f.Add(field)
  field.SetText(str(p[2]));field.SetVisible(False)
 b.Add(f);x,y,rot=pos[ref];f.SetOrientationDegrees(rot);f.SetPosition(v(x,y));f.Value().SetVisible(False)
 f.Reference().SetPosition(v(x,y-2));f.Reference().SetLayer(pcb.F_Fab);f.Reference().SetTextAngle(pcb.EDA_ANGLE(0,pcb.DEGREES_T));f.Reference().SetTextSize(v(.8,.8));f.Reference().SetTextThickness(pcb.FromMM(.12))
 for g in f.GraphicalItems():
  if g.GetLayer()==pcb.F_SilkS:g.SetLayer(pcb.F_Fab)
 for p in f.Pads():
  if (ref,p.GetNumber()) in node_net:p.SetNet(N[node_net[(ref,p.GetNumber())]])
 F[ref]=f
for i,(x,y) in enumerate([(4,4),(76,4),(4,51),(76,51)],1):
 f=pcb.FootprintLoad('/Applications/KiCad/KiCad.app/Contents/SharedSupport/footprints/MountingHole.pretty','MountingHole_3.2mm_M3');f.SetReference('H'+str(i));f.SetPosition(v(x,y));f.SetAttributes(pcb.FP_EXCLUDE_FROM_BOM|pcb.FP_EXCLUDE_FROM_POS_FILES|pcb.FP_BOARD_ONLY);b.Add(f);f.Reference().SetVisible(False);f.Value().SetVisible(False)
for a,c in [((0,0),(80,0)),((80,0),(80,55)),((80,55),(0,55)),((0,55),(0,0))]:
 z=pcb.PCB_SHAPE();z.SetShape(pcb.SHAPE_T_SEGMENT);z.SetStart(v(*a));z.SetEnd(v(*c));z.SetWidth(pcb.FromMM(.05));z.SetLayer(pcb.Edge_Cuts);b.Add(z)
def pad(r,n):return next(p for p in F[r].Pads() if p.GetNumber()==str(n))
def xy(p):return (round(pcb.ToMM(p.GetPosition().x),5),round(pcb.ToMM(p.GetPosition().y),5))
def track(net,points,w=.25,layer=pcb.F_Cu):
 for a,c in zip(points,points[1:]):
  if a==c:continue
  t=pcb.PCB_TRACK(b);t.SetStart(v(*a));t.SetEnd(v(*c));t.SetWidth(pcb.FromMM(w));t.SetLayer(layer);t.SetNet(N[net]);b.Add(t)
def via(net,x,y,diam=.6,drill=.3):
 z=pcb.PCB_VIA(b);z.SetPosition(v(x,y));z.SetWidth(pcb.FromMM(diam));z.SetDrill(pcb.FromMM(drill));z.SetViaType(pcb.VIATYPE_THROUGH);z.SetLayerPair(pcb.F_Cu,pcb.B_Cu);z.SetNet(N[net]);b.Add(z)
def connect(r,n,R,m,w=.25,points=[],layer=pcb.F_Cu):
 p=pad(r,n);q=pad(R,m);assert p.GetNetname()==q.GetNetname(),(r,n,R,m)
 track(p.GetNetname(),[xy(p)]+points+[xy(q)],w,layer)
def escape(r,n,p,w=.25):
 q=pad(r,n);track(q.GetNetname(),[xy(q),p],w);via(q.GetNetname(),*p)
# Short, wide switching power path. Keep this on the component side.
connect('U101',20,'L102',1,1.3,[(52,29.25),(53.25,28)])
connect('L102',2,'R111',1,2.5)
connect('R111',2,'J102',1,3.0,[(74,28)])
# Output capacitor bank: connect each positive land without crossing its grounded mate.
connect('R111',2,'C112',1,1.5,[(70.525,30),(70.525,33)])
connect('C112',1,'C113',1,1.5)
connect('R111',2,'C109',1,1.5,[(68.86,31.5),(64.525,31.5)])
connect('C109',1,'C111',1,1.5)
connect('C113',1,'C110',1,1.0,[(70.525,42.5)])
connect('J102',1,'TP3',1,.5,[(77.8,31.8),(77.8,39.5)])
# VIN distribution uses an inner-layer branch so the input and output of L101 never cross.
escape('L101',2,(50.3,12),1.2)
escape('C103',1,(39.6,20.5),1.2)
escape('C104',1,(55.9,20.5),1.2)
net=pad('L101',2).GetNetname()
for x,y in [(50.3,12),(39.6,20.5),(55.9,20.5)]:
 via(net,x,y+.8);track(net,[(x,y),(x,y+.8)],1.2);track(net,[(x,y),(x,y+.8)],1.2,pcb.In2_Cu)
track(net,[(50.3,12),(55.9,17.6),(55.9,20.5)],1.2,pcb.In2_Cu)
track(net,[(50.3,12),(39.6,12),(39.6,20.5)],1.2,pcb.In2_Cu)
escape('R103',1,(30.4,47.5),.8)
track(net,[(39.6,20.5),(37.5,22.6),(37.5,40.4),(30.4,47.5)],.8,pcb.In2_Cu)
# Local high-frequency input loops, reinforced by F.Cu ground and the In1 ground plane.
connect('C103',1,'U101',1,1.0,[(42,23.5),(43,26.8)])
connect('C105',1,'U101',27,.3,[(46,26.0)])
connect('U101',1,'U101',2,.25)
connect('U101',2,'U101',3,.25)
connect('U101',27,'U101',28,.25);connect('U101',28,'U101',29,.25)
# C104 is a second local bulk ceramic; its return has a direct plane-via connection.
# Bootstrap is routed to SW4 alone (connected inside U101 to the switching node).
connect('U101',4,'R110',1,.2,[(42.5,29.75)])
connect('R110',2,'C108',1,.2)
connect('C108',2,'U101',5,.2,[(43,31.8)])
# Close analog-ground tie at the AGND pin; it is the only AGND/GND copper bridge.
connect('U101',17,'NT101',1,.25)
escape('NT101',2,(51.05,32.8),.3)
connect('NT101',1,'C107',2,.25,[(50.2,32.5),(50.2,35.225)])
# Fan out the fine-pitch bottom row before routing; use separate inner-layer Kelvin traces.
escapes={'KELVIN_PLUS':('U101',11,(46,34)), 'KELVIN_MINUS':('U101',12,(47,34)),
         'COMP_ESCAPE':('U101',15,(48.5,34)), 'FB_ESCAPE':('U101',16,(49.2,33.6))}
for key,(r,n,p) in escapes.items():
 q=pad(r,n);track(q.GetNetname(),[xy(q),p],.18);via(q.GetNetname(),*p,.45,.2)
connect('U101',13,'R107',2,.18)
connect('U101',14,'R108',2,.18,[(48,34.7),(49,35.7)])
# Avoid open vias in passive solder lands. U101's specified via-in-pad array is separate.
gndescape={'C103':(46.35,24.1),'C104':(49.15,24.1),'C105':(47.275,25.8),
 'C106':(55.5,34.1),'C109':(68.5,35),'C111':(68.5,39.5),'C112':(73.5,35),'C113':(73.5,39.5),'C110':(74.65,44),
 'CR101':(18,20.5),'R101':(30,27),'TP4':(77.4,45)}
for r,p in gndescape.items():
 q=next(pad for pad in F[r].Pads() if pad.GetNetname()=='GND');track('GND',[xy(q),p],.4 if r.startswith('R') else .7);via('GND',*p)
for n in [23,24,25,26]:
 x,y=xy(pad('U101',n));track('GND',[(x,y),(x,y-.75)],.25);via('GND',x,y-.75,.45,.2)
# Extra ground stitching and output-return reinforcement will be checked against actual copper by DRC.
for x,y in [(58,34),(58,39),(59,44),(62,44),(65,46),(70,47),(72,24),(76,19),(10,39),(10,44),(30,38),(20,7),(59,19)]:via('GND',x,y)
def zone(net,layer,pts,priority=0):
 z=pcb.ZONE(b);z.SetLayer(layer);z.SetNet(N[net]);z.SetAssignedPriority(priority);z.SetLocalClearance(pcb.FromMM(.2));z.SetThermalReliefGap(pcb.FromMM(.3));z.SetThermalReliefSpokeWidth(pcb.FromMM(.4));z.SetPadConnection(pcb.ZONE_CONNECTION_FULL);z.SetMinThickness(pcb.FromMM(.15));o=z.Outline();o.NewOutline()
 for x,y in pts:o.Append(pcb.FromMM(x),pcb.FromMM(y))
 b.Add(z)
for layer in [pcb.F_Cu,pcb.In1_Cu,pcb.B_Cu]:zone('GND',layer,[(.5,.5),(79.5,.5),(79.5,54.5),(.5,54.5)])
# Give the local ground plane broad low-impedance returns; quiet AGND will be routed separately.
def text(s,x,y,size=1,layer=pcb.F_SilkS):
 t=pcb.PCB_TEXT(b);t.SetText(s);t.SetPosition(v(x,y));t.SetTextSize(v(size,size));t.SetTextThickness(pcb.FromMM(.15));t.SetLayer(layer);b.Add(t)
text('POWER EVAL D1  |  5.1 V',49,4,1.15)
text('24 V BENCH INPUT',16,4,0.85)
text('R114 MOS / R115 DIODE',25,53,.8)
text('FIT ONE LINK - POWER OFF TO CHANGE',53,53.3,.8)
text('IN +',5.5,12.7,.85);text('GND',5.5,26.8,.85)
text('OUT +',75,32.8,.85);text('GND',75,20,.85)
pcb.SaveBoard(str(B/(stem+'.kicad_pcb')),b);pro.write_text(saved)
# Geometry for constrained signal routing. In1.Cu remains an uninterrupted reference plane.
geo={'pads':[],'tracks':[],'width':80,'height':55,'layers':[pcb.F_Cu,pcb.In2_Cu,pcb.B_Cu]}
for f in b.GetFootprints():
 for p in f.Pads():
  if not (p.IsOnLayer(pcb.F_Cu) or p.IsOnLayer(pcb.B_Cu)):continue
  box=p.GetBoundingBox();geo['pads'].append({'ref':f.GetReference(),'number':p.GetNumber(),'net':p.GetNetname(),'x':pcb.ToMM(p.GetPosition().x),'y':pcb.ToMM(p.GetPosition().y),'bbox':[pcb.ToMM(box.GetX()),pcb.ToMM(box.GetY()),pcb.ToMM(box.GetRight()),pcb.ToMM(box.GetBottom())],'through':p.GetAttribute()!=pcb.PAD_ATTRIB_SMD,'shape':int(p.GetShape())})
for t in b.GetTracks():
 if isinstance(t,pcb.PCB_VIA):geo['tracks'].append({'via':True,'net':t.GetNetname(),'x':pcb.ToMM(t.GetPosition().x),'y':pcb.ToMM(t.GetPosition().y),'w':pcb.ToMM(t.GetWidth(pcb.F_Cu))})
 else:geo['tracks'].append({'via':False,'net':t.GetNetname(),'a':[pcb.ToMM(t.GetStart().x),pcb.ToMM(t.GetStart().y)],'c':[pcb.ToMM(t.GetEnd().x),pcb.ToMM(t.GetEnd().y)],'w':pcb.ToMM(t.GetWidth()),'layer':int(t.GetLayer())})
for key,(r,n,(x,y)) in escapes.items():
 geo['pads'].append({'ref':key,'number':'1','net':pad(r,n).GetNetname(),'x':x,'y':y,'bbox':[x-.225,y-.225,x+.225,y+.225],'through':True,'shape':0,'start_layer':1})
(B/'sources/geometry.json').write_text(json.dumps(geo));(B/'sources/placement.json').write_text(json.dumps(pos,indent=2))
print('Created board:',len(F),'electrical footprints, 4 mounting holes,',len(list(b.GetTracks())),'initial copper items')
