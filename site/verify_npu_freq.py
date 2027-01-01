"""Check the public HW-05 frequency tables and the two built article pages. No device needed."""
from pathlib import Path
import csv
root=Path(__file__).resolve().parent
def data(suffix):
    path=Path('assets/files/hw05-npu-freq'+suffix+'.csv')
    assert (root/'dist'/path).read_bytes()==(root/'public'/path).read_bytes()
    with (root/'public'/path).open(encoding='utf-8') as stream:
        return list(csv.DictReader(stream))
runs,states,calls,samples=map(data,('', '-states','-calls','-samples'))
assert [len(x) for x in (runs,states,calls,samples)]==[6,36,936,1133]
assert [(int(r['rows']),int(r['run'])) for r in runs]==[(n,i) for n in (128,1024) for i in range(1,4)]
hz=[307200000,384000000,500000000,614400000,768000000,1000000000]
times=[0]*6
joint=active=hits=0
previous=721
for r in runs:
    def group(source):
        return [x for x in source if x['rows']==r['rows'] and x['run']==r['run']]
    t,c,x=map(group,(states,calls,samples))
    assert [int(s['freq_hz']) for s in t]==hz
    assert all(s['opp_available']=='1' and s['opp_turbo']=='0' for s in t)
    ms=[int(s['after_ms'])-int(s['before_ms']) for s in t]
    assert ms==[int(s['delta_ms']) for s in t] and min(ms)>=0
    assert sum(ms)==int(r['window_ms']) and ms[-1]==int(r['time_at_1ghz_ms'])
    times=[a+b for a,b in zip(times,ms)]
    assert int(r['completed_before'])==previous
    previous=int(r['completed_after'])
    assert previous-int(r['completed_before'])==len(c)==int(r['calls'])
    assert len(c)==(240 if r['rows']=='128' else 72)
    assert all(int(y['index'])==i and int(y['compute_ns'])>0 and int(y['max_abs_lsb'])<=1
               and int(y['over_one_lsb'])==0 and int(y['outputs'])==int(r['rows'])*1536 for i,y in enumerate(c))
    assert int(x[0]['elapsed_ms'])==0 and int(x[-1]['completed_since_start'])==len(c)
    assert all(int(y['sample'])==i and int(y['cur_hz']) in hz and int(y['target_hz']) in hz
               and int(y['policy_max_hz'])<=hz[-1] for i,y in enumerate(x))
    a=[y for y in x if y['gate']=='1' and y['runtime']=='active']
    b=[y for y in a if int(y['cur_hz'])==hz[-1]]
    assert len(a)==int(r['active_samples']) and len(b)==int(r['samples_at_1ghz'])
    assert {int(y['clk_hz']) for y in a}=={hz[0]}
    assert max(int(y['cur_hz']) for y in a)==int(r['sampled_max_hz'])
    active+=len(a)
    if r['rows']=='1024':
        hits+=len(b)
        joint+=sum(y['force_npu_freq_raw']=='1000000' and y['target_hz']=='1000000000' for y in b)
assert (previous,active,hits,joint)==(1657,408,49,47)
assert times==[22152,776,1296,1312,1992,2772]
for suffix in ('','-en'):
    text=(root/'dist'/('hw05-npu-freq'+suffix+'.html')).read_text(encoding='utf-8')
    assert all(f'{v:,}' in text for v in times)
    assert all(f'data-state="{v}"' in text for v in hz)
print('Verified six runs, 936 calls, 1133 samples, 36 deltas, two pages.',times)
