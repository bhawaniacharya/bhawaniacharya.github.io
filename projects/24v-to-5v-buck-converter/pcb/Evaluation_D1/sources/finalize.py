from pathlib import Path
import sys,json,shutil
import pcbnew as pcb
B=Path(__file__).parents[1];sys.path.insert(0,str(B))
from cadutil import *
path=B/'Power_Evaluation.kicad_pcb';pro=B/'Power_Evaluation.kicad_pro';saved=pro.read_text()
a=parse(path.read_text())
for f in kids(a,'footprint'):
 for g in list(f):
  if isinstance(g,list) and len(g)>2 and g[0]=='fp_text' and g[2]=='${REFERENCE}':f.remove(g)
path.write_text(dump(a)+'\n');b=pcb.LoadBoard(str(path))
def v(x,y):return pcb.VECTOR2I(pcb.FromMM(x),pcb.FromMM(y))
# Remove duplicate graphic reference placeholders from both project library and board.
for p in (B/'libraries/CANHat_RevC.pretty').glob('*.kicad_mod'):
 a=parse(p.read_text())
 for g in list(a):
  if isinstance(g,list) and len(g)>2 and g[0]=='fp_text' and g[2]=='${REFERENCE}':a.remove(g)
 p.write_text(dump(a)+'\n')
src=Path('/Applications/KiCad/KiCad.app/Contents/SharedSupport/footprints/MountingHole.pretty/MountingHole_3.2mm_M3.kicad_mod')
shutil.copyfile(src,B/'libraries/CANHat_RevC.pretty'/src.name)
refs={'F101':(13,9.6),'Q101':(25,8.8),'D101':(29,21),'R102':(32,24),'R101':(27,29.2),
'CR101':(18,38.1),'D102':(29,29),'R114':(36,10.5),'R115':(36,34.5),'L101':(46,7.2),
'C101':(20,41.1),'C102':(42,41.1),'R103':(34.5,50.2),'C103':(43.8,16.7),'C104':(51.7,16.7),
'C105':(46.45,23.9),'U101':(47,29.5),'R110':(41,27.5),'C108':(40.7,31.8),'R109':(38.9,33.5),
'R105':(38.9,35.6),'R104':(44.2,37.8),'R107':(47.5,40.4),'R108':(49.4,41.6),'R106':(45.1,41.2),
'C107':(51.7,39.2),'R112':(55,36.2),'R113':(55,38.2),'C106':(54,32.6),'NT101':(51.1,30.8),
'L102':(57,23),'R111':(65.2,24.8),'C109':(66,32.3),'C111':(66,42.2),'C112':(71.7,32.3),
'C113':(71.7,42.2),'C110':(72,45.6),'TP1':(7,35.1),'TP2':(56.5,11.5),'TP3':(76,37),'TP4':(76,47.2),
'J101':(6,14.7),'J102':(75,26.5)}
for f in b.GetFootprints():
 ref=f.GetReference()
 if ref.startswith('H'):f.SetFPIDAsString('CANHat_RevC:MountingHole_3.2mm_M3');continue
 f.Reference().SetPosition(v(*refs[ref]));f.Reference().SetTextAngle(pcb.EDA_ANGLE(0,pcb.DEGREES_T));f.Reference().SetTextSize(v(.8,.8));f.Reference().SetTextThickness(pcb.FromMM(.12))

def text(s,x,y,size=.8):
 q=pcb.PCB_TEXT(b);q.SetText(s);q.SetPosition(v(x,y));q.SetTextSize(v(size,size));q.SetTextThickness(pcb.FromMM(.12));q.SetLayer(pcb.F_SilkS);b.Add(q)
major=['F101','Q101','D101','R102','R101','CR101','D102','L101','C101','C102','R103','C103','C104','L102','R111','C109','C111','C112','C113','TP1','TP2','TP3','TP4']
for ref in major:text(ref,*refs[ref])
text('R114 FIT',36,10.5);text('R115 DNP',36,34.5)
text('+',17.5,45.2,1);text('+',39.5,45.2,1)
text('U101',46.6,22.4)
# Visible pin-one and cathode orientation marks outside mask openings.
for x,y in [(24.7,16.4),(42.8,28.4)]:
 q=pcb.PCB_SHAPE();q.SetShape(pcb.SHAPE_T_CIRCLE);q.SetCenter(v(x,y));q.SetEnd(v(x+.18,y));q.SetWidth(pcb.FromMM(.12));q.SetLayer(pcb.F_SilkS);b.Add(q)
text('K',31.1,33,0.8)
pcb.SaveBoard(str(path),b);pro.write_text(saved)
a=parse(path.read_text());setup=get(a,'setup');old=get(setup,'stackup')
if old:setup.remove(old)
stack=['stackup']
for name,typ,th in [('F.Cu','copper',.07),('dielectric 1','prepreg',.17),('In1.Cu','copper',.035),('dielectric 2','core',1.05),('In2.Cu','copper',.035),('dielectric 3','prepreg',.17),('B.Cu','copper',.07)]:
 l=['layer',Q(name),['type',Q(typ)],['thickness',str(th)]]
 if typ!='copper':l += [['material',Q('FR4')],['epsilon_r','4.5'],['loss_tangent','0.02']]
 stack.append(l)
stack += [['copper_finish',Q('ENIG')],['dielectric_constraints','yes']];setup.insert(1,stack)
get(a,'general')[1]=['thickness','1.6'];path.write_text(dump(a)+'\n')
p=json.loads(pro.read_text());ds=p['board']['design_settings'];ds['rules']['min_silk_clearance']=.15
# Audit all normally ignored footprint/via checks too. No new exclusions.
for k in ['missing_courtyard','track_not_centered_on_via','footprint_filters_mismatch','footprint_type_mismatch']:ds['rule_severities'][k]='warning'
pro.write_text(json.dumps(p,indent=2)+'\n')
print('Finished silkscreen, assembly references, local mounting library and four-layer stackup')
