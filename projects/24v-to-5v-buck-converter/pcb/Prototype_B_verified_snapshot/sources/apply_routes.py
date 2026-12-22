import pcbnew as pcb,json,xml.etree.ElementTree as ET
from pathlib import Path
out=Path(__file__).resolve().parent.parent;p=out/('Power_Module_Prototype_B.kicad_pcb');pro=out/('Power_Module_Prototype_B.kicad_pro');saved=pro.read_text();b=pcb.LoadBoard(str(p));N={n.GetNetname().lstrip('/'):n for n in b.GetNetsByNetcode().values()}
def v(a):return pcb.VECTOR2I(pcb.FromMM(a[0]),pcb.FromMM(a[1]))
for t in json.loads((out/'sources/routes.json').read_text()):
 if t['via']:
  x=pcb.PCB_VIA(b);x.SetPosition(v((t['x'],t['y'])));x.SetWidth(pcb.FromMM(.6));x.SetDrill(pcb.FromMM(.3));x.SetViaType(pcb.VIATYPE_THROUGH);x.SetLayerPair(pcb.F_Cu,pcb.B_Cu)
 else:
  x=pcb.PCB_TRACK(b);x.SetStart(v(t['a']));x.SetEnd(v(t['c']));x.SetWidth(pcb.FromMM(t['w']));x.SetLayer(t['layer'])
 x.SetNet(N[t['net']]);b.Add(x)
# Ground test pad + thermal stitch vias beyond component footprints.
for xx,yy in [(80,39)]:
 x=pcb.PCB_VIA(b);x.SetPosition(v((xx,yy)));x.SetWidth(pcb.FromMM(.6));x.SetDrill(pcb.FromMM(.3));x.SetViaType(pcb.VIATYPE_THROUGH);x.SetLayerPair(pcb.F_Cu,pcb.B_Cu);x.SetNet(N['PGND']);b.Add(x)
# Exact NC net names are required for schematic/PCB parity.
nl=ET.parse(out/'netlist.xml').getroot()
for net in nl.findall('nets/net'):
 if net.get('name','').startswith('unconnected-'):
  info=pcb.NETINFO_ITEM(b,net.get('name'),len(N)+1);b.Add(info);N[net.get('name')]=info
  for node in net.findall('node'):
   for f in b.GetFootprints():
    if f.GetReference()==node.get('ref'):
     for pad in f.Pads():
      if pad.GetNumber()==node.get('pin'):pad.SetNet(info)
pcb.SaveBoard(str(p),b);pro.write_text(saved);print('Applied routing:',len(list(b.GetTracks())),'tracks/vias')
