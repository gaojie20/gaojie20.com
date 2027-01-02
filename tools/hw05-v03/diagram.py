"""Rebuild the bilingual, self-contained vector diagram."""
from pathlib import Path
from html import escape
dest=Path(__file__).resolve().parents[2]/'site/public/assets/hw05-m03a-v03'
dest.mkdir(exist_ok=True)
for en in (False,True):
    def t(c,e):return e if en else c
    ink='#17292b';teal='#006861';rust='#aa4318';grey='#50615e';paper='#fcfbf6'
    title=t('从手机生成到电脑盲评','From device inference to masked review')
    svg=['<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1200 726" width="1200" height="726" role="img"><title>'+title+'</title>',f'<rect width="1200" height="726" fill="{paper}"/>','<defs>']
    for col in (ink,teal,rust,grey):
        svg.append(f'<marker id="m{col[1:]}" markerWidth="7" markerHeight="7" refX="6" refY="3.5" orient="auto"><path d="M0 0 L7 3.5 L0 7Z" fill="{col}"/></marker>')
    svg.append('</defs>')
    def text(x,y,s,sz=20,col=ink,b=500,mid=False,mono=False):
        font='Consolas,monospace' if mono else 'Arial,Microsoft YaHei,PingFang SC,sans-serif'
        svg.append(f'<text x="{x}" y="{y}" font-family="{font}" font-size="{sz}" font-weight="{b}" text-anchor="{"middle" if mid else "start"}" fill="{col}">{escape(s)}</text>')
    def box(x,y,w,h,col,fill,head,*lines):
        svg.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="{fill}" stroke="{col}" stroke-width="1.6" rx="7"/>')
        yy=y+h/2-len(lines)*15+7
        text(x+w/2,yy,head,21,col,700,True)
        for i,line in enumerate(lines):text(x+w/2,yy+(i+1)*30,line,17,grey,400,True)
    def arrow(path,col=ink,dash=False):
        svg.append(f'<path d="{path}" stroke="{col}" stroke-width="2.3" fill="none" stroke-dasharray="{"7 5" if dash else "none"}" marker-end="url(#m{col[1:]})"/>')
    text(38,42,'HW-05   /   M03-A    v0.3',17,teal,600,False,True)
    text(933,42,'MA1   /   MAG1WW60-1',17,grey,500,False,True)
    text(38,92,title,34,ink,700)
    svg.append('<path d="M38 118H1162 M38 617H1162" stroke="#bfc9c3"/>')
    sand='#f2f1e9';mint='#ddf2ea';peach='#faece2'
    text(258,157,t('独立 APK    /    CPU 3 线程    ·    每题两次独立生成','Local app    /    3 CPU threads    ·    two independent runs per prompt'),18,ink,700)
    box(38,198,162,112,ink,sand,t('题面','Prompt'),t('只含输入','Input only'))
    arrow('M200 250H250')
    box(254,192,214,118,ink,sand,'Qwen2.5 1.5B','Instruct · Q4_K_M','llama.cpp')
    arrow('M468 222H530')
    box(534,179,294,90,ink,sand,'v0.2.1   /   Guard',t('字段、时间与数字','Fields, time and numbers'))
    arrow('M828 224H935')
    box(939,179,224,90,ink,sand,t('旧版结果','v0.2.1 result'),t('34 份','34 answers'))
    arrow('M468 280H495V355H530',teal)
    box(534,306,294,96,teal,mint,'v0.3   /   Actions',t('完整句型能否匹配？','Does the full pattern fit?'))
    arrow('M828 353H935',teal)
    text(880,340,t('能','Yes'),17,teal,600,True)
    box(939,303,224,102,teal,mint,t('绑定并重建','Rebuild'),t('动作 · 对象 · 时间地点','Action · item · context'))
    arrow('M684 402V443',teal)
    text(700,431,t('不能','No'),17,teal,600)
    box(534,447,294,90,teal,mint,t('沿用 Guard','Run Guard'),t('加查动作冲突与新增主体','Check verbs and extra actors'))
    arrow('M828 491H935',teal)
    arrow('M1051 405V443',teal)
    box(939,447,224,90,teal,mint,t('新版结果','v0.3 result'),t('34 份 · 可拦截','34 answers · can hold'))
    arrow('M150 310V355H530',teal,True)
    text(310,341,t('同时读取原始题面','Read the original input'),17,teal,500,True)
    arrow('M75 310V578H248',rust)
    box(252,548,216,60,rust,peach,t('FIH 对照包','FIH app'))
    arrow('M468 578H530',rust)
    box(534,548,294,60,rust,peach,'EDGE_ONLY  /  LlmService')
    arrow('M828 578H935',rust)
    box(939,548,224,60,rust,peach,t('FIH · 24 份','FIH · 24 answers'))
    text(38,660,t('电脑端盲评','Host grading'),20,ink,700)
    text(235,660,t('18 题 × 3 路 → 54 份译文 → 同题同答去重 → 29 份匿名候选 → 固定判分后揭盲','18 × 3 runs → 54 translations → 29 unique candidates → freeze grades → reveal routes'),19)
    text(235,695,t('手机仅收到题号和输入。参考译文与评分文件留在电脑上。','Only IDs and prompts enter the app. References and scores remain on the host.'),17,grey)
    (dest/('routes-en.svg' if en else 'routes.svg')).write_bytes(('\n'.join(svg+['</svg>'])+'\n').encode())
