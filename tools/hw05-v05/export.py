"""Publish the reviewed MAG1 evidence from the frozen v05 directory, without device dumps or binaries."""
from pathlib import Path
from statistics import median
from collections import Counter
import json,hashlib,csv,io,shutil,sys
assert __debug__
p=Path(sys.argv[1])
root=Path(__file__).resolve().parents[2]/'site/public/assets'
slug='hw05-m03a-v05'
imgs=root/slug
imgs.mkdir(exist_ok=True)
def dst(s):return root/'files'/(slug+s)
def sha(f):return hashlib.sha256(f.read_bytes()).hexdigest()
def read(f):return json.loads((p/f).read_text('utf8'))
def lines(f):return [json.loads(x) for x in (p/f).read_text('utf8').splitlines()]
def write(s,data):dst(s).write_bytes((json.dumps(data,ensure_ascii=False,indent=2)+'\n').encode())
bank=read('bank.json')
assert sha(p/'bank.json')=='93f5caa2b250216566761d4aabbc92a17e0e468697bf831f43675c13d42b8ca2'
assert sha(p/'src/Context.java')=='0003500d459d89e0985e9b9087c5dcefd653b74b3cec8484c67339ad6ca28623'
raw=lines('live/records.jsonl')
with (p/'live/comparison.csv').open(encoding='utf8',newline='') as f:rows=list(csv.DictReader(f))
screens=read('live/screens.json')
s=read('live/summary.json')
keys=['sem4','sem5','ref']
by={(r['case'],r['route']):r for r in rows}
assert len(bank)==76 and len(raw)==len(rows)==len(by)==len({r['run'] for r in raw})==228
assert set(by)=={(c,k) for c in bank for k in keys}
assert len(screens)==len(set(screens.values()))==229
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
    assert t['changed']==[c for c in t['cases'] if by[c,'sem4']['final']!=by[c,'sem5']['final']]
assert all(by[c,'sem4']['raw']==by[c,'sem5']['raw'] for c in bank)
for name,h in read('frozen.json').items():
    assert sha(p/name)==h,name
blind=dict(pairs=read('independent.json'),attribution=read('attribution.json'))
for label,f,v,count in [('blind','masked','reviews',82),('other','other','other-reviews',65)]:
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
assert len(blind['pairs'])==48
write('-blind.json',blind)
routes=('sem4','patch','sem5')
pairs,variants=read('pairs.json'),read('variants.json')
stats,forms=read('offline.json'),read('sensitivity.json')
spacing,duration=read('candidate/spacing.json'),read('candidate/duration.json')
assert len(pairs)==len({r['id'] for r in pairs})==207
assert len(variants)==len({(r['form'],r['id']) for r in variants})==384
def check(part,group):
    assert group['n']==len(part)
    for k in routes:
        n=Counter()
        for r in part:
            good,bad=(r[k][v]['final'] for v in ('good','bad'))
            for field,allowed in [('pair_ok',r['allowed']),('pair_literal',r['accepted'])]:
                n[field]+=good in allowed and (not bad or bad in allowed)
            n['bad_fixed']+=bad in r['allowed']
            n['bad_held']+=not bad
            n['bad_leak']+=bool(bad) and bad not in r['allowed']
            n['good_held']+=not good
            n['good_ok']+=good in r['allowed']
        assert all(n[a]==group[k][a] for a in n)
for g,part in [('legacy',pairs[:95]),('all',pairs),('target',pairs[95:191]),('stress',pairs[191:])]:
    check(part,stats[g])
for form,r in spacing['forms'].items():
    check([v for v in variants if v['form']==form],forms[form])
    assert forms[form]['sem5']['pair_ok']==r['baseline'] and r['candidate']==96
for x in duration['changes']:
    base=by[x['case'],'sem5']
    assert x['before']==[base['rule'],base['final']] and x['raw']==base['raw']
for suffix,items,groups in [('-pairs',pairs,stats),('-variants',variants,forms)]:
    buf=io.StringIO()
    writer=csv.writer(buf,lineterminator='\n')
    writer.writerow('id group form prompt kind input route rule final state'.split())
    for r in items:
        for v in ('good','bad'):
            for k in routes:
                x=r[k][v]
                result=('correct' if v=='good' else 'repaired') if x['final'] in r['allowed'] else 'wrong' if x['final'] else 'held'
                writer.writerow([r['id'],r['group'],r.get('form','original'),r['prompt'],v,r[v],k,x['rule'],x['final'],result])
    dst(suffix+'.csv').write_bytes(buf.getvalue().encode())
    write(suffix+'.json',dict(samples=items,stats=groups))
for ext,f in [('.csv','live/comparison.csv'),('.jsonl','live/records.jsonl'),('-effect.csv','live/effect.csv'),('-history.json','historical.json')]:
    shutil.copyfile(p/f,dst(ext))
write('-candidate.json',dict(spacing=spacing,duration=duration,device_runs=0))
write('.json',dict(bank=bank,summary=s,grading=rows,effect=read('live/effect.json'),identity=lines('live/identity.jsonl'),screens=screens,
    states=[dict(time=r['time'],label=r['label'],battery_c=int(next(x.split(':')[1] for x in r['state'] if 'temperature:' in x))/10) for r in lines('live/states.jsonl')],
    archive='8cf3d6398d3cd249125ad7ebf0e643fe7f9e6e4f',bank_sha256=sha(p/'bank.json'),engine_sha256=sha(p/'src/Context.java')))
print('Verified 228 records, 229 original screens, 147 masked judgments, 207 pairs and 384 variations.')
