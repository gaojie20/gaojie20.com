import { execFileSync } from 'node:child_process';
import { readFileSync, writeFileSync } from 'node:fs';
import { parse } from 'parse5';
import { site } from './src/identity.mjs';

const languages = ['zh-CN', 'en', 'x-default'];
const attrs = node => Object.fromEntries(node.attrs.map(a => [a.name, a.value]));
const escape = s => s.replaceAll('&', '&amp;').replaceAll('"', '&quot;').replaceAll('<', '&lt;').replaceAll('>', '&gt;');

export function pageInfo(file, html) {
  const root = parse(html).childNodes.find(n => n.tagName === 'html');
  const head = root.childNodes.find(n => n.tagName === 'head');
  const tags = tag => head.childNodes.filter(n => n.tagName === tag).map(attrs);
  if (tags('meta').some(m => /^(robots|googlebot)$/i.test(m.name) && /\b(noindex|none)\b/i.test(m.content))) return;
  const links = tags('link');
  const canonical = links.filter(l => l.rel === 'canonical');
  const loc = site + '/' + (file === 'index.html' ? '' : file.slice(0, -5));
  if (canonical.length !== 1 || canonical[0].href !== loc) throw Error('Check canonical: ' + file);
  const alts = links.filter(l => l.rel === 'alternate' && l.hreflang);
  const lang = attrs(root).lang;
  const refs = Object.fromEntries(alts.map(a => [a.hreflang, a.href]));
  if (alts.length !== languages.length || !languages.every(k => refs[k]) ||
      refs[lang] !== loc || refs['x-default'] !== refs['zh-CN'] || refs.en === refs['zh-CN']) {
    throw Error('Check hreflang: ' + file);
  }
  return {file, loc, lang, refs};
}

// A fresh Actions checkout resets file mtimes. Keep published dates for unchanged
// pages, including in a shallow clone. Never use a build timestamp for every URL.
function dates() {
  const git = (...args) => execFileSync('git', args, {encoding:'utf8', stdio:['ignore','pipe','ignore']});
  const saved = new Map();
  try {
    const changed = new Set(git('diff','--relative','--name-only','HEAD','--','dist').split('\n'));
    const today = new Date().toISOString().slice(0,10);
    if (git('ls-tree','--name-only','HEAD','--','dist/sitemap.xml').trim()) {
      const xml = git('show','HEAD:site/dist/sitemap.xml');
      for (const [,url,date] of xml.matchAll(/<loc>([^<]+)<\/loc>\s*(?:<lastmod>([\d-]+)<\/lastmod>)?/g)) saved.set(url,date);
      return page => changed.has('dist/'+page.file) || !saved.has(page.loc) ? today : saved.get(page.loc);
    }
    // Bootstrap from the actual tracked HTML history on the first release.
    let day;
    for (const line of git('log','--relative','-100','--format=%cs','--name-only','--','dist/*.html').split('\n')) {
      if (/^\d{4}-\d\d-\d\d$/.test(line)) day = line;
      if (line.startsWith('dist/') && !saved.has(line)) saved.set(line,day);
    }
    return page => changed.has('dist/'+page.file) ? today : saved.get('dist/'+page.file);
  } catch {
    return () => undefined;
  }
}

export function makeXml(entries, lastmod) {
  const urls = new Map(entries.map(p => [p.loc,p]));
  if (!urls.size || urls.size !== entries.length || urls.size > 50000) throw Error('Invalid sitemap URL count');
  const lines = ['<?xml version="1.0" encoding="UTF-8"?>',
    '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9" xmlns:xhtml="http://www.w3.org/1999/xhtml">'];
  for (const page of entries) {
    lines.push('  <url>', '    <loc>'+escape(page.loc)+'</loc>');
    const date = lastmod(page);
    if (date) lines.push('    <lastmod>'+date+'</lastmod>');
    for (const lang of languages) {
      const target = urls.get(page.refs[lang]);
      if (target?.lang !== (lang === 'x-default' ? 'zh-CN' : lang) ||
          !languages.every(k => target.refs[k] === page.refs[k])) throw Error('Broken alternate: '+page.loc);
      lines.push('    <xhtml:link rel="alternate" hreflang="'+lang+'" href="'+escape(target.loc)+'"/>');
    }
    lines.push('  </url>');
  }
  return lines.join('\n')+'\n</urlset>\n';
}

export default {
  name: 'lab-sitemap',
  hooks: {
    'astro:build:done'({dir, pages, logger}) {
      // Astro routes only. Verification files and other static assets are not pages.
      const entries = pages.map(({pathname}) => {
        const file = (pathname.replace(/^\/|\/$/g,'') || 'index') + '.html';
        if (['404.html','500.html'].includes(file)) return;
        return pageInfo(file, readFileSync(new URL(file,dir),'utf8'));
      }).filter(Boolean).sort((a,b) => a.loc < b.loc ? -1 : a.loc > b.loc ? 1 : 0);
      writeFileSync(new URL('sitemap.xml',dir), makeXml(entries,dates()));
      logger.info(entries.length + ' canonical URLs in sitemap.xml');
    }
  }
};
