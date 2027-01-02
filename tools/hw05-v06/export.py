"""Publish the reviewed MAG1 evidence from the frozen v06 directory, without device dumps or binaries."""
from pathlib import Path
from statistics import median
from collections import Counter
import json,hashlib,csv,io,shutil,sys
assert __debug__
p=Path(sys.argv[1])
root=Path(__file__).resolve().parents[2]/'site/public/assets'
slug='hw05-m03a-v06'
imgs=root/slug
imgs.mkdir(exist_ok=True)
def dst(s):return root/'files'/(slug+s)
def sha(f):return hashlib.sha256(f.read_bytes()).hexdigest()
def read(f):return json.loads((p/f).read_text('utf8'))
def lines(f):return [json.loads(x) for x in (p/f).read_text('utf8').splitlines()]
def write(s,data):dst(s).write_bytes((json.dumps(data,ensure_ascii=False,indent=2)+'\n').encode())
bank=read('bank.json')
assert sha(p/'bank.json')=='c7566989ae0110fd9f38c959a1886b8199f45d5a43a2fba4d65b1d2f206162c9'
assert sha(p/'src/General.java')=='6d98612a329e300f87dd9b4f883bdf99ac3a68a3fe914fb1545cae1852dc44af'
raw=lines('live/records.jsonl')
with (p/'live/comparison.csv').open(encoding='utf8',newline='') as f:rows=list(csv.DictReader(f))
screens=read('live/screens.json')
s=read('live/summary.json')
keys=['raw','sem5','sem6','ref']
by={(r['case'],r['route']):r for r in rows}
assert len(bank)==96 and len(raw)==len(rows)==len(by)==len({r['run'] for r in raw})==384
assert set(by)=={(c,k) for c in bank for k in keys}
assert len(screens)==len(set(screens.values()))==385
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
    assert t['vs']['sem5']['changed']==[c for c in t['cases'] if by[c,'sem6']['final']!=by[c,'sem5']['final']]
assert all(by[c,'sem6']['raw']==by[c,'sem5']['raw']==by[c,'raw']['raw'] for c in bank)
for name,h in read('frozen.json').items():
    assert sha(p/name)==h,name
blind=dict(pairs=read('independent.json'),attribution=read('attribution.json'))
for label,f,v,count in [('blind','masked','reviews',114),('other','other','other-reviews',68)]:
    ballots=read('live/'+f+'-combined.json')
    votes=read('live/'+v+'-combined.json')
    assert len(ballots)==count and set(ballots)==set(votes)
    for h,b in ballots.items():
        c,a=b['case'],b['candidate']
        assert hashlib.sha256((c+'\n'+a).encode()).hexdigest()[:12]==h
        assert any(a in (by[c,k]['final'],by[c,k]['raw']) for k in keys)
    for (c,k),r in by.items():
        if (c in blind['pairs'])!=(label=='blind') or c in ('J13','U4') or not r['final']:continue
        h=hashlib.sha256((c+'\n'+r['final']).encode()).hexdigest()[:12]
        assert votes[h]==[r['passed']=='True',r['reason']]
    blind[label]=dict(masked=ballots,votes=votes)
assert len(blind['pairs'])==64
write('-blind.json',blind)
routes=('sem5','joint','sem6')
items=read('probes.json')
stats=read('offline.json')
assert len(items)==len({(r['id'],r['form']) for r in items})==711
for g,part in [('previous',items[:207]),('formats',items[207:591]),('new',items[591:]),('target',items[591:687]),('edge',items[687:])]:
    assert stats[g]['n']==len(part)
    for k in routes:
        n=Counter()
        for r in part:
            good,bad=(r[k][v]['final'] for v in ('good','bad'))
            n['pair_ok']+=good in r['allowed'] and (not bad or bad in r['allowed'])
            n['bad_repaired']+=bad in r['allowed']
            n['bad_held']+=not bad
            n['bad_leak']+=bool(bad) and bad not in r['allowed']
            n['good_held']+=not good
            n['good_ok']+=good in r['allowed']
        assert all(n[a]==stats[g][k][a] for a in n)
buf=io.StringIO()
writer=csv.writer(buf,lineterminator='\n')
writer.writerow('source id group form prompt kind input route rule final state'.split())
for r in items:
    for v in ('good','bad'):
        for k in routes:
            x=r[k][v]
            result=('correct' if v=='good' else 'repaired') if x['final'] in r['allowed'] else 'wrong' if x['final'] else 'held'
            writer.writerow([r['source'],r['id'],r['group'],r['form'] or 'original',r['prompt'],v,r[v],k,x['rule'],x['final'],result])
dst('-pairs.csv').write_bytes(buf.getvalue().encode())
write('-pairs.json',dict(samples=items,stats=stats))
for ext,f in [('.csv','live/comparison.csv'),('.jsonl','live/records.jsonl'),('-effect.csv','live/effect.csv'),('-history.json','history.json'),('-sensitivity.json','live/sensitivity.json')]:
    shutil.copyfile(p/f,dst(ext))
write('-candidate.json',dict(intervals=read('candidate/results.json'),recovery=read('candidate/recovery.json'),device_runs=0))
write('.json',dict(bank=bank,summary=s,grading=rows,identity=lines('live/identity.jsonl'),screens=screens,
    states=[dict(time=r['time'],label=r['label'],battery_c=int(next(x.split(':')[1] for x in r['state'] if 'temperature:' in x))/10) for r in lines('live/states.jsonl')],
    archive='8de797a561ad337a35044c6ff57496c9889a5fb8',bank_sha256=sha(p/'bank.json'),engine_sha256=sha(p/'src/General.java')))
print('Verified 384 records, 385 original screens, 182 masked judgments and 711 pairs.')
