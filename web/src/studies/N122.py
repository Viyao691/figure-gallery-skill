"""N122 · 轨道交通与接驳巴士双层网络
独立示例 · A 风格接近。使用模拟数据，仅用于看画法。
Reference: https://doi.org/10.1371/journal.pone.0277577.g002

python N122.py --write-example demo.json
python N122.py --data demo.json --out result --format svg pdf png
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
ID = 'N122'
SEED = 122
PALETTE = ['#963263', '#fc0505', '#0f23ca']
SIZE = (10.34, 6.21)
PANELS = [
    ('a', 'shuttle', (0.034, 0.166, 0.931, 0.791)),
]
MARKS = [[]]
DESIGN = {}


def color(i):
    return PALETTE[i % len(PALETTE)]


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


def sample_shuttle(rng):
    n = 7
    pts = [[0.251, 0.914], [0.749, 0.914]]
    pts += [[x, 0.538] for x in np.linspace(0.126, 0.874, n)]
    pts += [[x, 0.369] for x in np.linspace(0.126, 0.874, n)]
    pts += [[0.5, 0.117], [0.5, 0.023], [0.5, 0.723], [0.5, 0.887], [0.023, 0.369], [0.977, 0.369]]
    m = n + 2
    centre = m + n // 2
    dispatch = [[0, k] if k < n // 2 + 2 else [1, k] for k in range(2, n + 2) if k != 2 + n // 2]
    bus = [[j, j + 1] for j in range(2, n + 1)]
    train = [[2 * n + 6, m], [m + n - 1, 2 * n + 7], [centre, 2 * n + 2], [2 * n + 2, 2 * n + 3], [centre, 2 * n + 4], [2 * n + 4, 2 * n + 5]]
    return dict(a=dict(points=pts, dispatch=dispatch, transfer=[[k, k + n] for k in range(2, n + 2)], train=train, bus=bus, closed=[[k, k + 1] for k in range(m, m + n - 1)], loop=[[2, 2 + n // 2], [2 + n // 2, n + 1]], switch=[m, m + n - 1], stops=list(range(2, n + 2)), depots=[0, 1], labels=['Disrupted', 'Rail', 'Bridging bus', 'Transfer', 'Dispatch', 'Station', 'Switchback', 'Bus stop', 'Depot']))


def draw_shuttle(ax,d,i):
    schematic(ax)
    names=d['labels'];p=np.asarray(d["points"])
    hues=[INK,INK,color(2),color(1),color(0)]
    handles=[]
    for j,key in enumerate(['closed','train','bus','transfer','dispatch','loop']):
        c=hues[j%5] if j<5 else color(2)
        for a,b in mesh_lines(p,d[key]):
            if not j:
                ax.plot(*np.stack((a,b)).T,c=c,lw=1.24)
                ax.scatter(*((a+b)/2),marker='x',s=47,lw=.87,c=c)
            else:
                ax.add_patch(patches.FancyArrowPatch(a,b,arrowstyle="-|>" if j in [3,4] else "<|-|>",mutation_scale=11.6,shrinkA=8.71,
                                shrinkB=8.71,lw=1.15,color=c,ls="-" if j==1 else "--",connectionstyle=f"arc3,rad={.25 if j==5 else 0}"))
        if j<5:handles.append(Line2D([],[],c=c,ls='--' if j>1 else '-',marker='x' if j==0 else None,lw=1.01,label=names[j]))
    stations=set(range(len(p)))-set(d['depots'])-set(d['stops'])-set(d['switch'])
    for j,(indices,c,marker) in enumerate([(sorted(stations),PAPER,"o"),(d['switch'],INK,"o"),(d['stops'],PAPER,"s"),(d['depots'],color(0),"o")]):
        ax.scatter(*p[indices].T,s=262 if j<3 else 359,fc=c,ec=INK if j<3 else c,marker=marker,lw=1.14,zorder=5)
        handles.append(Line2D([],[],lw=0,marker=marker,mfc=c,mec=INK,ms=8.55,label=names[j+5]))
    ax.legend(handles=handles[:5],loc='lower left',bbox_to_anchor=(-.012,-.117),fontsize=10.3,handlelength=3.8)
    q=ax.inset_axes([.605,-.091,.382,.287]);q.set_axis_off()
    q.legend(handles=handles[5:],loc="lower right",fontsize=10.3)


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


def mesh_lines(points,edges):
    xy=np.asarray(points,float);e=np.asarray(edges)
    if xy.ndim!=2 or xy.shape[1]!=2 or e.ndim!=2 or e.shape[1]!=2 or e.dtype.kind not in "iu" or e.min()<0 or e.max()>=len(xy):
        raise ValueError("边表需按点位行号从 0 开始，以整数索引配对")
    return xy[e]


DRAW = {
    'shuttle': draw_shuttle,
}
EXAMPLE = sample_shuttle
make_example = page_sample
render = page_render


if __name__ == "__main__":
    main()
