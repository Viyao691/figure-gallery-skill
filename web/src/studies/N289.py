"""N289 · 城市路网中的三种路线形态
独立示例 · A 风格接近。使用模拟数据，仅用于看画法。
Reference: https://www.nature.com/articles/s41467-017-02374-7/figures/1

python N289.py --write-example demo.json
python N289.py --data demo.json --out result --format svg pdf png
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
ID = 'N289'
SEED = 289
PALETTE = ['#47A4F4', '#FA7876', '#B85708', '#64CA4A']
SIZE = (11.977, 4.052)
PANELS = [
    ('a', 'gridWaves', (0.009, 0.073, 0.318, 0.891)),
    ('b', 'gridWaves', (0.341, 0.073, 0.318, 0.891)),
    ('c', 'gridWaves', (0.672, 0.073, 0.318, 0.891)),
]
MARKS = [[0.008, 0.996], [0.34, 0.996], [0.67, 0.996]]
DESIGN = {'letter': 13}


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


def sample_ringGrid(rng):
    m = {}
    for j in range(3):
        arrows = []
        if j:
            for a, b in [(1, 1), (-1, 1), (-1, -1), (1, -1)]:
                for t, r in [(0.733, 1.029), (1.029, 0.733)]:
                    val = 0.233
                    arrows.append([a * t, b * r, a * (t + val), b * (r + val), '#459eeb'])
                if j == 2:
                    arrows.append([a * 0.517, b * 0.517, a * 1.137, b * 1.137, '#64c93f'])
                    arrows.append([0.673 * a, 0, 0.391 * a, 0, '#ff7472'] if b == 1 else [0, 0.673 * a, 0, 0.391 * a, '#ff7472'])
        m['abc'[j]] = dict(outer=1.72, inner=0.566, pitch=0.411, arrows=arrows, ring=1.34, radial=[0.416, 0.412])
    return m


def draw_gridWaves(ax,d,i):
    drawing_board(ax,4,4);ax.set(xlim=(-1.82,1.82),ylim=(-1.82,1.82))
    u=d["pitch"];r=d["ring"];brown="#c25e13";tone="#ed252c" if i else brown
    if min(u,r,d["outer"],d["inner"])<=0 or r<u:raise ValueError("半径或间距不适用")
    for a,c,style in [(d["outer"],tone,"--"),(d["inner"],brown,"--"),(r,"#626262" if i else brown,"-" if i else "--")]:
        plate_rect(ax,[-a,-a,2*a,2*a],fc="none",ec=c,lw=1.263,r=-1,z=1,pattern=style)
    p=[]
    for k in (-1,1):
        w=np.sqrt(r*r-u*u);hi=3*u if i==0 else np.sqrt(d["outer"]**2-u**2)
        for x in ([u,3*u] if not i else [u]):
            wire(ax,[(-hi,k*x),(hi,k*x)],"#505050",2.186,0,z=2)
            wire(ax,[(k*x,-hi),(k*x,hi)],"#505050",2.186,0,z=2)
        for h in (-1,1):
            for a,b in [(u,u),(w,u),(u,w),(r/np.sqrt(2),r/np.sqrt(2))] if i else [(u,u),(3*u,u),(u,3*u),(3*u,3*u)]:
                p.append([a*k,b*h])
    ax.scatter(*np.asarray(p).T,s=82,c="#adadad",lw=0,zorder=3.1)
    if not i:
        ax.scatter(0,0,c="black",s=80,zorder=4)
        wire(ax,[(0,0),d["radial"]],"black",1.344,8.14)
        sheet_note(ax,.172,.03,"r",11.784,ital=True)
    for x,y,a,b,c in d["arrows"]:
        ax.add_patch(patches.FancyArrowPatch((x,y),(a,b),arrowstyle="simple,head_length=6.7,head_width=8,tail_width=3.4",
                     fc=c,ec="none",mutation_scale=1.31,shrinkA=0,shrinkB=0,zorder=4.5))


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
    'gridWaves': draw_gridWaves,
}
EXAMPLE = sample_ringGrid
make_example = page_sample
render = page_render


if __name__ == "__main__":
    main()
