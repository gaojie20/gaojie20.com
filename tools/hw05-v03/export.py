"""Export only the reviewed, frozen first USB batch. No application or device dumps."""
from pathlib import Path
from collections import Counter
from statistics import median
import csv,hashlib,json,re,shutil,sys
if not __debug__:raise SystemExit('Run without -O')
p=Path(sys.argv[1]).resolve()
a=Path(__file__).resolve().parents[2]/'site/public/assets'
slug='hw05-m03a-v03'
imgs=a/slug
imgs.mkdir(exist_ok=True)
def dst(ext):return a/'files'/(slug+ext)
def read(name):return json.loads((p/name).read_text('utf8'))
def lines(name):return [json.loads(x) for x in (p/name).read_text('utf8').splitlines()]
def sha(f):return hashlib.sha256(f.read_bytes()).hexdigest()
def out(ext,x):dst(ext).write_bytes((json.dumps(x,ensure_ascii=False,indent=2)+'\n').encode())
s=read('followup/summary.json')
batches=sorted((p/'followup').glob('evening-*/records.jsonl'))
new=sorted([r for f in batches for r in lines(f)],key=lambda x:x['observed'])
assert len(new)==40
raw=lines('live/records.jsonl')+new
assert len(raw)==132
seen={(r['case'],r['route']) for r in new}
assert seen=={(c,k) for k,cs in read('live/summary.json')['missing'].items() for c in cs}
assert not any(c.startswith('B') for c,k in seen)

bank=read('bank.json')
credit=read('attribution.json')
ref=read('independent.json')
masked=read('live/masked.json')
votes=read('live/reviews.json')
hashes={**read('live/screens.json'),**read('followup/screens.json')}
dirs={f.parent.name:f.parent for f in batches}
assert sha(p/'bank.json')=='55148741b35225e2fe7407925e52a5bf2a532f1dccfae7a5a6a5391bceb4cd5b'
assert len(raw)==len({r['run'] for r in raw})==s['n']==132 and len(bank)==44
assert len(hashes)==s['png']==133 and len(masked)==len(votes)==29
assert set(hashes)=={r['screenshot'] for r in raw}|{'guard-import.png'}
with (p/'followup/comparison.csv').open(encoding='utf8',newline='') as f:rows=list(csv.DictReader(f))
lookup={(r['case'],r['route']):r for r in raw}
assert len(lookup)==len(rows)==len(raw)
assert len({(r['case'],r['route']) for r in rows})==132
fields=set('observed prompt screenshot case route rule guard_us backend load prepare_ms first_visible_ms total_ms prompt_tokens generated_tokens finish caller_mask model_first_ms ui_final_set_ms run raw final first_callback_ms text_callbacks mode'.split())
for r in rows:
    rec=lookup[r['case'],r['route']]
    assert rec.keys()<=fields and all(rec[k]==r[k] for k in rec.keys()&r.keys())
    assert r['prompt']==bank[r['case']] and r['passed'] in ('True','False')
    if r['case'].startswith('B'):
        k=hashlib.sha256((r['case']+'\n'+r['final']).encode()).hexdigest()[:12]
        pair=ref[int(r['case'][1:])-1]
        assert masked[k]==dict(case=r['case'],source=pair['src'],reference=pair['ref'],candidate=r['final'])
        assert votes[k]==[r['passed']=='True',r['reason']] and r['case'] in credit['credits']
for name,start,n,counts in [('blind',0,18,[15,15,13]),('priority',18,6,[4,6,3]),('extended_all',24,20,[s['extended_all'][k]['passed'] for k in ('v021','sem3','ref')])]:
    ids=list(bank)[start:start+n]
    assert s[name]['cases']==ids
    for route,total in zip(['v021','sem3','ref'],counts):
        group=[r for r in rows if r['case'] in ids and r['route']==route]
        assert len(group)==n and sum(r['passed']=='True' for r in group)==total==s[name][route]['passed']
        assert median(int(r['ui_final_set_ms']) for r in group if r['case']!='B01')==s[name][route]['median_final_ms']
    assert [c for c in ids if lookup[c,'v021']['raw']!=lookup[c,'sem3']['raw']]==s[name]['raw_differences']
for route,missing in s['missing'].items():assert missing==[c for c in bank if (c,route) not in lookup]
assert not any(s['missing'].values())
for key in ('v021','sem3','ref'):
    assert s['all'][key]['passed']==sum(r['passed']=='True' for r in rows if r['route']==key)
paths={r['screenshot']:r['batch'] for r in rows}
assert set(paths.values())=={'live'}|{'followup/'+name for name in dirs}
assert sum(batch!='live' for batch in paths.values())==40
for name,h in hashes.items():
    f=p/paths.get(name,'live')/'screens'/name
    assert re.fullmatch(r'[\w-]+\.png',name) and sha(f)==h and f.read_bytes().startswith(b'\x89PNG\r\n\x1a\n')
    shutil.copyfile(f,imgs/name)
assert set(hashes)=={f.name for f in imgs.glob('*.png')}
def state(row):
    text='\n'.join(row['state'])
    return dict(time=row['time'],label=row['label'],temperature_c=int(re.search(r'temperature:\s*(\d+)',text)[1])/10,
        ac='AC powered: true' in text,network='Active default network:' in text,service='org.benchmark.demo:llm_service' in text)
identity=lines('live/identity.jsonl')
extra=[]
for name,folder in dirs.items():
    info,=lines(folder/'identity.jsonl')
    assert any(old.get('sha256')==info['sha256'] and old.get('pkg')==info['pkg'] for old in identity)
    extra.append(dict(batch=name,checked=info['checked'],sha256=info['sha256'],states=[state(r) for r in lines(folder/'states.jsonl')]))

assert len(identity)==3 and all(set(record)<=set('checked build pkg sha256 gguf_sha256 bytes'.split()) for record in identity)
samples=read('contrast.json')
assert Counter(x['group'] for x in samples)==dict(roles=48,action_time=108,block=6,open_conflict=8)
assert sum(x['sem3']['passed'] for x in samples if x['group']=='open_conflict')==1
for ext,src in [('.csv','followup/comparison.csv'),('-followup.csv','followup/new.csv'),('-history.csv','history.csv'),('-contrast.json','contrast.json')]:
    shutil.copyfile(p/src,dst(ext))
dst('.jsonl').write_bytes((p/'live/records.jsonl').read_bytes()+b''.join(f.read_bytes() for f in batches))
assert [json.loads(x) for x in dst('.jsonl').read_text('utf8').splitlines()]==raw
out('-blind.json',dict(attribution=credit,seed=202701021700,pairs=ref,masked=masked,votes=votes))
out('.json',dict(study='HW05 M03-A · 0.3.0',date='2027-01-02',summary=s,bank=bank,records=raw,
    grading=[{k:r[k] for k in ['case','route','passed','reason','batch']} for r in rows],
    identity=identity,states=[state(r) for r in lines('live/states.jsonl')],first_end=read('live/end.json'),followup_batches=extra,
    policy=(p/'policy-tests.txt').read_text('utf8').splitlines(),png_sha256=hashes,attribution=credit))
for f in (a/'files').glob(slug+'*'):
    assert not re.search(r'(?i)[A-Z]:\\|/sdcard/|/data/user/|/storage/emulated|MGUGLM[0-9]+',f.read_text('utf8'))
print('Verified 132 completed runs, 40 follow-up results, 29 ballots, 133 photos and 170 synthetic probes.')
