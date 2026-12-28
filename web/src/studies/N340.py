"""N340 · 北极食物网与多重压力
独立示例 · A 风格接近。使用模拟数据，仅用于看画法。
Reference: https://www.nature.com/articles/s41467-020-19899-z/figures/1

python N340.py --write-example demo.json
python N340.py --data demo.json --out result --format svg pdf png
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
ID = 'N340'
SEED = 340
PALETTE = ['#DD292A', '#A87C4F', '#00A3D1', '#EE9494']
SIZE = (11.621, 8.238)
PANELS = [
    ('a', 'foodGraph', (0.011, 0.046, 0.977, 0.937)),
]
MARKS = [[]]
DESIGN = {}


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


def sample_foodGraph(rng):
    loc = [[55, 412], [302, 400], [449, 381], [566, 371], [147, 328], [287, 328], [79, 264], [381, 258], [563, 260], [121, 188], [236, 149], [537, 191], [427, 122], [590, 111], [114, 39], [323, 44], [499, 33]]
    names = ['Light', 'Seabirds', 'Seals', 'Polar bears', 'Ice algae', 'Sea ice', 'Phytoplankton', 'Arctic cod', 'Pacific\nsalmon', 'Nutrients', 'Zooplankton', 'Bowhead whale', 'Gray whale', 'Walrus', 'Detritus', 'Clams', 'Amphipods']
    links = [[4, 10, 0.032], [6, 10, -0.242], [9, 6, -0.316], [9, 4, 0.23], [10, 7, -0.031], [7, 1, 0.159], [7, 2, -0.284], [7, 8, 0.043], [8, 3, 0.221], [10, 8, -0.174], [10, 11, 0.164], [10, 12, 0.19], [10, 14, 0.229], [4, 14, 0.691], [6, 14, 0.614], [14, 15, 0.249], [14, 16, 0.119], [15, 13, 0.351], [16, 13, 0.324], [12, 8, -0.284], [13, 3, -0.422], [2, 3, 0.116], [7, 11, -0.283]]
    return dict(a=dict(nodes=loc, labels=names, edges=links, external=['Temperature', 'pH', 'Nutrient influx'], impact=[[0, 4, -0.144], [0, 6, -0.446], [5, 4, 0.205], [5, 2, -0.313], [5, 7, -0.473], [5, 11, 0.127], [17, 7, 0.106], [17, 15, 0.092], [17, 8, -0.236], [18, 10, -0.229], [18, 13, 0.123], [18, 16, -0.172], [19, 9, -0.275]]))


def draw_foodGraph(ax,d,i):
    drawing_board(ax,653,446);r="#dc151e"
    x=np.linspace(0,653,246)
    ax.plot(x,335+3*np.sin(x*.315)+1.492*np.cos(x*.764),c="#09a6d2",lw=3,zorder=.514)
    ax.plot(x[7:-5],85+7*np.cos(x[7:-5]*.0194)+2*np.sin(x[7:-5]*.073),c="#a87944",lw=3,zorder=.615)
    plate_rect(ax,[104,303,489,46],fc=PAPER,ec=INK,lw=1.956,z=.735)
    pts=np.array(d["nodes"]+[[222,230],[394,196],[79,131]],float)
    for j,(x,y) in enumerate(pts):
        if j in (0,17,18,19):
            w=[59,127,43,133][(0,17,18,19).index(j)]
            b=d["labels"][0] if not j else d["external"][j-17]
            plate_rect(ax,[x-w*.5,y-17,w,34],b,PAPER,r,11.531,lw=1.326,r=-1 if not j else 10,bold=True,z=3.113)
        else:
            plate_rect(ax,[x-5,y-8,10,10],fc="black",r=-1,z=3.223)
            sheet_note(ax,x,y+13,d["labels"][j],11.394,b=True,va="bottom",ital=j==5,
                       bbox=dict(fc="#ffffffed",ec="none",pad=.671),z=3.637)
    for c,links in [(INK,d["edges"]),(r,d["impact"])]:
        for a,b,rad in links:
            p,q=pts[[a,b]]
            ax.add_patch(patches.FancyArrowPatch(p,q,arrowstyle="-|>",connectionstyle=f"arc3,rad={rad}",
                shrinkA=18 if a==0 or a>=17 else 4,shrinkB=9.822,mutation_scale=11.855,fc=c,ec=c,lw=1.217,zorder=.986))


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


def sheet_note(ax,x,y,s,fs=8.41,c=INK,b=False,ha="center",va="center",rot=0,ital=False,z=4,**kw):
    return ax.text(x,y,s,fontsize=fs,color=c,ha=ha,va=va,rotation=rot,style="italic" if ital else "normal",
                  weight="bold" if b else "normal",zorder=z,**kw)


def drawing_board(ax,w,h):
    """制图坐标以左下为原点。矢量图元共享等比例坐标，字号另用点指定。"""
    schematic(ax)
    ax.set(xlim=(0,w),ylim=(0,h))
    ax.set_aspect("equal",adjustable="box")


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
    'foodGraph': draw_foodGraph,
}
EXAMPLE = sample_foodGraph
make_example = page_sample
render = page_render


if __name__ == "__main__":
    main()
