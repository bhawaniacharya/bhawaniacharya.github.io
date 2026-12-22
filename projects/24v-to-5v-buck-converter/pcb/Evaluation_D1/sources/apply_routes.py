from pathlib import Path
import pcbnew as p,json
B=Path(__file__).parents[1];stem='Power_Evaluation';pro=B/(stem+'.kicad_pro');saved=pro.read_text();board=p.LoadBoard(str(B/(stem+'.kicad_pcb')))
N={n.GetNetname():n for n in board.GetNetsByNetcode().values()}
def v(a):return p.VECTOR2I(p.FromMM(a[0]),p.FromMM(a[1]))
vias={(round(p.ToMM(t.GetPosition().x),4),round(p.ToMM(t.GetPosition().y),4),t.GetNetname()) for t in board.GetTracks() if isinstance(t,p.PCB_VIA)}
for t in json.loads((B/'sources/routes.json').read_text()):
 if t['via']:
  key=(round(t['x'],4),round(t['y'],4),t['net'])
  if key in vias:continue
  vias.add(key);x=p.PCB_VIA(board);x.SetPosition(v((t['x'],t['y'])));x.SetWidth(p.FromMM(.6));x.SetDrill(p.FromMM(.3));x.SetViaType(p.VIATYPE_THROUGH);x.SetLayerPair(p.F_Cu,p.B_Cu)
 else:
  x=p.PCB_TRACK(board);x.SetStart(v(t['a']));x.SetEnd(v(t['c']));x.SetWidth(p.FromMM(t['w']));x.SetLayer(t['layer'])
 x.SetNet(N[t['net']]);board.Add(x)
p.SaveBoard(str(B/(stem+'.kicad_pcb')),board);pro.write_text(saved)
print('Applied routes;',len(list(board.GetTracks())),'total tracks/vias')
