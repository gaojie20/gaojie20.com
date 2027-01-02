from pathlib import Path
import subprocess,concurrent.futures,sys
dist=Path('site/dist')
slug='hw05-m03a-v05'
paths=[x+lang for lang in ['','-en'] for x in [slug,'hw05','lab','hw05-m03a-v04']]
assets=[f.relative_to(dist).as_posix() for f in [*(dist/'assets'/slug).glob('*.*'),*(dist/'assets/files').glob(slug+'*')]]
assert len(assets)==242
def check(path):
    try:
        result=subprocess.run(['curl.exe','-fsSL','--max-time','25','--retry','1','https://gaojie20.com/'+path+(('?v='+sys.argv[1]) if len(sys.argv)>1 else '')],capture_output=True,timeout=55)
        if result.returncode:return (path,result.stderr[:100])
        data=result.stdout
        if path in paths:
            if path.startswith(slug):
                if data.count(b'data-choice=')!=76 or not all(i in data for i in [b'case-V39',b'case-B14',b'case-U4',b'hw05-m03a-v05-blind.json',b'sem5-V36.png',b'backChoices',b'pairs.csv',b'sem4-U4.png',b'variant-P001-unicode',b'variants.csv',b'candidate.json',b'case-H12',b'case-P2',b'case-K02',b'case-N02',b'case-A04',b'case-Q04']):return (path,len(data),data.count(b'data-choice='))
            elif ('./'+slug+('-en' if path.endswith('-en') else '')+'.html').encode() not in data:return (path,'missing link')
        elif data!=(dist/path).read_bytes():return (path,len(data),len((dist/path).read_bytes()))
    except Exception as exc:return (path,str(exc)[:120])
with concurrent.futures.ThreadPoolExecutor(max_workers=6) as pool:
    for items in ([paths] if '--pages' in sys.argv else [paths,assets]):
        failures=[i for i in pool.map(check,items) if i]
        print('verified',len(items)-len(failures),'of',len(items),'failures',failures[:10],flush=True)
        if failures:sys.exit(1)
