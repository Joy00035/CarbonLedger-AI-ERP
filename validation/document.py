from pathlib import Path
from docx import Document
from pypdf import PdfReader
from PIL import Image
import pypdfium2 as pdf,json
path=next(Path('deliverables').glob('*.pdf'))
doc=Document(path.with_suffix('.docx'))
pages=PdfReader(path).pages
texts=[''.join(p.extract_text().split()) for p in pages]
print(len(texts),[s[:4]+s[26:38] for s in texts])
book=pdf.PdfDocument(str(path))
sheet=Image.new('RGB',(900,320*((len(book)+3)//4)),'#ddd')
for i,page in enumerate(book):
 im=page.render(scale=.37).to_pil()
 sheet.paste(im,((i%4)*225,(i//4)*320))
sheet.save('assets/preview.png')
assert len(texts)==12
body=''.join(texts)
paras=doc.paragraphs+[p for t in doc.tables for r in t.rows for c in r.cells for p in c.paragraphs]
missing=[p.text[:30] for p in paras if ''.join(p.text.split()) not in body]
print('Missing',missing[:8])
assert not missing and '[請' not in body
assert len(doc.paragraphs[next(i for i,p in enumerate(doc.paragraphs) if p.text=='摘要')+1].text)<=500
print('Content PASS')
if not json.loads(Path('report/team.json').read_text(encoding='utf-8-sig')):
 print('PENDING: team metadata')
 raise SystemExit(2)
