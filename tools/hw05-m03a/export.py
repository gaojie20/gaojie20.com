"""Export the reviewed application screens and selected data fields only."""
from pathlib import Path
import hashlib,sys,json,shutil,csv,subprocess,re
root=Path(__file__).resolve().parents[2]
lab=Path(sys.argv[1]).resolve()
live=lab/'live/2027-01-02-USB'
research=lab/'research'
subprocess.run([sys.executable,'-B',live/'audit.py'],check=True)
assets=root/'site/public/assets'
dest=assets/'hw05-m03a'
dest.mkdir(exist_ok=True)
def load(f):return json.loads(f.read_text('utf8'))
def write(suffix,body):
    f=assets/'files'/('hw05-m03a'+suffix+'.json')
    f.write_bytes((json.dumps(body,ensure_ascii=False,indent=2)+'\n').encode())
def sha(f):return hashlib.sha256(f.read_bytes()).hexdigest()
def csvout(suffix,fields,records):
    with (assets/'files'/('hw05-m03a'+suffix+'.csv')).open('w',encoding='utf8',newline='') as f:
        writer=csv.DictWriter(f,fields,lineterminator='\n')
        writer.writeheader()
        for row in records:writer.writerow({k:row.get(k,'') for k in fields})
shots={}
for f in sorted((live/'screens').glob('*.png')):
    assert re.fullmatch(r'(?:[AB]-[TNX]\d\d(?:-bottom)?|\d\da?-[a-z0-9-]+)\.png',f.name)
    shots[f.name]=sha(f)
    shutil.copyfile(f,dest/f.name)
assert len(shots)==49
rows=[]
for line in (live/'observations.jsonl').read_text('utf8').splitlines():
    r=json.loads(line)
    assert r['screenshot'] in shots
    entry={k:r[k] for k in ['label','screenshot','status','prompt','output']}
    entry['kind']='release_previous_result_visible' if r['label']=='09-release' else ('cancel' if not r['metrics'] else 'generation')
    if entry['kind']=='release_previous_result_visible':entry['output']=''
    else:entry.update(r['metrics'])
    rows.append(entry)
fields=['label','kind','case','backend','mode','load','status','prompt','output','ui_first_set_ms','ui_final_set_ms','first_visible_ms','first_callback_ms','prepare_ms','total_ms','prompt_tokens','generated_tokens','text_callbacks','finish','caller_mask','digit_groups','app_pss_kib','screenshot']
csvout('',fields,rows)
csvout('-fixed',fields,[r for r in rows if r.get('case','custom')!='custom'])
csvout('-vulkan',fields,rows[-6:])
memory=[]
for x in (live/'gpu-memory.jsonl').read_text('utf8').splitlines():
    a=json.loads(x)
    memory.append(dict(phase=a['phase'],graphics_kib=int(re.search(r'Graphics:\s+(\d+)',a['kib'])[1]),pss_kib=int(re.search(r'TOTAL PSS:\s+(\d+)',a['kib'])[1])))
device=load(live/'identity.json')
write('',dict(device={k:device[k] for k in ['build','android','model','transport','offline_checked','apks','gguf_sha256','gguf_bytes']},rows=rows,comparison=load(live/'summary.json'),memory=memory,png_sha256=shots))
fw=load(research/'ww64.json')
sdk=load(research/'abi.json')
write('-sdk',dict(archives=load(research/'archives.json')['archives'],calibration=load(research/'calibration.json'),
    meig={k:sdk[k] for k in ['link','executed','ndk','api','imports']},
    firmware={k:fw[k] for k in ['scope','sdk_target','ww64_targets','parsed_config_equal','target_keys_compared','cross_link','undefined']},
    bytes_by_library={k:[sdk['files'][k]['bytes'],fw['ww64_libraries'][k]['bytes']] for k in ['libuniai.so','unisoc_NPU_backend.so']}))
