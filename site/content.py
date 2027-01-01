"""Build the local site from the existing posts and lab. No remote calls."""
from pathlib import Path
from html import escape,unescape
import json, re, shutil, csv, os
base=Path(__file__).resolve().parent
os.chdir(base)
root=base.parent
src=base/'src/stories'
out=base/'public/assets'
files=out/'files'
files.mkdir(exist_ok=True)
def read(f):return f.read_text('utf8')
def write(file,d): (base/'src'/file).write_text(json.dumps(d,ensure_ascii=False),'utf8')
for p in [*root.glob('hw03*.csv'),*root.glob('hw03*.svg'),*root.glob('hw03*.jpg'),*root.glob('*.pdf'),*(root/'lab').glob('*.csv'),root/'brand/gaojie20-Lab-VI-02.pdf',root/'brand/05-motion/G20-intro.mp4',root/'brand/03-templates/social.png',*(root/'brand/01-logo').glob('*')]:
 if p.is_file():shutil.copyfile(p,files/p.name)
cn=re.compile(r'[\u4e00-\u9fff]')
texts={}
for l in read(src/'tables.txt').splitlines():
 if '|' not in l:key=l;texts[key]=[]
 else:texts[key].append(l.split('|'))
def translate(rows,key,i):
 keys=list(dict.fromkeys(c for row in rows for c in row if cn.search(c)))
 vals=texts[key][i]
 assert len(keys)==len(vals),(key,i,keys,vals)
 trans=dict(zip(keys,vals))
 return [[trans.get(c,c) for c in r] for r in rows]
def mdrows(block):
 return [[c.strip() for c in row.strip('|').split('|')] for i,row in enumerate(block.splitlines()) if i!=1]
lab=read(root/'lab/index.html').split('<body>')[1]
tables=[]
for tab in re.findall(r'<table.*?</table>',lab,re.S)[:13]:
 rows=[[unescape(re.sub('<[^>]*>','',cell)).strip() for cell in re.findall('<t[hd][^>]*>(.*?)</t[hd]>',row,re.S)] for row in re.findall('<tr.*?>(.*?)</tr>',tab,re.S)]
 tables.append(rows)
write('summaries.json',[tables,[translate(r,'lab',i) for i,r in enumerate(tables)]])
labjs=read(root/'lab/lab.js')
compare=json.loads(re.search('const compare=(.*?);',labjs,re.S)[1].replace('[.','[0.').replace(',.',',0.'))
latency=json.loads(re.sub(r'(\d+):',r'"\1":',re.search('const latency=(.*?);',labjs,re.S)[1]).replace(',.',',0.'))
record=read(files/'requests.csv').strip().splitlines()
assert len(record)==1713 and all(len(l.split(','))==21 for l in record)
write('soak.json',list(csv.DictReader(read(files/'hw03-phase1d-soak.csv').splitlines())))
write('database.json',dict(scan=list(csv.DictReader(read(files/'hw03-threshold.csv').splitlines())),cal=list(csv.DictReader(read(files/'hw03-calibration.csv').splitlines())),compare=compare,latency=latency,records=record))
def link(url):
 return {'HW03.md':'hw03','README.md':'notes','index.html':'index','https://gaojie20.com/#bench':'001#plot','https://gaojie20.com/#note-002':'002#plot','https://gaojie20.com/hw03/':'hw03','https://gaojie20.com/lab/#hardware':'lab#hardware','https://gaojie20.com/lab/#records':'lab#records',**{f'LAB-NOTE-00{i}.md':f'00{i}' for i in range(1,6)}}.get(url,url)
def inline(s):
 s=escape(s)
 def a(m):
  dest=link(m[2])
  if dest.startswith('https://'):attrs=f'href="{dest}" target="_blank" rel="noopener"'
  elif dest.split('#')[0] in ['001','002','003','004','005','hw03','lab','notes','index']:
   path,_,frag=dest.partition('#')
   attrs='href="./'+path+suffix+'.html'+('#'+frag if frag else '')+'"'
  else:
   assert (files/dest).is_file(),dest
   attrs=f'href="./assets/files/{dest}" download'
  return f'<a {attrs}>{m[1]}</a>'
 s=re.sub(r'\[([^\]]+)\]\(([^)]+)\)',a,s)
 return re.sub(r'\x60([^\x60]+)\x60',r'<code>\1</code>',re.sub(r'\*\*(.*?)\*\*',r'<strong>\1</strong>',s))
plots={'001':{1:'speed'},'002':{0:'cache',1:'soak'},'003':{0:'compute',2:'qwen',3:'first'},'004':{0:'flow'},'005':{0:'threshold',1:'estimate',2:'calibration'},'hw03':{}}
for en in [False,True]:
 suffix='-en' if en else ''
 result={}
 for key in plots:
  raw=read(root/('HW03.md' if key=='hw03' else 'LAB-NOTE-'+key+'.md'))
  original=raw.strip().split('\n\n')
  pics=re.findall(r'!\[.*?\]\(([^)]*)\)',raw)
  tabs=[mdrows(b) for b in original if b.startswith('|')]
  chunks=read(src/(key+'.txt')).splitlines() if en else original[2 if key=='001' else 3:]
  blocks=[]
  def add(kind,val,**kw):blocks.append(dict(kind=kind,val=val,**kw))
  tabno=picno=h=0
  for j,b in enumerate(chunks):
   b=b.strip()
   if not b or b.startswith(('<details','</details>','[返回目录]','[上一篇','[查看基线 CSV]')):continue
   if b.startswith('##'):
    h+=1
    title=b.lstrip('# ')
    anchor='part-'+str(h)
    if key=='003' and h==3:anchor='unlock-process'
    if key=='hw03' and title.startswith(('四、','An hour later')):anchor='test'
    add('sub' if b.startswith('###') else 'head',title,id=anchor)
   elif b.startswith(('|','@')):
    if en:assert int(b[1:])==tabno
    if tabno in plots[key]:
     graph=plots[key][tabno];add('plot',graph,id='plot' if not any(x['kind']=='plot' for x in blocks) else graph)
    add('table',translate(tabs[tabno],key,tabno) if en else tabs[tabno])
    tabno+=1
   elif b.startswith('!'):
    if en:
     index,caption=b[1:].split(' ',1)
     assert int(index)==picno
    else:
     caption=re.search(r'!\[(.*?)\]',b)[1]
     if j+1<len(chunks) and chunks[j+1].startswith('▲'):caption=chunks[j+1].lstrip('▲ ')
    add('image',pics[picno],caption=caption)
    picno+=1
   elif b.startswith('▲') and chunks[j-1].startswith('!'):continue
   elif b=='%refs':
    urls=re.findall(r'\]\((.*?)\)',original[-1])
    add('copy',' · '.join(inline(f'[{label}]({url})') for label,url in zip(['Routing code','Length parser','Restore and split','Layer routing'] if key=='005' else ['Threshold parsing','Route comparison','Calibration','Chunk dispatch'],urls)))
   elif b.startswith('---'):
    if len(b)>4:add('copy',inline(b[4:]))
   else:
    for line in b.splitlines():
     if line.startswith('- [index.html]'):continue
     add('copy',inline(line.removeprefix('- ')))
  assert len(pics)==picno and len(tabs)==tabno,(key,picno,len(pics),tabno,len(tabs))
  result[key]=blocks
 write('stories'+suffix+'.json',result)
print('All six long reads, 13 reference tables and 1712 records ready.')
