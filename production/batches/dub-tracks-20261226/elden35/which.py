import json,sys
J=json.load(open('E:/YamyamProduction/dub-tracks/elden35/jobs/all.json',encoding='utf8')); l=sys.argv[1]; ids={int(x) for x in sys.argv[2].split(',')} if len(sys.argv)>2 else set(); u=[x for n in 'ab' for k,v in json.load(open(f'E:/YamyamProduction/dub-tracks/elden35/jobs/{n}.json',encoding='utf8'))['units'].items() if k==l for x in v]
hit={e['episode'] for i in ids for e in J['episodes'] if e['offset']<=u[i]['start']<e['offset']+e['duration']}
print(','.join(e['episode'] for e in J['episodes'] if e['episode'] not in hit)); print('held back',sorted(hit),file=sys.stderr)
