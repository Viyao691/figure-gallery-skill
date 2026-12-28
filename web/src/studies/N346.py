"""N346 · 语音与文本的多入口翻译流程
独立示例 · B 部分接近。使用模拟数据，仅用于看画法。
Reference: https://www.nature.com/articles/s41586-024-08359-z/figures/1

python N346.py --write-example demo.json
python N346.py --data demo.json --out result --format svg pdf png
"""
import argparse
import json
import sys
from pathlib import Path

import numpy as np
from matplotlib import colors, patches, rc_context
from matplotlib.figure import Figure
from matplotlib.image import imread
from matplotlib.lines import Line2D
from matplotlib.path import Path as Shape
from matplotlib.ticker import MaxNLocator

INK, GRID, PAPER = "#243344", "#d6dee4", "#ffffff"
STYLE = {"font.family": ["DejaVu Sans", "Microsoft YaHei"] if sys.platform == "win32" else ["DejaVu Sans"],
         "font.size": 7.5, "axes.linewidth": .65, "axes.edgecolor": INK,
         "text.color": INK, "axes.labelcolor": INK, "xtick.color": INK, "ytick.color": INK,
         "xtick.major.width": .55, "ytick.major.width": .55,
         "xtick.major.size": 2.4, "ytick.major.size": 2.4,
         "svg.fonttype": "none", "pdf.fonttype": 42, "ps.fonttype": 42,
         "lines.solid_capstyle": "round", "legend.frameon": False}


INK = "#181b1e"
GRID = "#dfe1e4"
STYLE.update({"font.family": ["Arial","DejaVu Sans","Microsoft YaHei"] if sys.platform=="win32" else ["DejaVu Sans"], "text.color":INK,"axes.labelcolor":INK,"xtick.color":INK,"ytick.color":INK,"axes.edgecolor":INK,"axes.linewidth":.73,"hatch.linewidth":.36,"savefig.facecolor":"white"})
ID = 'N346'
SEED = 346
PALETTE = ['#231F20', '#57585A', '#848586', '#D2D2D3']
SIZE = (14.082, 6.221)
PANELS = [
    ('a', 'speechAgents', (0.008, 0.052, 0.983, 0.942)),
]
MARKS = [[]]
DESIGN = {}


def small(ax):
    return ax.get_position().width * ax.figure.get_figwidth() < 2.35


def schematic(ax):
    ax.set(xlim=(0, 1), ylim=(0, 1))
    ax.set_axis_off()


def normalise(value):
    if isinstance(value, np.ndarray):
        return value.tolist()
    if isinstance(value, np.generic):
        return value.item()
    raise TypeError(type(value).__name__)


def main():
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--write-example", type=Path, help="写出可编辑的 JSON 示例后退出")
    parser.add_argument("--data", type=Path, help="按示例结构替换数据，确认全部换好后将 _demo 设为 false")
    parser.add_argument("--out", type=Path, default=Path("figures"), help="输出目录")
    parser.add_argument("--format", choices=("svg", "pdf", "png"), nargs="+", default=["svg", "pdf"])
    args = parser.parse_args()
    if args.write_example:
        with args.write_example.open("x", encoding="utf-8") as handle:
            json.dump(make_example(), handle, ensure_ascii=False, default=normalise, indent=2)
        return
    spec = json.loads(args.data.read_text("utf-8-sig")) if args.data else make_example()
    root = args.data.parent if args.data else Path(".")
    args.out.mkdir(parents=True, exist_ok=True)
    stem = ID + ("_demo" if spec.get("_demo", False) else "")
    with rc_context(STYLE):
        fig = render(spec, root)
        for extension in args.format:
            target = args.out / (stem + "." + extension)
            meta = {"Creator": None, "Date": None} if extension == "svg" else (
                {"Creator": None, "Producer": None, "CreationDate": None} if extension == "pdf" else {"Software": None})
            fig.savefig(target, dpi=300, metadata=meta)
            print(target)


def plate_rect(ax,box,label="",fc=PAPER,ec=INK,fs=8.23,lw=.71,r=.0,tc=INK,bold=False,z=2,rotation=0,pattern="-"):
    x,y,w,h=box
    style=dict(fc=fc,ec=ec,lw=lw,zorder=z,ls=pattern)
    if r<0:a=patches.Ellipse((x+w/2,y+h/2),w,h,**style)
    elif r==0:a=patches.Rectangle((x,y),w,h,**style)
    else:a=patches.FancyBboxPatch((x,y),w,h,boxstyle=f"round,pad=0,rounding_size={r}",**style)
    ax.add_patch(a)
    if label:
        ax.text(x+.5*w,y+.5*h,label,fontsize=fs,color=tc,ha="center",va="center",rotation=rotation,
                weight="bold" if bold else "normal",zorder=z+.4,linespacing=1.16)
    return a


def wire(ax,pts,c=INK,lw=.851,head=6.53,ls="-",z=3,bend=0,alpha=1):
    v=np.asarray(pts,float)
    if len(v)>2 or not head:
        ax.plot(*(v[:-1] if head else v).T,color=c,lw=lw,ls=ls,zorder=z,alpha=alpha)
    if head:
        ax.add_patch(patches.FancyArrowPatch(v[-2],v[-1],connectionstyle=f"arc3,rad={bend}",arrowstyle="-|>",
                    mutation_scale=head,shrinkA=.0,shrinkB=.413,color=c,lw=lw,zorder=z,ls=ls,alpha=alpha))


def sheet_note(ax,x,y,s,fs=8.41,c=INK,b=False,ha="center",va="center",rot=0,ital=False,z=4,**kw):
    return ax.text(x,y,s,fontsize=fs,color=c,ha=ha,va=va,rotation=rot,style="italic" if ital else "normal",
                  weight="bold" if b else "normal",zorder=z,**kw)


def drawing_board(ax,w,h):
    """制图坐标以左下为原点。矢量图元共享等比例坐标，字号另用点指定。"""
    schematic(ax)
    ax.set(xlim=(0,w),ylim=(0,h))
    ax.set_aspect("equal",adjustable="box")


def sample_speechAgents(rng):
    txt = ['UNITY2', 'Multitask-UNITY2', 'SEAMLESSM4T V2', 'NAR T2U', 'Text decoder', 'Speech encoder', 'Text\nencoder', 'Speech\nencoder', 'Transformer\ntext decoder', 'Length\nadaptor', 'Conformer\nspeech encoder', 'Mel-filterbank\nextractor', 'Transformer\ntext encoder', 'HiFi-GAN\nunit vocoder', 'NAR unit decoder', 'Character-to-unit\nupsampler', 'Unit duration predictor', 'Subword-to-character\nupsampler', 'Subword-length\nT2U encoder', 'Aligner', 'Training supervision', 'Character-length\nT2U encoder', 'Pseudo-labelling\nteacher T2U', 'Continuous decoder output', 'Output', 'Input text', 'Vₜ', 'U', 'D', 'Z', 'W', 'Q']
    inputs = rng.uniform(0.16, 1, 18)
    outputs = rng.uniform(0.04, 1, 18)
    return dict(a=dict(text=txt, inputs=inputs, outputs=outputs, bridge=True))


def wave_mark(ax,x,y,w,h,amplitudes,c=INK):
    q=np.asarray(amplitudes)
    if q.ndim!=1 or not np.isfinite(q).all():raise ValueError("振幅应为一维有限序列")
    ax.vlines(np.linspace(x-w/2,x+w/2,len(q)),y-h*q/2,y+h*q/2,color=c,lw=.8,zorder=3.126)


def draw_speechAgents(ax,d,i):
    drawing_board(ax,816,342);t=d["text"]
    ink="#302d30";g="#b6b5b6"
    def node(x,y,w,h,k):
        plate_rect(ax,[x-w/2,y-h/2,w,h],t[k],PAPER,ink,11.16,.66)
    def link(p,q,ls="-"):wire(ax,[p,q],ink,.797,6.32,ls,z=1.352)
    def note(x,y,k):sheet_note(ax,x,y,t[k],9.596)
    for k,(x,y) in enumerate([(9,255),(9,95),(158,334)]):
        plate_rect(ax,[x-7,y-7,14,14],str(k+1),PAPER,ink,9.926,.564)
        sheet_note(ax,x+12,y,t[k],11.396,ha="left")
    for j in range(3):
        node(56,232-25*j,99,18,3+j)
        if j!=2:node(56,74-25*j,99,18,3+j)
    node(27,17,50,32,6);node(96,17,55,32,7)
    for x,y0,y1 in [(141,1,341),(655,15,261)]:wire(ax,[(x,y0),(x,y1)],ink,.613,0)
    for x,y,w,h,k in [(256,260,106,52,8),(330,197,99,35,9),(331,140,104,52,10),(331,68,103,48,11),
         (207,91,104,61,12),(481,260,106,35,13),(481,201,119,19,14),(481,168,106,35,15),(481,129,143,19,16),
         (481,90,134,36,17),(481,46,112,32,18),(603,129,81,19,19)]:
        node(x,y,w,h,k)
    for p,q in [((207,22),(207,60)),((216,122),(241,234)),((257,286),(257,297)),((331,43),(331,44)),
       ((331,92),(331,114)),((331,166),(331,179)),((302,215),(265,234)),((481,62),(481,72)),((481,108),(481,119)),
       ((481,138),(481,150)),((481,186),(481,191)),((481,211),(481,242)),((481,278),(481,290)),((562,129),(552,129)),
       ((603,153),(603,139)),((739,106),(739,119)),((739,138),(739,150)),((739,186),(739,191)),((739,211),(739,224))]:
        link(p,q)
    wire(ax,[(309,260),(395,260),(395,21),(481,21),(481,30)],ink,.726,6.633)
    if d["bridge"]:link((643,129),(667,129),"--")
    for y,w,h,k in [(201,119,19,14),(168,106,35,15),(129,141,19,16),(90,115,32,21)]:
        node(739,y,w,h,k)
    for x,y,k in [(257,308,24),(207,9,25),(350,103,26),(499,227,27),(603,169,20),(620,148,28),(739,46,22),(739,234,29),(482,9,23),(351,174,30),(739,61,31)]:
        note(x,y,k)
    wave_mark(ax,331,20,59,39,d["inputs"])
    wave_mark(ax,481,319,57,40,d["outputs"])


def page_sample():
    """生成固定随机种子的可编辑演示值。"""
    doc = EXAMPLE(np.random.default_rng(SEED))
    doc["_demo"] = True
    return doc


def page_check(spec):
    if not isinstance(spec,dict):
        raise ValueError("需要按面板组织的 JSON 输入")
    if type(spec.get("_demo")) is not bool:
        raise ValueError("_demo 需为布尔值")
    for key,kind,rect in PANELS:
        if not isinstance(spec.get(key),dict):
            raise ValueError("缺少面板 "+key)
    json.dumps(spec,default=normalise,allow_nan=False)


def page_paint(ax,data,index=0):
    """在指定轴内画一个组件。面板定位和字母标注由调用方设置。"""
    key,kind,rect=PANELS[index]
    with rc_context(STYLE):
        fs=data.get('font',DESIGN.get('font',7.7))
        if getattr(ax,"name","rectilinear")=="rectilinear":
            ax.spines[["top","right"]].set_visible(False)
            ax.xaxis.set_major_locator(MaxNLocator(5))
            ax.yaxis.set_major_locator(MaxNLocator(5))
        ax.tick_params(labelsize=fs,pad=2)
        ax.set_axisbelow(True)
        DRAW[kind](ax,data,index)
        return ax


def page_data(spec,index,root=Path(".")):
    """读取本面板和它引用的同页字段。演示标记与素材目录统一取自整页。"""
    key,kind,rect=PANELS[index]
    d=dict(spec[key])
    d.update(_demo=spec.get("_demo",False),_root=root)
    return d


def page_render(spec,root=Path(".")):
    """只按给出的数据绘制。相对素材路径以输入文件所在目录为准。"""
    page_check(spec)
    demo=spec["_demo"]
    with rc_context(STYLE):
        fig=Figure(figsize=SIZE,facecolor=PAPER)
        for i,(key,kind,rect) in enumerate(PANELS):
            d=page_data(spec,i,root)
            ax=fig.add_axes(rect,projection=DESIGN.get("proj",{}).get(kind))
            page_paint(ax,d,i)
            if MARKS[i]:
                x,y,*label=MARKS[i]
                default=label[0] if label else key.upper() if ID.startswith("S") else key
                fig.text(x,y,d.get("panel_label",default),fontsize=d.get("letter_size",DESIGN.get('letter',10)),
                         va="top",weight="bold",color=DESIGN.get('letter_color',INK))
        if DESIGN.get("same_y"):
            limits=np.array([ax.get_ylim() for ax in fig.axes]);lo,hi=limits.min(),limits.max()
            for a in fig.axes:a.set_ylim(lo,hi)
        if demo:
            fig.text(.99,.036/SIZE[1],ID+"   /   "+"DEMO DATA",
                     ha="right",va="bottom",color="#596b77",fontsize=DESIGN.get("foot",6.2))
        return fig


DRAW = {
    'speechAgents': draw_speechAgents,
}
EXAMPLE = sample_speechAgents
make_example = page_sample
render = page_render


if __name__ == "__main__":
    main()
