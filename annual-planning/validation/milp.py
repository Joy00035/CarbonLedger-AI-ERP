from pathlib import Path
import json,sys,subprocess
sys.path.insert(0,'app')
from solver import optimize
cases=[]
for price,cap,budget in [(0,0,0),(2975,40,3000000),(2975,40,10000000),(500,60,1000000),(1000,20,800000),(6000,55,2000000),(2975,40,3025905)]:
    result=optimize(price,cap,budget)
    script=f"console.log(JSON.stringify(require('./app/model').solve({price},{cap}).feasible.filter(x=>x.cost<={budget}).sort((a,b)=>a.score-b.score)[0]))"
    expected=json.loads(subprocess.check_output(['node','-e',script]))
    assert abs(expected['score']-result['score'])<.001 and result['cost']<=budget
    cases.append(dict(price=price,cap=cap,expected=expected,milp=result))
Path('validation/milp.json').write_text(json.dumps(cases,indent=2))
print(len(cases),'MILP cases PASS')
