import json,sys
p='voz_plan.json';d=json.load(open(p))
start=int(sys.argv[1]);ids=sys.argv[2:]
for i,g in enumerate(ids): d['units'][start-1+i]['gen']=g
json.dump(d,open(p,'w'),ensure_ascii=False,indent=1)
