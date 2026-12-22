from cadutil import *
import shutil,math,csv
out=Path(__file__).resolve().parent.parent;libs=out/'libraries';fpdir=libs/'BenchPower.pretty';stem='Power_Module_Prototype_B'
syms={str(s[1]):s for s in kids(parse((libs/'BenchPower.kicad_sym').read_text()),'symbol')};fps={}

# Preserve the original parts declaration so each revision is explicit below.
term='BenchPower:Terminal_5.08_2P';smc='BenchPower:D_SMC';sod='BenchPower:D_SOD-123';el='BenchPower:CP_Radial_D10.0mm_P5.00mm';ind='BenchPower:L_Coilcraft_XAL7070-XXX';nt='BenchPower:NetTie-2_SMD_Pad0.5mm';tp='BenchPower:TestPoint_Pad_D1.5mm'
r0402='BenchPower:R_0402_1005Metric';r0603='BenchPower:R_0603_1608Metric';r2512='BenchPower:R_2512_6332Metric';r1210='BenchPower:R_1210_3225Metric'
c0402='BenchPower:C_0402_1005Metric';c0603='BenchPower:C_0603_1608Metric';c0805='BenchPower:C_0805_2012Metric';c1210='BenchPower:C_1210_3225Metric'
parts=[]
def add(ref,key,val,foot,nets,xy,mpn='',note='',rot=0):
 parts.append(dict(ref=ref,key=key,value=val,footprint=foot,nets={str(k):v for k,v in nets.items()},xy=xy,mpn=mpn,note=note,rot=rot,uuid=uid(ref)))
# Layout of schematic uses labeled wires, grouped by function, every electrical pin visible.
add('J1','Conn_01x02','18-32V DC IN',term,{1:'VIN_IN',2:'PGND'},(34,43),'1715721')
add('F1','Fuse','2A FAST / 125VDC','BenchPower:PICOII_P12.7',{1:'VIN_IN',2:'VIN_FUSED'},(64,43),'0251002.MXL','Controlled bench supply; inrush coordination unvalidated',90)
add('CR1','D_TVS','SMCJ33CA',smc,{1:'VIN_FUSED',2:'PGND'},(92,43),'SMCJ33CA-E3/57T','Prototype substitution for SM8S; not load-dump qualified',90)
add('Q1','SQJ479EP','SQJ479EP','BenchPower:SQJ479EP',{1:'VIN_PROTECTED',2:'VIN_PROTECTED',3:'VIN_PROTECTED',4:'GATE', 'D':'VIN_FUSED'},(126,44),'SQJ479EP-T1_GE3')
add('D1','D_Zener','12V',sod,{1:'VIN_PROTECTED',2:'GATE'},(164,43),'BZT52C12-E3-08','Cathode to source',90)
add('R10','R','100k',r0603,{1:'GATE',2:'VIN_PROTECTED'},(196,43),'RC0603FR-07100KL')
add('R9','R','10k / 0.5W',r1210,{1:'GATE',2:'PGND'},(226,43),'Generic 1210 10k 1% 0.5W')
add('C12','C_Polarized','100u / 100V',el,{1:'VIN_PROTECTED',2:'PGND'},(258,43),'EEUFR2A101','Changed 47u to 100u; same qualified mechanical selection as C10')
add('L2','L','2.2uH',ind,{1:'VIN_PROTECTED',2:'VIN_FILTERED'},(292,43),'XAL7070-222MEC','Shielded differential input filter',90)
add('R7','R','0.33R / 1W',r2512,{1:'DAMP',2:'VIN_FILTERED'},(330,43),'WSL2512R3300FEA','Check pulse endurance during hot-plug')
add('C10','C_Polarized','100u / 100V',el,{1:'DAMP',2:'PGND'},(367,43),'EEUFR2A101')
for ref,x in [('C1',33),('C3',66),('C16',99),('C17',132)]:add(ref,'C','4.7u / 100V',c1210,{1:'VIN_FILTERED',2:'PGND'},(x,83),'GCM32DC72A475KE02L','TI EVM input capacitor; four positions')
add('C2','C','100n / 100V',c0603,{1:'VIN_FILTERED',2:'PGND'},(165,83),'GCJ188R72A104KA01D')
add('C18','C','10n / 100V',c0402,{1:'VIN_FILTERED',2:'PGND'},(201,83),'Generic 0402 10nF 100V X7R','Select exact supplier before assembly')
# IC as manufacturer symbol.
nets={1:'VIN_FILTERED',2:'VIN_FILTERED',3:'VIN_FILTERED',27:'VIN_FILTERED',28:'VIN_FILTERED',29:'VIN_FILTERED',4:'CBOOT',5:'SW_BOOT',6:'AGND',7:None,8:'AGND',9:'VIN_FILTERED',10:None,11:'ISNS',12:'VOUT_5V1',13:'CONFIG',14:'RT',15:'COMP',16:'FB',17:'AGND',18:'VDDA',19:'VCC',20:'SW',21:'SW',22:'SW',23:'PGND',24:'PGND',25:'PGND',26:'PGND',30:'PGND'}
add('U1','LM70880QRRXRQ1','LM70880QRRXRQ1','BenchPower:LM70880_RRX0029B',nets,(80,151),'LM70880QRRXRQ1')
add('R11','R','1R',r0402,{1:'CBOOT',2:'BOOT_R'},(147,128),'Generic 0402 1R 1%')
add('C8','C','47n / 25V',c0402,{1:'BOOT_R',2:'SW_BOOT'},(182,128),'Generic 0402 47nF 25V X7R')
add('L1','L','3.3uH',ind,{1:'SW',2:'ISNS'},(225,128),'XAL7070-332MEC','Dot to SW; 19.4A saturation at 25C, verify hot behavior',90)
add('R4','R','5mR / 1W',r2512,{1:'ISNS',2:'VOUT_5V1'},(267,128),'WSL2512R0050FEA','Kelvin sense at pads',90)
for ref,x in [('C9',240),('C13',276),('C14',312),('C15',348)]:add(ref,'C','47u / 10V',c1210,{1:'VOUT_5V1',2:'PGND'},(x,167),'GRM32ER71A476KE15L')
add('J2','Conn_01x02','5.1V OUT / target 5A',term,{1:'VOUT_5V1',2:'PGND'},(372,128),'1715721')
add('C4','C','4.7u / 16V',c0805,{1:'VCC',2:'PGND'},(147,167),'Generic 0805 4.7uF 16V X7R')
add('C7','C','100n / 16V',c0402,{1:'VDDA',2:'AGND'},(185,167),'Generic 0402 100nF 16V X7R')
for ref,key,val,foot,nn,xy,mpn in [
 ('R2','R','29.4k / 1%',r0402,{1:'AGND',2:'CONFIG'},(33,226),'Generic 0402 29.4k 1%'),
 ('R3','R','54.9k / 1%',r0402,{1:'AGND',2:'RT'},(69,226),'Generic 0402 54.9k 1%'),
 ('R1','R','5.49k / 1%',r0402,{1:'COMP_RC',2:'COMP'},(105,226),'Generic 0402 5.49k 1%'),
 ('C6','C','6.8n / 50V',c0402,{1:'AGND',2:'COMP_RC'},(140,226),'CGA2B2X7R1H682K050BA'),
 ('C5','C','47p / C0G',c0402,{1:'AGND',2:'COMP'},(175,226),'CGA2B2C0G1H470J050BA'),
 ('R5','R','54.9k / 0.1%',r0402,{1:'FB',2:'VOUT_5V1'},(213,226),'Generic 0402 54.9k 0.1%'),
 ('R6','R','10.2k / 0.1%',r0402,{1:'AGND',2:'FB'},(250,226),'Generic 0402 10.2k 0.1%'),
 ('NT1','NetTie_2','AGND-PGND',nt,{1:'AGND',2:'PGND'},(291,226),'PCB copper net tie')]:add(ref,key,val,foot,nn,xy,mpn)
for i,(net,x,y) in enumerate([('VIN_IN',326,219),('VIN_FILTERED',364,219),('VOUT_5V1',326,243),('PGND',364,243)],1):add('TP'+str(i),'TestPoint',net,tp,{1:net},(x,y),'Exposed 1.5mm copper test pad')
add('#FLG01','PWR_FLAG','PWR_FLAG','',{1:'VIN_FILTERED'},(33,260))
add('#FLG02','PWR_FLAG','PWR_FLAG','',{1:'PGND'},(72,260))
add('#FLG03','PWR_FLAG','PWR_FLAG','',{1:'AGND'},(107,260))

parts=[p for p in parts if p['ref'] not in ['Q1','D1','R9','R10','C5','C6','C16','C17','C18']]
for p in parts:
 r=p['ref']
 if r in ['C12','C10']:
  p.update(value='47u / 100V',mpn='47uF 100V radial; D10mm P5mm maximum',note='PDF C101/C102; procure matching envelope and verify ESR/ripple rating')
 if r in ['C1','C3']:p.update(value='10u / 100V',footprint='BenchPower:C_2220_5750Metric',mpn='22201C106MAT2A',note='PDF C103/C104; 2220 X7R; check DC-bias effective capacitance')
 if r=='L2':p.update(value='1uH',mpn='XAL7070-102MEC',note='PDF L101; corrected 1uH ordering code')
 if r=='R7':p.update(value='0R / 1W',mpn='2512 0-ohm jumper, >=2A',note='PDF R103=0 ohm; no deliberate RC damping. Validate input-filter interaction on bench.')
 if r=='R1':p.update(value='100k / 1%',nets={'1':'VDDA','2':'COMP'},mpn='0402 100k 1%',note='PDF R106; selects internal compensation, TI Table 5-1')
 if r=='C13':p.update(value='100n / 10V',mpn='1210 100nF X7R >=10V',note='PDF C110')
 if r=='C14':p.update(value='4.7u / 10V',mpn='1210 4.7uF X7R >=10V',note='PDF C111')
 if r=='C9':p['note']='PDF C109 corrected: output-to-PGND, not output-to-FB; user delegated correction'
 if r in {'C4':'GRM21BR71C475KA73L','C7':'C0402C104K4RACTU','C8':'GRM155R71E473KA88D'}:p['mpn']={'C4':'GRM21BR71C475KA73L','C7':'C0402C104K4RACTU','C8':'GRM155R71E473KA88D'}[r]
 if r=='CR1':p.update(value='SM8S33CA-Q',mpn='SM8S33CA-Q',footprint='BenchPower:Bourns_SM8S_DO218AB',note='PDF CR101; Bourns DO-218AB. Surge qualification remains unmeasured.')
 if r=='F1':p.update(value='T2A / 125VDC',mpn='0454002.MR',footprint='BenchPower:Fuse_Littelfuse-NANO2-451_453',note='PDF F101; NANO2 454 body/land dimensions must be checked against selected manufacturer drawing')
add('C19','C','47u / 10V',c1210,{1:'VOUT_5V1',2:'PGND'},(382,167),'GRM32ER71A476KE15L','PDF C113; third 47uF output capacitor')
add('D2','D_Schottky','STPS5H100B','BenchPower:STPS5H100B_DPAK',{1:'VIN_FUSED',2:'VIN_PROTECTED',3:None},(126,44),'STPS5H100B','A=1 to fuse; K=2/tab to filter. Pin3 NC absent on DPAK diode.',180)

for p in parts: p['xy']=[round(v/1.27)*1.27 for v in p['xy']]
# Compact functional symbol; pin electrical types and numbers retain datasheet mapping.
b=syms['LM70880QRRXRQ1']; oldpins={str(get(p,'number')[1]):p for p in walk(b) if isinstance(p,list) and p and p[0]=='pin'}
b[:]=[a for a in b if not (isinstance(a,list) and a and a[0]=='symbol')]
unit=['symbol',Q('LM70880QRRXRQ1_1_1'),['rectangle',['start','-14','21'],['end','14','-21'],['stroke',['width','0'],['type','default']],['fill',['type','background']]]]
for side,nums in [(-1,[1,2,3,27,28,29,9,8,7,10,6,17,18,19,30]),(1,[4,5,20,21,22,11,12,13,14,15,16,23,24,25,26])]:
 for i,n in enumerate(nums):
  p=oldpins[str(n)];get(p,'at')[:]=['at',str(side*19.05),str(17.78-i*2.54),str(0 if side==-1 else 180)];get(p,'length')[1]='5.05';unit.append(p)
b.append(unit)
# Remove silkscreen geometry from project-local footprints only; retain on fabrication layer.
for path in fpdir.glob('*.kicad_mod'):
 f=parse(path.read_text())
 for elem in f:
  if isinstance(elem,list) and elem and elem[0].startswith('fp_'):
   layer=get(elem,'layer')
   if layer and layer[1]=='F.SilkS':layer[1]=Q('F.Fab')
 if path.name.startswith('LM70880'):
  for rect in kids(f,'fp_rect'):
   if get(rect,'layer')[1]=='F.CrtYd':get(rect,'start')[:]=['start','-3.6','-3.3'];get(rect,'end')[:]=['end','3.6','3.3']
 path.write_text(dump(f))
# Normalize nested unit names after renaming imported symbols.
for key,b in syms.items():
 for unit in kids(b,'symbol'):
  unit[1]=Q(key+'_'+str(unit[1]).rsplit('_',2)[1]+'_'+str(unit[1]).rsplit('_',2)[2])
# Schematic generation. Every pin gets 5.08mm wire and meaningful net label; NC marked.
libsyms=[]
for key,b in syms.items():
 libsyms.append(parse(dump(b)));libsyms[-1][1]=Q('BenchPower:'+key)
root=['kicad_sch',['version','20250114'],['generator',Q('eeschema')],['uuid',Q(uid('root'))],['paper',Q('A3')],['title_block',['title',Q('Power module Prototype B - series diode input')],['date',Q('2026-11-01')],['rev',Q('B / BENCH')],['company',Q('Bhawani Prasad Acharya')]],['lib_symbols']+libsyms]
def prop(k,v,x,y,hide=False):return ['property',Q(k),Q(v),['at',str(x),str(y),'0'],(['effects',['font',['size','1.0','1.0']]] + ([['hide','yes']] if hide else []))]
def wire(x,y,X,Y):root.append(['wire',['pts',['xy',f'{x:.4f}',f'{y:.4f}'],['xy',f'{X:.4f}',f'{Y:.4f}']],['stroke',['width','0'],['type','default']],['uuid',Q(uid(f'wire {x} {y} {X} {Y}'))]])
for p in parts:
 x,y=p['xy'];ang=p['rot'];b=syms[p['key']];hidden=p['ref'].startswith('#')
 item=['symbol',['lib_id',Q('BenchPower:'+p['key'])],['at',str(x),str(y),str(ang)],['unit','1'],['in_bom','no' if hidden or p['ref']=='NT1' or p['ref'].startswith('TP') else 'yes'],['on_board','no' if hidden else 'yes'],['dnp','no'],['uuid',Q(p['uuid'])],prop('Reference',p['ref'],x+5,y-2),prop('Value',p['value'],x+5,y+1),prop('Footprint',p['footprint'],x,y,True),prop('MPN',p['mpn'],x,y,True)]
 for pr in kids(item,'property'):
  if get(pr,'at'): get(pr,'at')[3]=str(ang)
 if p['key'].startswith('LM'):item[-4]=prop('Reference',p['ref'],x,y-25);item[-3]=prop('Value',p['value'],x,y-22.5)
 pins=[z for z in walk(b) if isinstance(z,list) and z and z[0]=='pin'];seen=set()
 for pin in pins:
  n=str(get(pin,'number')[1]);at=get(pin,'at');px,py,pa=map(float,at[1:]);r=math.radians(ang);X=x+px*math.cos(r)+py*math.sin(r);Y=y-py*math.cos(r)+px*math.sin(r);direction=math.radians(pa-ang);# outward is negative pin direction
  dx=-math.cos(direction);dy=math.sin(direction)
  # actual schematic transform uses clockwise? rotate90 checked through exported netlist.
  if ang: # KiCad positive rotation CCW on screen
   X=x+px*math.cos(r)-py*math.sin(r);Y=y-px*math.sin(r)-py*math.cos(r);direction=math.radians(pa+ang);dx=-math.cos(direction);dy=math.sin(direction)
  net=p['nets'].get(n)
  if net is None:root.append(['no_connect',['at',f'{X:.4f}',f'{Y:.4f}'],['uuid',Q(uid(p['ref']+n+'nc'))]])
  else:
   ex=X+dx*5.08;ey=Y+dy*5.08;wire(X,Y,ex,ey)
   rotation='90' if abs(dy)>.5 else '0';justify=('right' if dx<-.5 else 'left') if abs(dx)>.5 else ('left' if dy<0 else 'right')
   root.append(['label',Q(net),['at',f'{ex:.4f}',f'{ey:.4f}',rotation],['effects',['font',['size','0.9','0.9']],['justify',justify,'bottom']],['uuid',Q(uid(p['ref']+n+'label'))]])
  item.append(['pin',Q(n),['uuid',Q(uid(p['ref']+n))]])
 item.append(['instances',['project',Q(stem),['path',Q('/'+uid('root')),['reference',Q(p['ref'])],['unit','1']]]]);root.append(item)
def txt(t,x,y,size=1.3):root.append(['text',Q(t),['at',str(x),str(y),'0'],['effects',['font',['size',str(size),str(size)]],['justify','left']],['uuid',Q(uid(t))]])
txt('01  INPUT / SERIES DIODE / INPUT FILTER',20,20,1.8)
txt('02  LM70880-Q1 / BOOTSTRAP / POWER STAGE',20,105,1.8)
txt('03  QUIET ANALOG NETWORK - AGND JOINS PGND ONLY AT NT1',20,199,1.8)
txt('Bench use: 18-32 V input; 5.106 V nominal, 5 A target. No 80 V surge or vehicle validation.\nFPWM, approx. 396 kHz. Internal compensation: R1=100k to VDDA. C9 returned to PGND.\nKeep solid PGND plane below U1; local AGND traces join at NT1 beside U1.17 / exposed pad.',143,263,1.2)
(out/f'{stem}.kicad_sch').write_text(dump(root)+'\n')
(libs/'BenchPower.kicad_sym').write_text(dump(['kicad_symbol_lib',['version','20241209'],['generator',Q('kicad_symbol_editor')]]+list(syms.values()))+'\n')
(out/'sym-lib-table').write_text('(sym_lib_table (version 7) (lib (name "BenchPower")(type "KiCad")(uri "${KIPRJMOD}/libraries/BenchPower.kicad_sym")(options "")(descr "Project-local symbols")))')
(out/'fp-lib-table').write_text('(fp_lib_table (version 7) (lib (name "BenchPower")(type "KiCad")(uri "${KIPRJMOD}/libraries/BenchPower.pretty")(options "")(descr "Project-local footprints")))')
(out/'sources/parts.json').write_text(json.dumps(parts,indent=2));(out/'sources/footprint_sources.json').write_text(json.dumps(fps,indent=2))
with (out/'BOM.csv').open('w') as f:
 w=csv.writer(f);w.writerow(['Reference','Value','MPN or purchase specification','Footprint','Notes'])
 for p in parts:
  if not p['ref'].startswith('#'):w.writerow([p['ref'],p['value'],p['mpn'],p['footprint'],p['note']])
print('Created schematic:',len(parts),'symbols')

if not (out/f'{stem}.kicad_pro').exists(): (out/f'{stem}.kicad_pro').write_text('{}')

# Presentation only: no electrical connections change here.
sch=parse((out/f'{stem}.kicad_sch').read_text())
for sym in kids(sch,'symbol'):
 ps={str(p[1]):p for p in kids(sym,'property')};ref=str(ps['Reference'][2]);x,y,a=map(float,get(sym,'at')[1:]);key=str(get(sym,'lib_id')[1]).split(':')[-1]
 if key.startswith('LM'):continue
 if key in ['TestPoint','PWR_FLAG']:continue
 if a in [90,180,270]:
  xx=x;yr=y-5.3;yv=y-3.2;j=[]
 else:
  xx=x+3.0;yr=y-1.3;yv=y+1.3;j=[['justify','left']]
 for name,yy in [('Reference',yr),('Value',yv)]:
  pr=ps[name];get(pr,'at')[:]=['at',str(xx),str(yy),str(int(a)%180)];get(pr,'effects')[:]=['effects',['font',['size','1.0','1.0']]]+j
(out/f'{stem}.kicad_sch').write_text(dump(sch)+'\n')
