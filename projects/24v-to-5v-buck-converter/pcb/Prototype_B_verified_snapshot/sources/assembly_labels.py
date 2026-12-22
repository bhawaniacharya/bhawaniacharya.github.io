from pathlib import Path
import pcbnew as p
out=Path(__file__).resolve().parent.parent;f=out/('Power_Module_Prototype_B.kicad_pcb');b=p.LoadBoard(str(f))
pos={'C2':(44.1,20.1),'C18':(51.8,20.8),'R11':(41.5,24.1),'C8':(41.5,26.8),'NT1':(54.1,28.8),'C4':(55.9,27.1),'C7':(50.6,30.0),'R2':(46.7,31.4),'R3':(48.2,33.6),'R1':(49.5,35.0),'C5':(53,32.1),'R5':(56.6,32.2),'R6':(56.6,34.7),'C6':(51.3,38.0),'R10':(23,29),'Q1':(27,15),'U1':(47.5,29.3)}
for fp in b.GetFootprints():
 if fp.GetReference() in pos:
  x,y=pos[fp.GetReference()];fp.Reference().SetPosition(p.VECTOR2I(p.FromMM(x),p.FromMM(y)))
p.SaveBoard(str(f),b)
