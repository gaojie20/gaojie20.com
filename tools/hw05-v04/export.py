"""Publish the reviewed MAG1 evidence from the frozen v04 directory, without device dumps or binaries."""
from pathlib import Path
from statistics import median
from collections import Counter
import json,hashlib,csv,io,shutil,sys
assert __debug__
p=Path(sys.argv[1])
root=Path(__file__).resolve().parents[2]/'site/public/assets'
slug='hw05-m03a-v04'
imgs=root/slug
imgs.mkdir(exist_ok=True)
def dst(s):return root/'files'/(slug+s)
def sha(f):return hashlib.sha256(f.read_bytes()).hexdigest()
def read(f):return json.loads((p/f).read_text('utf8'))
def lines(f):return [json.loads(x) for x in (p/f).read_text('utf8').splitlines()]
def write(s,data):dst(s).write_bytes((json.dumps(data,ensure_ascii=False,indent=2)+'\n').encode())
bank=read('bank.json')
assert sha(p/'bank.json')=='25b671ad0f6fe76fcd1d49417eb5f2c5dbe1f6dec4e1bfc06085bdf187cefe90'
assert sha(p/'src/Meaning.java')=='40ad4a195ff307c0ada4677e6bb57e9acda92e97146ffed275e4c4c70e2752af'
raw=lines('live/records.jsonl')
with (p/'live/comparison.csv').open(encoding='utf8',newline='') as f:rows=list(csv.DictReader(f))
screens=read('live/screens.json')
s=read('live/summary.json')
keys=['sem3','sem4','ref']
by={(r['case'],r['route']):r for r in rows}
assert len(bank)==52 and len(raw)==len(rows)==len(by)==len({r['run'] for r in raw})==156
assert set(by)=={(c,k) for c in bank for k in keys}
assert len(screens)==len(set(screens.values()))==157
assert set(screens)=={r['screenshot'] for r in raw}|{'guard-import.png'}
for r in raw:
    c,k=r['case'],r['route']
    row=by[c,k]
    assert all(row[f]==r[f] for f in row.keys() & r.keys()) and bank[c]==r['prompt']
    assert r['screenshot']==k+'-'+c+'.png'
    assert r['backend']==('FIH' if k=='ref' else 'CPU')
    assert not any(x in json.dumps(r) for x in ['serial','/sdcard','/data/','@gmail','\\\\Users'])
for name in screens:
    assert Path(name).name==name and name.endswith('.png')
    f=p/'live/screens'/name
    assert sha(f)==screens[name]
    shutil.copyfile(f,imgs/name)
for g,t in s.items():
    if not isinstance(t,dict) or 'cases' not in t:continue
    for k in keys:
        part=[by[c,k] for c in t['cases']]
        assert t[k]['passed']==sum(x['passed']=='True' for x in part)
        assert t[k]['failed']==[r['case'] for r in part if r['passed']=='False']
        assert t[k]['median_final_ms']==median(int(r['ui_final_set_ms']) for r in part)
    assert t['changed']==[c for c in t['cases'] if by[c,'sem3']['final']!=by[c,'sem4']['final']]
assert all(by[c,'sem3']['raw']==by[c,'sem4']['raw'] for c in bank)
blind=dict(pairs=read('independent.json'),attribution=read('attribution.json'),masked=read('live/masked.json'),votes=read('live/reviews.json'))
assert len(blind['pairs'])==32 and len(blind['masked'])==52
for h,ballot in blind['masked'].items():
    c,a=ballot['case'],ballot['candidate']
    assert hashlib.sha256((c+'\n'+a).encode()).hexdigest()[:12]==h
    matching=[by[c,k] for k in keys if by[c,k]['final']==a]
    assert matching and all([r['passed']=='True',r['reason']]==blind['votes'][h] for r in matching)
pairs=read('pairs.json')
stats=read('pair-stats.json')
assert len(pairs)==95
buf=io.StringIO()
cols='id group prompt kind input route rule final state'.split()
w=csv.writer(buf,lineterminator='\n')
w.writerow(cols)
for i,r in enumerate(pairs,1):
    for kind in ['good','bad']:
        for k in keys[:2]:
            x=r[k][kind]
            expected=('correct' if kind=='good' else 'repaired') if x['final'] in r['accepted'] else 'wrong' if x['final'] else 'held'
            assert x['state']==expected
            w.writerow([i,r['group'],r['prompt'],kind,r[kind],k,x['rule'],x['final'],expected])
for k in keys[:2]:
    for group,part in stats[k].items():
        for kind in ['good','bad']:
            assert Counter(r[k][kind]['state'] for r in pairs if group in ['all',r['group']])==part[kind]
candidate=read('candidate/diagnostics.json')
assert candidate['post_unblinding'] and candidate['device_runs']==0
assert all(by[r['case'],'sem4']['final']==r['before'] for r in candidate['changes'])
for ext,f in [('.csv','live/comparison.csv'),('.jsonl','live/records.jsonl'),('-candidate.json','candidate/diagnostics.json')]:
    shutil.copyfile(p/f,dst(ext))
dst('-pairs.csv').write_bytes(buf.getvalue().encode())
write('-pairs.json',dict(pairs=pairs,stats=stats))
write('-blind.json',blind)
write('.json',dict(bank=bank,summary=s,grading=rows,identity=lines('live/identity.jsonl'),screens=screens,
    states=[dict(time=r['time'],label=r['label'],battery_c=int(next(x.split(':')[1] for x in r['state'] if 'temperature:' in x))/10) for r in lines('live/states.jsonl')],
    archive='7b0246898beb1643cc3506aeaab1bf0ef1ae1d70',bank_sha256=sha(p/'bank.json'),engine_sha256=sha(p/'src/Meaning.java')))
print('Verified and exported 156 trials, 157 original PNGs, 52 ballots and 380 decisions on 95 pairs.')