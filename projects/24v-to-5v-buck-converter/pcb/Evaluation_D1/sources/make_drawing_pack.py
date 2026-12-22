from pathlib import Path
from io import BytesIO
from reportlab.pdfgen.canvas import Canvas
from reportlab.lib.pagesizes import A4,landscape
from reportlab.lib.colors import HexColor
from pypdf import PdfReader,PdfWriter
import pypdfium2 as pdf
from PIL import Image,ImageOps,ImageDraw
B=Path(__file__).parents[1];D=B/'drawings';W,H=landscape(A4)
buf=BytesIO();c=Canvas(buf,pagesize=(W,H));c.setFillColor(HexColor('#143d4f'));c.rect(0,H-125,W,125,fill=1,stroke=0)
c.setFillColor(HexColor('#ffffff'));c.setFont('Helvetica-Bold',28);c.drawString(40,H-58,'POWER EVALUATION PCB')
c.setFont('Helvetica',13);c.drawString(40,H-87,'EVAL D1  |  8 October 2026  |  Standalone bench prototype')
c.setFillColor(HexColor('#143d4f'));c.setFont('Helvetica-Bold',18);c.drawString(40,H-165,'80 x 55 mm  /  4 layers  /  5.106 V nominal')
y=H-197
for title,lines in [
 ('CAD verification', ['KiCad 10.0.5: ERC 0 violations; DRC 0 errors / 0 warnings.', '0 unrouted connections; 0 schematic mismatches; 185/185 independent static checks.']),
 ('Manufacturing requirements', ['1.6 mm FR-4; 2 oz outer / 1 oz inner copper; ENIG.', 'Twelve filled, copper-capped, planarized vias in U101 pads are mandatory.', 'Use all four copper layers. Read the manufacturing notes and via coordinates in the ZIP.']),
 ('Assembly and evidence limits', ['Default: R114 fitted, R115 DNP; change links only with all power off.', 'R103 = 0 ohm; input-filter damping and capacitor ESR remain unvalidated.', 'Resolve missing BOM part numbers before assembly. Begin with a current-limited supply and dummy load.', 'Load capability, thermal behavior, GNSS/EMI and 80 V truck surges have NOT been physically validated.'])]:
 c.setFont('Helvetica-Bold',12);c.drawString(40,y,title);y-=19
 c.setFont('Helvetica',10.5)
 for s in lines:c.drawString(40,y,s);y-=16
 y-=15
c.setFillColor(HexColor('#5b6670'));c.setFont('Helvetica',9);c.drawString(40,42,'Contents: schematic / top assembly / mask and silkscreen / copper layers L1-L4. Board drawings are not 1:1.')
c.drawString(40,26,'Native KiCad files are the editable source. This package is not a production or automotive qualification release.')
c.save();buf.seek(0);writer=PdfWriter();writer.append(PdfReader(buf))
parts=[('schematic.pdf',['Schematic']),('assembly.pdf',['Top assembly - pad numbers / R115 DNP']),('silkscreen.pdf',['Top silkscreen and mask openings']),('copper_layers.pdf',['L1 - F.Cu','L2 - In1.Cu / GND reference','L3 - In2.Cu / signal and VIN routing','L4 - B.Cu / GND and VIN thermal spreader'])]
for fn,titles in parts:
 reader=PdfReader(D/fn)
 for page,title in zip(reader.pages,titles):
  w=float(page.mediabox.width);h=float(page.mediabox.height);stamp=BytesIO();q=Canvas(stamp,pagesize=(w,h))
  if fn!='schematic.pdf':
   q.setFillColor(HexColor('#143d4f'));q.setFont('Helvetica-Bold',12);q.drawString(38,h-30,title)
   q.setFont('Helvetica',9);q.drawRightString(w-38,h-30,'Power Evaluation EVAL D1 | 80 x 55 mm | Top-view coordinates')
   q.setFont('Helvetica',8);q.drawString(38,22,'Auto-scaled review drawing. Use native Gerbers and Excellon drill data for fabrication.')
  q.setFillColor(HexColor('#5b6670'));q.setFont('Helvetica',8);q.drawRightString(w-38,22,str(len(writer.pages)+1)+' / 8');q.save();stamp.seek(0);page.merge_page(PdfReader(stamp).pages[0]);writer.add_page(page)
writer.add_metadata({'/Title':'Power Evaluation EVAL D1 - PCB Drawing Pack','/Author':'Bhawani Prasad Acharya','/Subject':'Bench prototype CAD drawings; physical validation pending'})
with open(B/'Power_Evaluation_Drawings.pdf','wb') as f:writer.write(f)
doc=pdf.PdfDocument(B/'Power_Evaluation_Drawings.pdf')
for i in range(len(doc)):
 doc[i].render(scale=2).to_pil().save(D/('final_page_%02d.png'%(i+1)))
thumbs=[]
for i in range(4,8):
 im=Image.open(D/('final_page_%02d.png'%(i+1))).convert('RGB');im.thumbnail((850,620));thumbs.append(im)
contact=Image.new('RGB',(1700,1240),'#dddddd')
for j,im in enumerate(thumbs):contact.paste(im,((j%2)*850,(j//2)*620))
contact.save(D/'copper_contact.png')
print('Drawing pack:',len(writer.pages),'pages')
