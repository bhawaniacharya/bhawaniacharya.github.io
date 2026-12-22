import pcbnew as p
from pathlib import Path
B=Path(__file__).parents[1];pr=B/'Power_Evaluation.kicad_pro';saved=pr.read_text();b=p.LoadBoard(str(B/'Power_Evaluation.kicad_pcb'))
points={'C108':(37.7,31.7),'R110':(38,28),'R109':(38.2,33.5),'R105':(41.5,34.7),'R104':(42.5,38),'C102':(40.5,41.1),'R106':(44.6,41.2),'R107':(48,40.4),'R112':(58,36.2),'R113':(58,38.2),'C106':(55,32.8),'U101':(39,25.5)}
for f in b.GetFootprints():
 if f.GetReference() in points:
  x,y=points[f.GetReference()];f.Reference().SetPosition(p.VECTOR2I(p.FromMM(x),p.FromMM(y)))
p.SaveBoard(str(B/'Power_Evaluation.kicad_pcb'),b);pr.write_text(saved)
