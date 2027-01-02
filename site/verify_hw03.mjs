// Run in site/ after npm run build. No private repository or API access needed.
import { readFileSync, existsSync } from 'node:fs';
import assert from 'node:assert/strict';
import { studies, source } from './src/studies.mjs';
const read = p => readFileSync('dist/'+p+'.html','utf8');
assert.equal(new Set(studies.map(s=>s.id)).size,studies.length,'Duplicate study ID');
for (const en of [false,true]) {
  const suffix=en?'-en':'', lang=en?'en':'zh-CN';
  const url=id=>'./'+(id==='index'&&en?'en':id+suffix)+'.html';
  const refs=source(en,url);
  for (const topic of ['ds','q']) {
    const list=studies.filter(s=>s.topic===topic);
    const home=read(topic==='ds'?(en?'en':'index'):'qwen'+suffix);
    assert.ok(home.includes('<html lang="'+lang+'"'));
    assert.equal((home.match(/<details class="study"/g)||[]).length,list.length);
    if (topic==='ds') {
      // The site-wide search index remains available on all pages.
      const visible=home.replace(/<(script|style)\b[^>]*>[\s\S]*?<\/\1>/gi,'');
      assert.doesNotMatch(visible,/HW-05|MAGNE\.AI MAG1|data-hw05-latest|class="hw05Shortcuts"|href="[^"]*study-hw05-/i);
      assert.equal((visible.match(/class="finding"/g)||[]).length,1);
    }
    for (const s of list) {
      const html=read(s.id+suffix);
      assert.ok(html.includes('<html lang="'+lang+'"'));
      assert.ok(home.includes('id="'+s.id+'"') && home.includes(url(s.id)),s.id);
      assert.ok(html.includes(url(s.id).replace(suffix+'.html',en?'.html':'-en.html')),s.id);
      assert.ok(!html.includes('content="noindex"'));
      for (const key of [...s.method,...s.result]) {
        const ref=refs[key];
        assert.ok(ref && html.includes('id="'+s.id+'-'+key+'"'),s.id+' '+key);
        if (ref[2].startsWith('./')) assert.ok(existsSync('dist/'+ref[2].split('#')[0]),ref[2]);
      }
      const copy=en?s.english:s.zh;
      assert.ok(copy.length===4&&copy.every(v=>v.trim()),s.id);
      if(s.id.startsWith('study-review-')){
        const numbers=x=>[...new Set(x.join(' ').match(/\d+(?:\.\d+)?/g)??[])].sort();
        assert.deepEqual(numbers(s.zh),numbers(s.english),s.id+' numeric mismatch');
        assert.ok(!/lab-control|https?:|@|github_pat_|gh[pousr]_|[<>]/i.test(copy.join(' ')));
      }
    }
  }
}
console.log('Verified both languages for',studies.length,'studies');
