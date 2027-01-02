"""Rebuild the bilingual, self-contained vector diagram."""
from pathlib import Path
from html import escape
dest=Path(__file__).resolve().parents[2]/'site/public/assets/hw05-m03a-v06'
dest.mkdir(exist_ok=True)
for en in (False,True):
    def t(c,e):return e if en else c
    ink='#17292b';teal='#006861';rust='#aa4318';grey='#50615e';paper='#fcfbf6'
    title=t('同一道题，四条路径，三次独立的 CPU 生成','One prompt, four routes, three independent CPU runs')
    svg=['<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1200 774" width="1200" height="774" role="img"><title>'+title+'</title>',f'<rect width="1200" height="774" fill="{paper}"/>','<defs>']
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


    text(38,42,'HW-05   /   M03-A    v0.6',17,teal,600,False,True)
    text(933,42,'MA1   /   MAG1WW60-1',17,grey,500,False,True)
    text(38,92,title,33,ink,700)
    svg.append('<path d="M38 118H1162 M38 614H1162" stroke="#bfc9c3"/>')
    sand='#f2f1e9';mint='#ddf2ea';peach='#faece2'
    box(38,218,148,116,ink,sand,t('96 道输入','96 prompts'),t('题面相同','Same input'))
    arrow('M186 267H226')
    box(230,154,230,226,ink,sand,'Qwen2.5 1.5B','Q4_K_M  /  llama.cpp',t('逐题轮换先后顺序','Rotate the run order'),t('每次新建上下文','New context per run'),t('3 × 96 次生成','3 × 96 generations'))
    arrow('M460 183H505')
    box(510,145,425,76,'#50615e',sand,t('裸模型 · 直接显示原答','Raw model · unmodified'),t('保留提示与解码设置，关闭输出规则','Same system prompt and decoding, no checks'))
    arrow('M460 281H505')
    box(510,243,425,76,ink,sand,'v0.5   /   Context',t('沿用原版语义与数值校验','Original semantic and numeric checks'))
    arrow('M460 350H480V416H505',teal)
    box(510,342,425,149,teal,mint,'v0.6   /   General',t('完整匹配 → 按时间、角色和条件重建','Full match → time, roles and conditions'),t('其余 → Spacing → Duration → Context','Fallback → Spacing → Duration → Context'),t('复核冲突，放行或拦截','Conflict check → release or hold'))
    arrow('M112 334V559H225',rust)
    box(230,521,230,76,rust,peach,'FIH   /   EDGE_ONLY',t('独立应用，先测 96 次','Separate app, runs first'))
    arrow('M460 559H505',rust)
    box(510,521,425,76,rust,peach,t('固件服务 · 保留返回值','Firmware service · unmodified'),t('内部模型与计算后端未确认','Internal model and backend unverified'))
    for y,color in [(183,grey),(281,ink),(416,teal),(559,rust)]:arrow(f'M935 {y}H974',color)
    box(978,145,184,452,ink,sand,t('实机证据','Evidence'),'384 ×',t('原答与终答','Raw + final'),t('规则与时延','Rule + timing'),t('手机截图','Screenshots'))
    arrow('M1070 597V644',ink)
    box(796,649,366,88,ink,sand,t('同题同文合并，隐藏路径','Deduplicate and mask'),t('114 份盲评 + 68 份其他评审','114 blind + 68 other judgments'))
    arrow('M796 693H738')
    box(379,649,354,88,ink,sand,t('提交判分后恢复来源','Commit grades, reveal routes'),t('J13 与 U4 按预设规则另判','J13 and U4 graded automatically'))
    arrow('M379 693H321',teal)
    box(38,649,278,88,teal,mint,t('按题对比四路结果','Compare all four routes'),t('转对 · 误拦 · 错放','Gains, holds and errors'))
    svg.append('</svg>')
    (dest/('routes'+('-en' if en else '')+'.svg')).write_bytes(('\n'.join(svg)+'\n').encode())
