"""N341 · 关联博弈与独立博弈
独立示例 · A 风格接近。使用模拟数据，仅用于看画法。
Reference: https://www.nature.com/articles/s41467-020-17730-3/figures/1

python N341.py --write-example demo.json
python N341.py --data demo.json --out result --format svg pdf png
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
ID = 'N341'
SEED = 341
PALETTE = ['#DCB3B2', '#416FA5', '#A7423F', '#D98037']
SIZE = (8.805, 8.977)
PANELS = [
    ('a', 'gameCards', (0.049, 0.749, 0.899, 0.233)),
    ('b', 'playChain', (0.01, 0.404, 0.98, 0.307)),
    ('c', 'playChain', (0.01, 0.038, 0.98, 0.304)),
]
MARKS = [[0.018, 0.996], [0.039, 0.638], [0.039, 0.27]]
DESIGN = {'letter': 14.58}


def color(i):
    return PALETTE[i % len(PALETTE)]


def blend(a, b=PAPER, t=.5):
    return (1 - t) * np.array(colors.to_rgb(a)) + t * np.array(colors.to_rgb(b))


def names(n, stem=""):
    return [stem + (chr(65 + i) if i < 26 else str(i + 1)) for i in range(n)]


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


def sample_linkedPlay(rng):
    names = ['Game 1', 'Game 2']
    p = ['Player 1', 'Player 2']
    doc = dict(a=dict(labels=names, actions=['C', 'D'], payoffs=[['R₁', 'S₁', 'T₁', 'P₁'], ['R₂', 'S₂', 'T₂', 'P₂']]))
    for j, key in enumerate('bc'):
        a = [['CC', 'DC', 'CD', 'CC'], ['CC', 'CC', 'CC', 'CC']]
        if j:
            a[1][2] = 'DD'
        doc[key] = dict(labels=names, players=p, title=['Unlinked', 'Linked'][j], moves=a, cross=[bool(j) for k in range(len(a[0]) - 1)])
    return doc


def draw_gameCards(ax,d,i):
    drawing_board(ax,443,118)
    for k,x in enumerate([104,338]):
        c=[color(1),color(2)][k];box=[x-85,3,170,90]
        plate_rect(ax,box,fc=blend(c,PAPER,.907),ec=c,lw=2.84,r=15.49)
        sheet_note(ax,x,107,d["labels"][k],15.64,c)
        wire(ax,[(x-45,13),(x-45,85)],c,.861,0)
        wire(ax,[(x-69,63),(x+63,63)],c,.861,0)
        q=d['actions']
        for j in range(2):
            u=x-12+51*j;v=49-j*27
            sheet_note(ax,u,77,q[j],14.795,c)
            sheet_note(ax,x-60,v,q[j],14.795,c)
            for l in range(2):
                sheet_note(ax,u,49-l*27,str(d["payoffs"][k][2*l+j]),14.172,ital=True)


def draw_playChain(ax,d,i):
    drawing_board(ax,511,164)
    plate_rect(ax,[2,2,507,133],r=12.54,lw=1.343)
    sheet_note(ax,255,153,d["title"],14.278)
    gray="#989899";a=d["moves"];n=len(a[0])
    if n<2 or len(a[1])!=n or len(d["cross"])!=n-1:raise ValueError("两排步数需相同，交叉标志对应相邻的时间步")
    size=min(43,221/n);xs=np.linspace(138,405,n)
    for j,y in enumerate([104,34]):
        c=[color(1),color(2)][j]
        plate_rect(ax,[10,67-22*j,65,22],d["players"][j],color(3) if not j else PAPER,color(3),11.567,1.14,tc=PAPER if not j else color(3))
        sheet_note(ax,95,y,d["labels"][j],12.289,c,rot=90)
        for k,x in enumerate(xs):
            plate_rect(ax,[x-size*.527,y-size*.468,size*1.054,size*.936],fc=blend(c,PAPER,.565),ec=c,lw=2.781,r=8.84)
            for l in range(2):
                sheet_note(ax,x,y+size*(.185-.384*l),a[j][k][l],12.721,PAPER if not l else "#eb7709",True)
            nxt=xs[k+1]-size*.622 if k<n-1 else 464
            wire(ax,[(x+size*.633,y),(nxt,y)],gray,1.38,9.99)
            if k<n-1 and d["cross"][k]:
                wire(ax,[(x+size*.476,y+16*(j*2-1)),(xs[k+1]-size*.488,y+53*(j*2-1))],gray,.827,9.65)
        sheet_note(ax,487,y,"…",20.268,c)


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
    'gameCards': draw_gameCards,
    'playChain': draw_playChain,
}
EXAMPLE = sample_linkedPlay
make_example = page_sample
render = page_render


if __name__ == "__main__":
    main()
