import sys,json
req=json.loads(sys.stdin.buffer.read())
if req['task']=='milp':
    from solver import optimize
    out=optimize(req['price'],req['cap'],req['budget'])
else:
    from agents import analyze
    out=analyze(req)
print(json.dumps(out,ensure_ascii=True,allow_nan=False))
