"""Append the second MA1 session to the USB pilot. Only for reviewed screenshot sets."""
from pathlib import Path
import sys,json,csv,re,shutil,hashlib,subprocess
root=Path(__file__).resolve().parents[2]
study=Path(sys.argv[1]).resolve()/'live'/'2027-01-02-cross'
subprocess.run([sys.executable,'-B',str(study/'audit.py')],check=True,stdout=subprocess.DEVNULL)
assets=root/'site/public/assets'
dest=assets/'hw05-m03a-cross'
dest.mkdir(exist_ok=True)
def load(name):return json.loads((study/name).read_text('utf8'))
csvfile=study/'trials.csv'
with csvfile.open(encoding='utf8',newline='') as fp:
    results=list(csv.DictReader(fp))
assert len(results)==48 and all(r['correct'] in ('True','False') for r in results)
report=load('summary.json')
assert report['formal_gate'] is False
for r in results:
    for key in ['extra_top','correct']:r[key]=r[key]=='True'
    for key in ['first_ms','final_ms']:r[key]=int(r[key])
    del r['default_network_after']
csvdest=assets/'files/hw05-m03a-cross.csv'
with csvdest.open('w',encoding='utf8',newline='') as f:
    writer=csv.DictWriter(f,fieldnames=list(results[0]),lineterminator='\n')
    writer.writeheader()
    writer.writerows(results)
pics=load('png-sha256.json')
for n,digest in pics.items():
    assert re.fullmatch(r'(S[12]B[12]-([01]\d(-top)?|first|warm[12])|(bit|short)-(recover|reject))\.png',n),n
    src=study/'screens'/n
    assert hashlib.sha256(src.read_bytes()).hexdigest()==digest
    shutil.copyfile(src,dest/n)
cases=[json.loads(line) for line in (study/'screens/observations.jsonl').read_text('utf8').splitlines()]
other=[{k:r[k] for k in ('label','screenshot','status','prompt','output','metrics')} for r in cases if not re.fullmatch(r'S[12]B[12]-\d\d',r['label'])]
assert len(other)==16
report['default_network_seen']=sum(v for k,v in report.pop('default_after').items() if k.isnumeric())
data=dict(rows=results,stats=report,other=other,png_sha256=pics)
csvdest.with_suffix('.json').write_bytes((json.dumps(data,ensure_ascii=False,indent=2)+'\n').encode())
print(len(results),'trials,',len(other),'ancillary events,',len(pics),'screenshots')
