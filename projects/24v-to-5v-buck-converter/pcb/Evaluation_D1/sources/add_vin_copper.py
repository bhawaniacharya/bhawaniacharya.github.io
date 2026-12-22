from pathlib import Path
import pcbnew as p
B=Path(__file__).parents[1];pro=B/'Power_Evaluation.kicad_pro';saved=pro.read_text();path=B/'Power_Evaluation.kicad_pcb';b=p.LoadBoard(str(path))
u=next(f for f in b.GetFootprints() if f.GetReference()=='U101');n=next(q for q in u.Pads() if q.GetNumber()=='1').GetNet()
z=p.ZONE(b);z.SetLayer(p.B_Cu);z.SetNet(n);z.SetAssignedPriority(1);z.SetLocalClearance(p.FromMM(.2));z.SetPadConnection(p.ZONE_CONNECTION_FULL);z.SetMinThickness(p.FromMM(.15));o=z.Outline();o.NewOutline()
for x,y in [(38.8,16.5),(46.75,16.5),(46.75,29.9),(42.4,29.9),(42.4,22),(38.8,22)]:o.Append(p.FromMM(x),p.FromMM(y))
b.Add(z);p.SaveBoard(str(path),b);pro.write_text(saved)
print('Added bottom VIN copper spreader for six VIN thermal vias; In1 remains GND reference')
