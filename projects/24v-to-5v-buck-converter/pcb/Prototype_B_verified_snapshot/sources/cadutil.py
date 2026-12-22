import re,json,uuid
from pathlib import Path
class Q(str):pass
def parse(s):
 toks=re.findall(r'"(?:\\.|[^"\\])*"|[()]|[^\s()]+',s); stack=[]; root=None
 for t in toks:
  if t=='(':
   a=[]
   if stack: stack[-1].append(a)
   stack.append(a)
  elif t==')':root=stack.pop()
  else:stack[-1].append(Q(json.loads(t)) if t.startswith('"') else t)
 return root
def dump(x):
 if isinstance(x,list):return '('+' '.join(dump(a) for a in x)+')'
 return json.dumps(str(x),ensure_ascii=False) if isinstance(x,Q) else str(x)
def kids(a,k):return [x for x in a if isinstance(x,list) and x and x[0]==k]
def get(a,k):return next((x for x in a if isinstance(x,list) and x and x[0]==k),None)
def uid(s):return str(uuid.uuid5(uuid.NAMESPACE_URL,'bhawani-power-proto-a:'+s))
def walk(a):
 yield a
 if isinstance(a,list):
  for x in a:
   if isinstance(x,list):yield from walk(x)
