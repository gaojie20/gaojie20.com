"""Refresh the archive, hardware images, graphs and font subsets."""
from pathlib import Path
import json, shutil, re, csv
from fontTools import subset
from fontTools.ttLib import TTFont
base=Path(__file__).resolve().parent
root=base.parent
assets=base/'public/assets'
assets.mkdir(exist_ok=True,parents=True)
archive=json.loads((base/'src/archive.json').read_text('utf8'))
titles=(base/'src/titles.txt').read_text('utf8').strip().splitlines()
assert len(archive)==len(titles)==105
for row,title in zip(archive,titles):row[4:]=[title]
(base/'src/archive.json').write_text(json.dumps(archive,ensure_ascii=False),'utf8')
for n in ['horizontal-standard','horizontal-reverse','mark-standard']:
 shutil.copy(root/f'brand/01-logo/{n}.svg',assets/f'{n}.svg')
shutil.copy(root/'brand/04-system/tokens.css',assets/'tokens.css')
svg=(assets/'hw03.svg').read_text('utf8')
(assets/'hw03-en.svg').write_text(re.sub('<title.*?</desc>','<title id="rt-title">HW-03: four RTX 2080 Ti blower cards</title><desc id="rt-info">Two NVLink bridges each join a pair of adjacent cards at the I/O bracket end.</desc>',svg,flags=re.S),'utf8')
for n in ('open','blower-io','lights','block','plumbed'):
 shutil.copy(root/f'hw03-{n}.jpg',assets/f'{n}.jpg')
data={}
for k,n in [('base','phase1c-baseline'),('flow','flow'),('therm','thermal')]:
 p=root/f'hw03-{n}.csv'
 shutil.copy(p,assets/p.name)
 with p.open(encoding='utf-8-sig') as f:data[k]=list(csv.DictReader(f))
(base/'src/data.json').write_text(json.dumps(data),'utf8')
words=''.join(p.read_text('utf8') for d in (base/'src',base/'public') for p in d.rglob('*') if p.suffix in ['.astro','.mjs','.js','.json','.css'])
for fn,name in [('ibmplexsans','plex'),('jetbrainsmono','mono'),('notosanssc','han')]:
 font=TTFont(root/f'brand/fonts/{fn}.ttf',recalcTimestamp=False)
 opts=subset.Options()
 opts.hinting=False
 sub=subset.Subsetter(options=opts)
 sub.populate(text=''.join(chr(i) for i in range(32,256))+'—–↗↘↑↓→←℃×−…“”•'+(''.join(sorted(set(words))) if name=='han' else ''))
 sub.subset(font)
 font.flavor='woff2'
 font.save(assets/(name+'.woff2'))
 shutil.copy(root/f'brand/fonts/{fn}-OFL.txt',assets/(name+'-OFL.txt'))
print('Prepared',len(archive),'archive entries and',sum(map(len,data.values())),'chart rows')
