"""Static structure, schema, model references and data contract checks.
Optional --official-schema checks public PBIR schemas; not a Desktop runtime test.
"""
import argparse,json,urllib.request
from pathlib import Path
import pandas as pd
from build_reports import CONFIG
ROOT=Path(__file__).resolve().parents[1]
def validate():
    ap=argparse.ArgumentParser();ap.add_argument('--official-schema',action='store_true');args=ap.parse_args()
    if args.official_schema:
        import jsonschema
        from referencing import Registry, Resource
        from functools import lru_cache
        @lru_cache(maxsize=256)
        def retrieve(uri):
            if not uri.startswith('https://developer.microsoft.com/json-schemas/fabric/'):
                raise ValueError(f'Unexpected schema URL {uri}')
            with urllib.request.urlopen(uri,timeout=30) as f: return Resource.from_contents(json.load(f))
        registry=Registry(retrieve=retrieve)
    result={}
    for p,c in CONFIG.items():
        d=ROOT/p; schema=json.loads((d/'schema.json').read_text())
        model=json.loads((d/'report'/'Enterprise.SemanticModel'/'model.bim').read_text())['model']
        tables={t['name']:{col['name'] for col in t['columns']}|{m['name'] for m in t.get('measures',[])} for t in model['tables']}
        assert set(tables)==set(schema)
        fact=c['fact']; frames={}
        if (d/'data').exists():
            for n,cols in schema.items():
                frames[n]=pd.read_csv(d/'data'/f'{n}.csv',low_memory=False)
                assert list(frames[n].columns)==list(cols)
            for dim,key in c['links'].items():
                assert not frames[dim][key].duplicated().any()
                assert frames[dim][key].notna().all()
                assert set(frames[fact][key])<=set(frames[dim][key])
            assert len(frames[fact])==json.loads((d/'qa.json').read_text())['fact_rows']
        for rel in model['relationships']:
            assert rel['fromColumn'] in tables[rel['fromTable']]
            assert rel['toColumn'] in tables[rel['toTable']]
        files=list((d/'report'/'Enterprise.Report').rglob('*.json'))+list((d/'report'/'Enterprise.Report').glob('*.pbir'))
        visuals=0
        for f in files:
            ob=json.loads(f.read_text())
            if args.official_schema and '$schema' in ob:
                sch=retrieve(ob['$schema']).contents
                errors=list(jsonschema.Draft7Validator(sch,registry=registry).iter_errors(ob))
                if errors: raise ValueError(f'{f}: '+ '; '.join(str(list(e.path))+': '+e.message[:300] for e in errors[:5]))
            if f.name=='visual.json':
                visuals+=1
                assert ob['name']==f.parent.name
                pos=ob['position']; assert pos['x']>=0 and pos['y']>=0 and pos['x']+pos['width']<=1280 and pos['y']+pos['height']<=720
                for role in ob['visual']['query']['queryState'].values():
                    for pr in role['projections']:
                        v=next(iter(pr['field'].values()))
                        assert v['Property'] in tables[v['Expression']['SourceRef']['Entity']]
        assert visuals==8, (p, visuals)
        result[p]={'visuals':visuals,'model_relationships':len(model['relationships']),'measures':len(c['measures']),'schema_check':'PASS' if args.official_schema else 'NOT RUN','local_data_relationship_check':'PASS' if frames else 'SKIPPED (no downloaded data)','desktop_runtime':'PENDING'}
        print(p,'PASS',result[p],flush=True)
    (ROOT/'static-report-validation.json').write_text(json.dumps(result,indent=2)+'\n')
if __name__=='__main__':validate()
