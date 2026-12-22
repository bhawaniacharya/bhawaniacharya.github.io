from cadutil import *
out=Path(__file__).resolve().parent.parent
for path in list((out/'libraries/BenchPower.pretty').glob('*.kicad_mod'))+[out/('Power_Module_Prototype_B.kicad_pcb')]:
 a=parse(path.read_text());fps=kids(a,'footprint') if a[0]=='kicad_pcb' else [a]
 for fp in fps:
  for t in list(kids(fp,'fp_text')):
   if t[1]=='user' and t[2]=='${REFERENCE}':fp.remove(t)
 path.write_text(dump(a))
