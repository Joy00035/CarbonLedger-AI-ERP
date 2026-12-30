"""Local agents share a typed case file. Model messages never authorize a posting."""
import json,re,base64,io
from pathlib import Path
from functools import lru_cache
from PIL import Image
from sklearn.feature_extraction.text import TfidfVectorizer
from llama_cpp import Llama,LlamaGrammar
from rapidocr_onnxruntime import RapidOCR

ROOT=Path(__file__).resolve().parent
KB=json.loads((ROOT/'factors.json').read_text(encoding='utf8'))
@lru_cache
def model():
    return Llama(model_path=str(ROOT.parent/'.models/qwen.gguf'),n_ctx=1536,n_threads=4,seed=17,verbose=False)
@lru_cache
def ocr():
    return RapidOCR(intra_op_num_threads=2,inter_op_num_threads=1)

def decide(role,prompt,options):
    grammar=LlamaGrammar.from_string('root ::= '+' | '.join(json.dumps(o) for o in options),verbose=False)
    out=model().create_chat_completion(messages=[{'role':'system','content':role},
        {'role':'user','content':prompt}],temperature=0,grammar=grammar,max_tokens=80)
    return out['choices'][0]['message']['content'].strip()

def reader(case,request):
    if request.get('image'):
        data=base64.b64decode(request['image'],validate=True)
        im=Image.open(io.BytesIO(data))
        if im.format not in ('JPEG','PNG') or im.width*im.height>6000000:raise ValueError('限 600 萬畫素以內的 PNG/JPEG')
        import numpy as np
        lines,_=ocr()(np.array(im.convert('RGB'))[:,:,::-1].copy())
        if not lines:raise ValueError('無法辨識')
        text='\n'.join(x[1] for x in lines)
        case['confidence']=round(min(float(x[2]) for x in lines),4)
    else:
        text=request.get('text','')
        case['confidence']=None
    case['text']=text[:600]
    if len(text)>600:raise ValueError('單據過長')
    pairs=[re.fullmatch(r'(DOC|SKU|ITEM|QTY)[:：] *(.+)',s.strip()) for s in text.strip().splitlines()]
    if len(pairs)!=4 or not all(pairs) or len({m[1] for m in pairs})!=4:raise ValueError('須提供 DOC、SKU、ITEM、QTY 各一行')
    fields={m[1]:m[2] for m in pairs}
    amount=re.fullmatch(r'([0-9]+(?:[.][0-9]{1,3})?) *(t|kWh|L)',fields['QTY'])
    if not amount or float(amount[1])<=0:raise ValueError('數量或單位不明')
    if not re.fullmatch('[A-Za-z0-9-]{2,32}',fields['DOC']):raise ValueError('單號格式不符')
    if not re.fullmatch('[A-Za-z一-龥 ]{1,35}',fields['ITEM']):raise ValueError('品名格式不符')
    case.update(item=fields['ITEM'],id=fields['DOC'],sku=fields['SKU'],qty=amount[1],unit=amount[2])
    if case['confidence'] is not None and case['confidence']<.90:raise ValueError('最低行辨識分數低於 0.90')
    labels=[k['label'] for k in KB]
    case['category']=decide('Classify the item. Output one English category.', 'Categories: '+', '.join(labels)+'\nItem: '+case['item']+'\nCategory:',labels+['UNKNOWN'])
    return case['category']

def retrieve(c):
    vec=TfidfVectorizer(analyzer='char',ngram_range=(1,3))
    docs=vec.fit_transform([d['keywords'] for d in KB])
    sims=(docs@vec.transform([c['item']]).T).toarray().ravel()
    ranking=sorted(range(len(KB)),key=lambda i:-sims[i])
    hits=[dict(KB[i],similarity=round(float(sims[i]),4)) for i in ranking[:2]]
    c['hits']=hits
    if hits[0]['similarity']<.18 or hits[0]['similarity']-hits[1]['similarity']<.10:raise ValueError('檢索無明確匹配')
    choices=[f"{h['id']} {h['label']} {h['factor']} per {h['unit']}" for h in hits]
    c['citation']=decide('Choose the evidence matching the item. Copy the complete matching line.',
        'Evidence:\n'+'\n'.join(choices)+'\nItem: '+c['item']+'\nMatching line:',choices+['UNKNOWN'])
    if c['citation']!=choices[0]:raise ValueError('引用與首選證據不一致')
    # Generate a review note using only the accepted evidence. Never parse it as ledger data.
    hit=hits[0]
    # Keep the explanation grounded in the retrieved source, including its mass unit.
    def notes(h):
        co2='tCO₂e' if h['unit']=='t' else 'kgCO₂e'
        ref=f"[{h['id']}] {h['label']} · {h['factor']} {co2}/{h['unit']} · Scope {h['scope']}"
        return [ref+'。請核對重量與材質。',ref+'。請核對電表與期間。',ref+'。請核對油品與公升數。']
    options=sum([notes(h) for h in hits],[])
    note=decide('Select the cited factor and appropriate review instruction. Copy exactly one line.',
        'Item: '+c['item']+' Evidence: '+c['citation']+'\n'+'\n'.join(options),options)
    if note==notes(hit)[{'PO':0,'WO':1,'FO':2}[hit['type']]]: c['note']=note
    return c['citation']

def audit(c):
    hit=c['hits'][0]
    if c['category']!=hit['label'] or c['unit']!=hit['unit'] or c['sku'] not in hit['sku']:
        raise ValueError('分類、單位或產品與係數庫衝突')
    if c['item'].casefold() not in hit['keywords'].casefold().split():raise ValueError('品名未登錄，須人工查核')
    # Internal quality scale, NOT external assurance.
    c['dqr']=round(.30*1+.25*3+.20*3+.25*(2 if (c['confidence'] or 0)>=.95 else 3),2)
    return '模擬係數 v1，DQR '+str(c['dqr'])+'，須人工核對來源'

def propose(c):
    h=c['hits'][0]
    c['raw']=' '.join([c['id'],c['sku'],h['type'],c['qty'],c['unit'],str(h['factor'])])
    return c['raw']

def analyze(req):
    c={'trace':[],'version':'simulation-v1'}
    for name,agent in [('辨識與分類',lambda c:reader(c,req)),('檢索與引用',retrieve),('品質稽核',audit),('分錄建議',propose)]:
        try:c['trace'].append([name,agent(c)])
        except ValueError as e:
            c['blocked']=str(e);c['trace'].append([name,str(e)]);break
    return c
