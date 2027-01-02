"""Publish the reviewed WW60-1 study only. Source is the v02 directory, never a device dump."""
from pathlib import Path
import csv,hashlib,json,re,shutil,sys,statistics
if not __debug__:raise SystemExit('Use Python without -O')
base=Path(sys.argv[1]).resolve()
live=base/'live'
a=Path(__file__).resolve().parents[2]/'site/public/assets'
name='hw05-m03a-v021'
d=a/name
d.mkdir(exist_ok=True)
def file(s):return a/'files'/(name+s)
def sha(f):return hashlib.sha256(f.read_bytes()).hexdigest()
def obj(f):return json.loads(f.read_text('utf8'))
def lines(f):return [json.loads(s) for s in f.read_text('utf8').splitlines()]
def select(r,fields):return {k:r[k] for k in fields.split() if k in r}
def save(f,data):f.write_bytes((json.dumps(data,ensure_ascii=False,indent=2)+'\n').encode())
index={}
def image(src,digest,alias=None):
    dst=alias or src.name
    assert re.fullmatch(r'[\w-]+\.png',dst) and dst not in index
    assert sha(src)==digest and src.read_bytes()[:8]==b'\x89PNG\r\n\x1a\n'
    index[dst]=digest
    shutil.copyfile(src,d/dst)
rows=lines(live/'records.jsonl')
extra=lines(live/'extra/results.jsonl')
repeat=lines(live/'repeats.jsonl')
trial=lines(base/'attempt-1/records.jsonl')
assert [len(x) for x in [rows,extra,repeat,trial]]==[66,8,4,2]
allowed=set('observed prompt screenshot case route rule guard_us backend load prepare_ms first_visible_ms total_ms prompt_tokens generated_tokens finish caller_mask model_first_ms ui_final_set_ms run raw final first_callback_ms text_callbacks mode'.split())
for r in [*rows,*repeat,*trial]:assert r.keys()<=allowed
assert len({r['run'] for r in rows})==66
assert all(set(x)==set('observed id route prompt verdict answer source metrics screenshot'.split()) for x in extra)
with (live/'comparison.csv').open(encoding='utf8',newline='') as f:
    table=list(csv.DictReader(f))
assert len(table)==66
cases=list(dict.fromkeys(x['case'] for x in table))
assert len(cases)==22
lookup={(x['case'],x['route']):x for x in rows}
summary=obj(live/'summary.json')
withheld=obj(live/'withheld.json')
assert len(withheld)==4
for x in table:
    r=lookup[x['case'],x['route']]
    assert all(r[k]==v for k,v in x.items() if k in r)
    assert x['pass'] in ('True','False')
    if x['recaptured']=='True':
        rerun,=[z for z in repeat if z['screenshot']==x['image']]
        assert all(r[k]==rerun[k] for k in ['prompt','raw','final','rule','case','route'])
        assert r['screenshot'] in withheld
    else:assert r['screenshot']==x['image']
    assert x['image'] not in withheld
for e in ['cpu','guard','ref']:
    group=[x for x in table if x['route']==e]
    assert [r['case'] for r in group]==cases
    assert sum(x['pass']=='True' for x in group)==summary[e]['passed']
    assert statistics.median(int(r['ui_final_set_ms']) for r in group[1:])==summary[e]['completion_median_ms']
for c in cases:
    assert len({lookup[c,k]['prompt'] for k in ('cpu','guard','ref')})==1
    assert lookup[c,'cpu']['raw']==lookup[c,'guard']['raw']
    assert all(lookup[c,k]['raw']==lookup[c,k]['final'] for k in ('cpu','ref'))
for folder,expected in [(live/'screens',{r['image'] for r in table}|{'guard-import.png'}),(live/'extra',{r['screenshot'] for r in extra})]:
    sums=obj(folder.parent/'screens.json' if folder.name=='screens' else folder/'screens.json')
    assert set(sums)==expected
    for n in expected:image(folder/n,sums[n])
for n in ['guard-import.png','cpu-T01.png','guard-T01.png','guard-T02-error.png']:
    src=base/'attempt-1'/n
    image(src,sha(src),'attempt-'+n)
assert len(index)==79 and set(index)=={f.name for f in d.glob('*.png')}
shutil.copyfile(live/'comparison.csv',file('.csv'))
shutil.copyfile(live/'records.jsonl',file('.jsonl'))
with file('-extra.csv').open('w',encoding='utf8',newline='') as fp:
    wr=csv.DictWriter(fp,list(extra[0]),lineterminator='\n')
    wr.writeheader()
    for x in extra:wr.writerow({**x,'source':'\n'.join(x['source'])})
def state(s):
    t='\n'.join(s['state'])
    return dict(time=s['time'],label=s['label'],battery_C=int(re.search(r'temperature:\s*(\d+)',t)[1])/10,
        level=int(re.search(r'level:\s*(\d+)',t)[1]),AC='AC powered: true' in t,default_network=bool(re.search('Active default network: [0-9]+',t)),llm_process='org.benchmark.demo:llm_service' in t)
identity=[select(r,'checked build pkg sha256 gguf_sha256 bytes') for r in lines(live/'identity.jsonl')]
known=obj(base.parents[1]/'2027-01-02/HW05-roadmap-v2/grading.json')
targets={k:v.get('expected',v.get('required')) for k,v in known.items()}
targets.update({k:x for k,_,x in obj(base/'challenge.json')})
assert set(targets)==set(cases)
save(file('.json'),dict(study='HW05-M03-A 0.2.1',date='2027-01-02',android=15,identity=identity,summary=summary,
    targets=targets,records=rows,grading=[select(x,'case route pass reason image recaptured') for x in table],
    repeats=repeat,withheld_sha256=withheld,extra=extra,extra_inputs=obj(live/'extra/inputs.json'),states=[state(s) for s in lines(live/'states.jsonl')],
    interrupted=[{**x,'screenshot':'attempt-'+x['screenshot']} for x in trial],policy_checks=(base/'policy-tests.txt').read_text('utf8').splitlines(),
    png_sha256=dict(sorted(index.items()))))
for f in (file('.json'),file('.csv'),file('.jsonl'),file('-extra.csv')):
    assert not re.search(r'(?i)[A-Z]:\\|/sdcard/|/data/user/|/storage/emulated|MGUGLM[0-9]+',f.read_text('utf8'))
print('Verified 66 + 8 + 4 + 2 observations and',len(index),'PNG files.')
