import sys,json,base64
from pathlib import Path
sys.path.insert(0,'app')
from agents import analyze
out=[]
for file in sorted(Path('assets').glob('TX-*.png')):
    c=analyze({'image':base64.b64encode(file.read_bytes()).decode()})
    print(file,c['trace'])
    out.append(c)
Path('validation/ai.json').write_text(json.dumps(out,ensure_ascii=False,indent=2),encoding='utf8')
assert [x.get('raw') for x in out]==['TX-123 M12 PO 1450 t 1.2','TX-234 M12 WO 800000 kWh 0.474','TX-345 S45C FO 500 L 2.606','TX-456 AL6061 PO 620 t 4.82',None]
