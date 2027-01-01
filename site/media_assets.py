"""Copy the original VI resources and render the twelve PDF pages locally."""
from pathlib import Path
import pymupdf, shutil, json
base=Path(__file__).resolve().parent
brand=base.parent/'brand'
out=base/'public/assets/files'
out.mkdir(parents=True,exist_ok=True)
manifest={}
for folder in ('01-logo','02-digital','03-templates','04-system','05-motion'):
 for p in sorted((brand/folder).iterdir()):
  if p.suffix not in ('.svg','.png','.ico','.mp4'):continue
  shutil.copyfile(p,out/p.name)
  manifest[p.name]=p.stat().st_size
manual='gaojie20-Lab-VI-02.pdf'
shutil.copyfile(brand/manual,out/manual)
manifest[manual]=(brand/manual).stat().st_size
with pymupdf.open(brand/manual) as pdf:
 manifest['pages']=len(pdf)
 for page in pdf:
  page.get_pixmap(dpi=108).save(out/f'vi-{page.number+1}.jpg',jpg_quality=92)
(base/'src/media.json').write_text(json.dumps(manifest,indent=2),'utf8')
print(len(manifest)-1,'individual files;',manifest['pages'],'manual pages')
