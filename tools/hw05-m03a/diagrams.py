"""Render editable, self-contained diagrams using only SVG text and paths."""
from pathlib import Path
from html import escape
target=Path(__file__).resolve().parents[2]/'site/public/assets/hw05-m03a'
target.mkdir(exist_ok=True)
ink='#18272a'
blue='#006d69'
orange='#ad420f'
grey='#586568'
for en in [False,True]:
 def t(a,b):return b if en else a
 def txt(x,y,value,size=21,color=ink,weight=600,anchor='middle',mono=False):
    font='monospace' if mono else 'IBM Plex Sans, Noto Sans SC, Microsoft YaHei, sans-serif'
    parts.append(f'<text x="{x}" y="{y}" fill="{color}" font-size="{size}" font-weight="{weight}" font-family="{font}" text-anchor="{anchor}">{escape(value)}</text>')
 def line(d,color=grey,broken=False,arrow=True):
    dash=' stroke-dasharray="7 7"' if broken else ''
    mark=f' marker-end="url(#a{color[1:]})"' if arrow else ''
    parts.append(f'<path d="{d}" stroke="{color}" stroke-width="2.6" fill="none"{dash}{mark}/>')
 def node(x,y,w,title,detail,col,muted=False):
    dash=' stroke-dasharray="7 6"' if muted else ''
    parts.append(f'<rect x="{x}" y="{y}" width="{w}" height="98" rx="7" fill="white" stroke="{col}" stroke-width="2"{dash}/>')
    txt(x+w/2,y+40,title,21,col,700)
    txt(x+w/2,y+72,detail,17,ink,450)
 def begin(title,fig,h):
    parts.clear()
    parts.append(f'<svg xmlns="http://www.w3.org/2000/svg" width="1120" height="{h}" viewBox="0 0 1120 {h}" role="img"><title>{escape(title)}</title><rect width="100%" height="100%" fill="#f3f4ef"/>')
    for col in [ink,blue,orange,grey]:
        parts.append(f'<marker id="a{col[1:]}" markerWidth="8" markerHeight="8" refX="7" refY="4" orient="auto"><path d="M0 0L8 4L0 8Z" fill="{col}"/></marker>')
    txt(33,40,'HW-05  /  M03-A    +    FIG. '+fig,16,grey,500,'start',True)
    txt(1087,40,'GAOJIE20 LAB     2027.01.02',16,grey,500,'end',True)
    txt(33,90,title,31,ink,700,'start')
 def write(name):
    (target/(name+('-en' if en else '')+'.svg')).write_text('\n'.join(parts+['</svg>'])+'\n',encoding='utf8',newline='\n')
 parts=[]
 begin(t('同一道题，模型由谁加载？','Who loads the model for each prompt?'),'01',612)
 txt(35,145,t('独立应用   /   自行导入 GGUF','LOCAL APP   /   IMPORTED GGUF'),18,blue,700,'start')
 txt(855,145,t('USB 连接实测  ·  未断网','USB CONNECTED  /  NETWORK UNCHANGED'),16,grey,500,'end')
 node(34,247,206,t('统一题面','Same prompt'),t('12 题 × 2 组','12 tasks × 2'),ink)
 line('M240 296 H267 V218 H302',blue)
 line('M240 296 H267 V464 H302',orange)
 node(304,169,250,'Android + JNI',t('本地文件校验','Local hash check'),blue)
 node(606,169,250,'llama.cpp', 'Qwen2.5 1.5B · Q4_K_M',blue)
 line('M554 218 H604',blue)
 line('M856 218 H883 V181 H906',blue)
 line('M883 218 V302 H906',blue)
 node(908,132+1,178,'CPU',t('3 线程','3 threads'),blue)
 node(908,253,178,'Vulkan0',t('请求 8 层','8 requested'),blue)
 txt(304,307,t('B  /  独立版跑 12 题，实验版另做同包 CPU 与 Vulkan 对照。','B  /  CPU ran the 12 tasks. A separate build compared backends.'),17,blue,500,'start')
 txt(304,385,t('固件服务    /    应用提交文本','FIRMWARE SERVICE   /   TEXT REQUEST'),18,orange,700,'start')
 node(304,415,250,t('对照版 APK','Comparison APK'),'Binder · EDGE_ONLY',orange)
 node(606,415,250,'FIH LlmService',t('服务管理模型','Service loads weights'),orange)
 node(908,415,178,'UniLLM',t('固件模型','Built-in model'),orange)
 line('M554 464 H604',orange)
 line('M856 464 H906',orange)
 txt(304,551,t('A  /  本轮测量客户端文字回调，未追踪固件内部算子。','A  /  We measured client callbacks without tracing individual operators.'),17,orange,500,'start')
 txt(34,588,t('计时边界    从点击生成，到主线程首次及最后一次写入回答。','TIMING    From pressing Generate to first and final UI text updates.'),17,grey,500,'start')
 write('runtime')
 begin(t('从自有权重到展锐 NPU，还缺哪一步？','What is missing on the path to the UNISOC NPU?'),'02',650)
 for row,heading,blocks in [
 (0,t('普通网络   /   美格包内的通用图工具链','GENERAL GRAPHS   /   MEIG TOOLCHAIN'),[
 ('ONNX / TFLite',t('量化按需进行','Optional quantization')),('model_convertor','Linux x86-64'),('UniAI IR / Native','.uir  /  .unm'),('IUniAI',t('需配套运行库','Matched runtime'))]),
 (1,t('大语言模型   /   3.1.0 文档中的部署路径','LANGUAGE MODELS   /   DOCUMENTED IN 3.1.0'),[
 ('Qwen · HF',t('浮点权重与校准集','Weights + calibration')),('UniQuant 3.1.0',t('示例为 0.5B','0.5B example')),('model_f16.unillm',t('另需量化参数 JSON','+ quantization JSON')),('LLMSDK',t('缺匹配工具','Missing toolchain'))])]:
    y=161+row*214
    txt(34,y-20,heading,19,ink,700,'start')
    for j,(title,detail) in enumerate(blocks):
        x=34+j*271
        col=blue if j<3 else orange
        node(x,y,240,title,detail,col,j==3)
        if j:line(f'M{x-31} {y+49} h29',col,j==3)
 txt(34,297,t('同一份探针链接美格库通过 5/5，换用 WW64 固件库仅 1/5 符号匹配。','Probe imports resolved with MeiG: 5/5. Only 1/5 matched the WW64 library.'),19,grey,500,'start')
 txt(34,513,t('文档把这一对文件列为 LLMSDK 输入，能否生成 MAG1 可用的成品仍待验证。','The file pair feeds LLMSDK. A working MAG1 deployment artifact is still unverified.'),19,grey,500,'start')
 line('M34 550 H1084',ink,False,False)
 txt(34,591,t('虚线标出适配缺口。图中转换步骤来自包内资料，本次没有执行厂商量化器。','Dashed edges mark unresolved steps. Conversion follows the docs. We did not run UniQuant.'),18,orange,600,'start')
 txt(34,624,t('独立应用使用的 Q4_K_M GGUF 走 llama.cpp 路径，见图 01。','The local Q4_K_M GGUF runs through llama.cpp in Fig. 01.'),17,grey,500,'start')
 write('pipeline')
