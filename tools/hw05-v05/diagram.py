"""Rebuild the bilingual, self-contained vector diagram."""
from pathlib import Path
from html import escape
dest=Path(__file__).resolve().parents[2]/'site/public/assets/hw05-m03a-v05'
dest.mkdir(exist_ok=True)
for en in (False,True):
    def t(c,e):return e if en else c
    ink='#17292b';teal='#006861';rust='#aa4318';grey='#50615e';paper='#fcfbf6'
    title=t('模型生成后，谁来决定是否放行？','How v0.5 checks a generated answer')
    svg=['<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1200 726" width="1200" height="726" role="img"><title>'+title+'</title>',f'<rect width="1200" height="726" fill="{paper}"/>','<defs>']
    for col in (ink,teal,rust,grey):
        svg.append(f'<marker id="m{col[1:]}" markerWidth="7" markerHeight="7" refX="6" refY="3.5" orient="auto"><path d="M0 0 L7 3.5 L0 7Z" fill="{col}"/></marker>')
    svg.append('</defs>')
    def text(x,y,s,sz=20,col=ink,b=500,mid=False,mono=False):
        font='Consolas,monospace' if mono else 'Microsoft YaHei,PingFang SC,sans-serif'
        svg.append(f'<text x="{x}" y="{y}" font-family="{font}" font-size="{sz}" font-weight="{b}" text-anchor="{"middle" if mid else "start"}" fill="{col}">{escape(s)}</text>')
    def box(x,y,w,h,col,fill,head,*lines):
        svg.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="{fill}" stroke="{col}" stroke-width="1.6" rx="7"/>')
        yy=y+h/2-len(lines)*15+7
        text(x+w/2,yy,head,21,col,700,True)
        for i,line in enumerate(lines):text(x+w/2,yy+(i+1)*30,line,17,grey,400,True)
    def arrow(path,col=ink,dash=False):
        svg.append(f'<path d="{path}" stroke="{col}" stroke-width="2.3" fill="none" stroke-dasharray="{"7 5" if dash else "none"}" marker-end="url(#m{col[1:]})"/>')

    text(38,42,'HW-05   /   M03-A    v0.5',17,teal,600,False,True)
    text(933,42,'MA1   /   MAG1WW60-1',17,grey,500,False,True)
    text(38,92,title,34,ink,700)
    svg.append('<path d="M38 118H1162 M38 597H1162" stroke="#bfc9c3"/>')
    sand='#f2f1e9';mint='#ddf2ea';peach='#faece2'
    box(38,254,150,110,ink,sand,t('76 道输入','76 prompts'),t('相同题面','Same text'))
    arrow('M188 285H214V197H246')
    box(250,150,240,94,ink,sand,'Qwen2.5 1.5B',t('llama.cpp · CPU 3 线程','llama.cpp · 3 CPU threads'))
    arrow('M490 197H545')
    box(549,150,320,94,ink,sand,'v0.4   /   Meaning',t('原有角色、动作与量值校验','Prior role and unit checks'))
    arrow('M869 197H943')
    box(947,150,214,94,ink,sand,t('基线答卷','Baseline'),t('76 次独立生成','76 runs'))
    arrow('M370 244V297',teal)
    box(250,301,240,119,teal,mint,'v0.5   /   Context',t('源句与模型原文','Source + raw answer'),t('能否匹配完整句式？','Full pattern match?'))
    arrow('M490 329H545',teal)
    box(549,277,320,98,teal,mint,t('匹配 → 按源句重建','Match → Reconstruct'),t('语义角色 · 否定焦点 · 必要条件','Roles, negation, conditions'))
    arrow('M490 395H515V449H545',teal)
    box(549,399,320,102,teal,mint,t('未匹配 → 逐项校验','Fallback → Validate'),t('QuantityPatch → 速率与冲突','QuantityPatch → Rates → conflicts'))
    arrow('M869 329H943',teal)
    arrow('M869 449H943',teal)
    box(947,277,214,224,teal,mint,t('新版答卷','v0.5 results'),t('76 次独立生成','76 runs'),t('放行或拦截','Release or hold'),t('均保留模型原文','Retain raw text'))
    arrow('M113 364V551H246',rust)
    box(250,520,240,62,rust,peach,'FIH   /   EDGE_ONLY')
    arrow('M490 551H545',rust)
    box(549,520,320,62,rust,peach,t('固件服务 · 不加自研校验','Firmware service only'))
    arrow('M869 551H943',rust)
    box(947,520,214,62,rust,peach,t('76 份固件原答','76 FIH answers'))
    text(38,648,t('电脑端盲评','Host grading'),20,ink,700)
    text(221,648,t('48 道盲题 × 3 路 → 144 次推理 → 合并同题相同的原答和终答 → 82 份匿名候选 → 评分后揭盲','48 × 3 runs → merge identical raw and final texts per prompt → 82 ballots → grade → unmask'),18)
    text(221,689,t('两版自研交替运行。参考译文、207 组反例、384 组格式变化与两项新候选均未装入实测 APK。','CPU order alternates. References, 207 pairs, 384 variants and two new proposals stay off device.'),17,grey)
    (dest/('routes-en.svg' if en else 'routes.svg')).write_bytes(('\n'.join(svg+['</svg>'])+'\n').encode())
