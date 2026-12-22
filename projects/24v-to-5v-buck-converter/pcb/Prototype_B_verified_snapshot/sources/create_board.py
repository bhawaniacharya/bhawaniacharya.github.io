import pcbnew as pcb,wx,json,math
from pathlib import Path
from cadutil import *
# No GUI required for pcbnew file generation
out=Path(__file__).resolve().parent.parent;stem='Power_Module_Prototype_B'
b=pcb.BOARD();b.SetCopperLayerCount(4);b.SetFileName(str(out/f'{stem}.kicad_pcb'))
b.GetDesignSettings().m_MinClearance=pcb.FromMM(.15);b.GetDesignSettings().m_TrackMinWidth=pcb.FromMM(.18)
parts=json.loads((out/'sources/parts.json').read_text());N={};F={}
def v(x,y):return pcb.VECTOR2I(pcb.FromMM(x),pcb.FromMM(y))
for n in sorted({n for p in parts for n in p['nets'].values() if n}):
 N[n]=pcb.NETINFO_ITEM(b,'/'+n,len(N)+1);b.Add(N[n])
# Compact power stage; connector/current path left to right; controls below IC.
pos={
'J1':(7,19,270),'F1':(12,8,0),'CR1':(17,39,90),'D2':(26,19,0),
'C12':(32,9,0),'L2':(37,19,0),'R7':(39,29,90),'C10':(32,44,0),
'U1':(48,25,0),'C2':(47.45,19.9,0),'C18':(47.45,21.1,0),
'C1':(45.2,12.0,0),'C3':(54.2,12.0,180),'C16':(44.8,13.5,0),'C17':(50.2,13.5,180),
'R11':(43.25,24.35,270),'C8':(43.25,26.2,270),
'L1':(57.6,21,0),'R4':(66.3,21,0),
'C9':(69,29,0),'C13':(69,33.5,0),'C14':(75,30.5,0),'C15':(75,35,0),'C19':(75,39.5,0),
'J2':(81,25,90),'C4':(53.3,26.3,0),'C7':(52.3,30.2,0),'NT1':(51.8,27.8,0),
'R2':(48.5,31.3,90),'R3':(49.9,32.4,90),'R1':(51.3,33.5,90),'C6':(51.3,36,90),'C5':(53,33.5,90),
'R5':(55.0,32.2,90),'R6':(55.0,34.7,90),
'TP1':(6,29,0),'TP2':(41,7,0),'TP3':(80,34,0),'TP4':(80,39,0)}
for p in parts:
 if not p['footprint']:continue
 name=p['footprint'].split(':',1)[1];f=pcb.FootprintLoad(str(out/'libraries/BenchPower.pretty'),name)
 assert f,p['ref'];f.SetReference(p['ref']);f.SetValue(p['value']);f.SetFPIDAsString(p['footprint']);f.SetPath(pcb.KIID_PATH('/'+uid('root')+'/'+p['uuid']))
 b.Add(f);x,y,a=pos[p['ref']];f.SetOrientationDegrees(a);f.SetPosition(v(x,y));f.Value().SetVisible(False)
 field=pcb.PCB_FIELD(f,pcb.FIELD_T_USER);field.SetName('MPN');field.SetText(p['mpn']);field.SetVisible(False);f.Add(field)
 f.Reference().SetPosition(v(x,y-2));f.Reference().SetTextAngle(pcb.EDA_ANGLE(0,pcb.DEGREES_T));f.Reference().SetTextSize(v(.8,.8));f.Reference().SetTextThickness(pcb.FromMM(.12));f.Reference().SetLayer(pcb.F_Fab)
 for graphic in f.GraphicalItems():
  if graphic.GetLayer()==pcb.F_SilkS:graphic.SetLayer(pcb.F_Fab)
 for pad in f.Pads():
  net=p['nets'].get(pad.GetNumber());
  if net:pad.SetNet(N[net])
 F[p['ref']]=f
# Outline, 4 isolated M3 holes.
for a,c in [((0,0),(88,0)),((88,0),(88,56)),((88,56),(0,56)),((0,56),(0,0))]:
 s=pcb.PCB_SHAPE();s.SetShape(pcb.SHAPE_T_SEGMENT);s.SetStart(v(*a));s.SetEnd(v(*c));s.SetWidth(pcb.FromMM(.05));s.SetLayer(pcb.Edge_Cuts);b.Add(s)
for i,(x,y) in enumerate([(4,4),(84,4),(4,52),(84,52)],1):
 f=pcb.FootprintLoad('/Applications/KiCad/KiCad.app/Contents/SharedSupport/footprints/MountingHole.pretty','MountingHole_3.2mm_M3');f.SetReference('H'+str(i));f.SetPosition(v(x,y));f.SetAttributes(pcb.FP_EXCLUDE_FROM_BOM|pcb.FP_EXCLUDE_FROM_POS_FILES|pcb.FP_BOARD_ONLY);b.Add(f);f.Reference().SetVisible(False);f.Value().SetVisible(False)
 field=pcb.PCB_FIELD(f,pcb.FIELD_T_USER);field.SetName('MPN');field.SetText(p['mpn']);field.SetVisible(False);f.Add(field)
def text(t,x,y,size=1,layer=pcb.F_SilkS):
 z=pcb.PCB_TEXT(b);z.SetText(t);z.SetPosition(v(x,y));z.SetTextSize(v(size,size));z.SetTextThickness(pcb.FromMM(.15));z.SetLayer(layer);b.Add(z)
text('CAN-HAT POWER  |  PROTOTYPE B',44,4,1.2);text('BENCH ONLY: 18-32 V IN / 5.1 V OUT',44,49,1.1);text('5 A TARGET - VERIFY THERMAL + EMI',44,52,.8)
text('VIN +',3,17,.8);text('GND',3,26,.8);text('5.1V +',81,31,.8);text('GND',81,15,.8)
# Utility for deterministic topology routes; all power routes explicitly sized.
def pad(ref,n):return next(p for p in F[ref].Pads() if p.GetNumber()==str(n))
def xy(p):return (pcb.ToMM(p.GetPosition().x),pcb.ToMM(p.GetPosition().y))
def track(net,pts,width=.25,layer=pcb.F_Cu):
 for a,c in zip(pts,pts[1:]):
  if a==c:continue
  t=pcb.PCB_TRACK(b);t.SetStart(v(*a));t.SetEnd(v(*c));t.SetWidth(pcb.FromMM(width));t.SetLayer(layer);t.SetNet(N[net]);b.Add(t)
def via(net,x,y,diam=.6,drill=.3):
 z=pcb.PCB_VIA(b);z.SetPosition(v(x,y));z.SetWidth(pcb.FromMM(diam));z.SetDrill(pcb.FromMM(drill));z.SetViaType(pcb.VIATYPE_THROUGH);z.SetLayerPair(pcb.F_Cu,pcb.B_Cu);z.SetNet(N[net]);b.Add(z)
def connect(r,p,r2,p2,w=.25,points=[],layer=pcb.F_Cu):
 a=pad(r,p);c=pad(r2,p2);assert a.GetNetname()==c.GetNetname(),(r,p,r2,p2);track(a.GetNetname().lstrip('/'),[xy(a)]+points+[xy(c)],w,layer)
# Core high-current path. Broad local zones will reinforce the short copper links.
connect('U1',20,'L1',1,1.2)
connect('L1',2,'R4',1,2.5)
connect('R4',2,'J2',1,3,[(76,21),(78,25)])
# VIN bank wiring lands are joined using broad routes outside fine-pitch pins.
connect('L2',2,'U1',1,1.2,[(42,19),(44,22.75)])
connect('U1',1,'C1',1,1.2,[(43.0,22.75),(41.4,19.0),(41.4,12.0)])
# Small ceramic straight across adjacent VIN/PGND pins.
connect('C2',1,'U1',27,.35,[(46.675,21.8)])
# Bootstrap loop uses the IC's dedicated SW4 pin.
connect('U1',4,'R11',1,.2,[(44.1,24.75)])
connect('R11',2,'C8',1,.2)
connect('C8',2,'U1',5,.2,[(44.1,26.68),(44.1,25.25)])
# AGND tie beside IC. Tie pad 2 goes straight into controller PGND land by via.
connect('U1',17,'NT1',1,.25)
x,y=xy(pad('NT1',2));via('PGND',x,y+.65);track('PGND',[(x,y),(x,y+.65)],.35)
connect('U1',14,'R3',2,.2,[(49,30.4),(49.9,31.3)])
connect('U1',15,'R1',2,.2,[(49.5,29.8),(51.3,31.6)])
# Populate GND escape vias for ground-side SMD pads; no AGND gets a PGND via.
for ref in ['C1','C3','C2','C4','C9','C13','C14','C15','C19','CR1']:
 for pp in F[ref].Pads():
  if pp.GetNetname()!='/PGND':continue
  x,y=xy(pp)
  if ref in ['C2','C18']:loc=(x+.1,y-.6)
  elif ref in ['C1','C3','C16','C17']:loc=(x,y)
  else:loc=(x+.9,y)
  via('PGND',*loc);track('PGND',[(x,y),loc],.5)
for n in [23,24,25,26]:
 x,y=xy(pad('U1',n));via('PGND',x,y-.8,.45,.2);track('PGND',[(x,y),(x,y-.8)],.25)
# Core supply via arrays and plated PGND holes are in the repaired footprint.
# Full PGND layer directly beneath IC and bottom reference/thermal plane.
def zone(net,layer,pts,clearance=.2):
 z=pcb.ZONE(b);z.SetLayer(layer);z.SetNet(N[net]);z.SetLocalClearance(pcb.FromMM(clearance));z.SetThermalReliefGap(pcb.FromMM(.25));z.SetThermalReliefSpokeWidth(pcb.FromMM(.35));z.SetPadConnection(pcb.ZONE_CONNECTION_FULL);z.SetMinThickness(pcb.FromMM(.15));o=z.Outline();o.NewOutline();
 for x,y in pts:o.Append(int(pcb.FromMM(x)),int(pcb.FromMM(y)))
 b.Add(z)
zone('PGND',pcb.In1_Cu,[(.5,.5),(87.5,.5),(87.5,55.5),(.5,55.5)])
zone('PGND',pcb.B_Cu,[(.5,.5),(87.5,.5),(87.5,55.5),(.5,55.5)])
# Local top-side ground return areas away from the SW and quiet controls.
zone('PGND',pcb.F_Cu,[(46.8,10.5),(52,10.5),(52,21.8),(47.9,21.8),(47.9,15.8),(46.8,15.8)])
zone('PGND',pcb.F_Cu,[(68,25.1),(77,25.1),(77,37),(68,37)])
zone('VIN_PROTECTED',pcb.F_Cu,[(23,14),(31,14),(31,24),(23,24)])
# Board project settings: consistent 0.15mm clearance, four layers, 0.2mm thermal drills.
pro={'meta':{'filename':stem+'.kicad_pro','version':1},'board':{'design_settings':{'rules':{'min_clearance':.15,'min_track_width':.18,'min_via_diameter':.45,'min_through_hole_diameter':.2,'min_via_annular_width':.125,'min_hole_clearance':.2,'min_copper_edge_clearance':.3},'rule_severities':{},'drc_exclusions':[]}},'net_settings':{'classes':[{'name':'Default','clearance':.15,'track_width':.25,'via_diameter':.6,'via_drill':.3,'microvia_diameter':.3,'microvia_drill':.1,'diff_pair_width':.2,'diff_pair_gap':.2,'diff_pair_via_gap':.25,'wire_width':6,'bus_width':12,'line_style':0}],'meta':{'version':4},'netclass_assignments':{},'netclass_patterns':[]},'schematic':{'connection_grid_size':50.0}}
(out/f'{stem}.kicad_pro').write_text(json.dumps(pro,indent=2))
pcb.SaveBoard(str(out/f'{stem}.kicad_pcb'),b)
(out/f'{stem}.kicad_pro').write_text(json.dumps(pro,indent=2))
# Export pad geometry, all physical shapes on fine grid can be used for obstacle-aware routing.
geo={'pads':[],'tracks':[]}
for f in b.GetFootprints():
 for p in f.Pads():
  if not p.IsOnLayer(pcb.F_Cu):continue
  box=p.GetBoundingBox();geo['pads'].append({'ref':f.GetReference(),'number':p.GetNumber(),'net':p.GetNetname().lstrip('/'),'x':pcb.ToMM(p.GetPosition().x),'y':pcb.ToMM(p.GetPosition().y),'bbox':[pcb.ToMM(box.GetX()),pcb.ToMM(box.GetY()),pcb.ToMM(box.GetRight()),pcb.ToMM(box.GetBottom())],'through':p.GetAttribute()!=pcb.PAD_ATTRIB_SMD,'shape':int(p.GetShape())})
for t in b.GetTracks():
 if isinstance(t,pcb.PCB_VIA):geo['tracks'].append({'via':True,'net':t.GetNetname().lstrip('/'),'x':pcb.ToMM(t.GetPosition().x),'y':pcb.ToMM(t.GetPosition().y),'w':pcb.ToMM(t.GetWidth(pcb.F_Cu))})
 else:geo['tracks'].append({'via':False,'net':t.GetNetname().lstrip('/'),'a':[pcb.ToMM(t.GetStart().x),pcb.ToMM(t.GetStart().y)],'c':[pcb.ToMM(t.GetEnd().x),pcb.ToMM(t.GetEnd().y)],'w':pcb.ToMM(t.GetWidth()),'layer':int(t.GetLayer())})
(out/'sources/geometry.json').write_text(json.dumps(geo));print('Board created',len(F),'footprints',len(list(b.GetTracks())),'tracks/vias')