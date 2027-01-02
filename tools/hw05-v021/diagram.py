"""Rebuild the bilingual, self-contained vector diagram."""
from pathlib import Path
from html import escape
dest=Path(__file__).resolve().parents[2]/'site/public/assets/hw05-m03a-v021'
dest.mkdir(exist_ok=True)
for en in (False,True):
    def t(c,e):return e if en else c
    ink='#17292b';teal='#006861';rust='#aa4318';grey='#50615e';paper='#fcfbf6'
    title=t('相同输入经过三条推理路径','Three routes for the same prompt')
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
    text(38,42,'HW-05   /   M03-A     0.2.1',17,teal,600,False,True)
    text(925,42,'MA1    ·    MAG1WW60-1',17,grey,500,False,True)
    text(38,93,title,34,ink,700)
    svg.append('<path d="M38 119H1162 M38 610H1162" stroke="#c1c8c1"/>')
    text(285,160,t('独立 APK   /   同一模型分别运行两次','Independent APK   /   two separate runs'),19,ink,700)
    box(38,213,178,115,ink,'#f2f1e9',t('输入题面','Prompt'),t('22 个输入','22 prompts'))
    arrow('M216 270H280')
    box(284,213,254,115,ink,'#f2f1e9','Qwen2.5 1.5B','llama.cpp · Q4_K_M',t('CPU · 3 线程','CPU · 3 threads'))
    arrow('M538 252H957')
    text(575,238,t('原版   /   流式显示','Baseline   /   stream'),18,ink,600)
    box(962,202,199,98,ink,'#f2f1e9',t('原版输出','Baseline'),t('模型原文','Raw text'))
    arrow('M538 299H572V388H619',teal)
    text(584,327,t('增强版   /   生成结束后校验','Guard   /   check after generation'),18,teal,600)
    arrow('M128 328V445H619',teal,True)
    text(221,428,t('读取原始输入，核对字段和时间','Source fields and time constraints'),18,teal,600)
    box(624,351,282,132,teal,'#ddf2ea','Guard.java',t('从原文取值 · 构造 JSON','Extract fields · build JSON'),t('核对时间、否定、数字','Time · negation · digits'))
    arrow('M906 416H957',teal)
    box(962,351,199,132,teal,'#ddf2ea',t('增强版输出','Guard result'),t('保留或纠正','Keep or correct'),t('冲突时转复核','Flag conflicts'))
    arrow('M68 328V553H280',rust)
    box(284,510,254,86,rust,'#faece2',t('FIH 对照 APK','FIH reference APK'),'EDGE_ONLY')
    arrow('M538 553H619',rust)
    box(624,510,282,86,rust,'#faece2','LlmService',t('固件管理模型','Firmware-managed model'))
    arrow('M906 553H957',rust)
    box(962,510,199,86,rust,'#faece2',t('FIH 输出','FIH output'),t('不经过 Guard','No Guard step'))
    text(38,653,t('电脑端复核','Host review'),20,ink,700)
    text(218,652,t('按运行记录核对原答、最终答案和手机截图。预期答案只留在评测端。','Match raw and final answers to screenshots. Reference answers stay on the host.'),19)
    text(218,687,t('实线表示推理与输出，虚线表示从题面读取约束。','Solid lines show inference and output. The dashed line supplies source constraints.'),17,grey)
    (dest/('routes-en.svg' if en else 'routes.svg')).write_bytes(('\n'.join(svg+['</svg>'])+'\n').encode())
