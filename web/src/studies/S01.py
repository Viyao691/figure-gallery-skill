"""S01 · 城市组织形态的网络原型
独立示例 · A 风格接近。使用模拟数据，仅用于看画法。
Reference: https://pmc.ncbi.nlm.nih.gov/articles/PMC13665940/figure/F1/

python S01.py --write-example demo.json
python S01.py --data demo.json --out result --format svg pdf png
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
ID = 'S01'
SEED = 1001
PALETTE = ['#313131', '#666666', '#494949', '#050505']
SIZE = (8.87, 7.58)
PANELS = [
    ('a', 'graphStrip', (0.011, 0.776, 0.978, 0.211)),
    ('b', 'graphStrip', (0.011, 0.517, 0.978, 0.211)),
    ('c', 'graphStrip', (0.011, 0.263, 0.978, 0.211)),
    ('d', 'graphStrip', (0.011, 0.017, 0.978, 0.211)),
]
MARKS = [[], [], [], []]
DESIGN = {}


def color(i):
    return PALETTE[i % len(PALETTE)]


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


def sample_clustering(rng):

    def chain(n, bridge=False, extra=()):
        t = np.arange(6) * np.pi / 3
        points = []
        edges = []
        centres = np.linspace(0.146, 0.854, n)
        for j, x in enumerate(centres):
            points.extend(np.c_[x + 0.113 * np.cos(t), 0.5 + 0.314 * np.sin(t)])
            edges.extend([[j * 6 + k, j * 6 + (k + 1) % 6] for k in range(6)])
            if j > 0 and (not bridge):
                edges.append([(j - 1) * 6, j * 6 + 3])
        sizes = [165] * len(points)
        if bridge:
            points.append([0.5, 0.5])
            edges.extend([[0, n * 6], [n * 6, n * 6 - 3]])
            sizes.append(415)
        return dict(nodes=points, edges=edges + list(extra), sizes=sizes)
    a = dict(nodes=[[0.5, 0.894], [0.318, 0.546], [0.682, 0.546], [0.174, 0.104], [0.409, 0.104], [0.59, 0.104], [0.831, 0.104]], edges=[[0, 1], [0, 2], [1, 3], [1, 4], [2, 5], [2, 6]], sizes=[730, 375, 375, 151, 151, 151, 151])
    panels = [a, chain(3, extra=[]), chain(2, True), chain(3, extra=[[2, 16], [1, 17], [5, 11]])]
    labels = [['Hierarchy', 'Central coordination'], ['Peer groups', 'Multicore network'], ['Connector', 'Bridged clusters'], ['Decentralized', 'Clusters + shortcuts']]
    return {k: dict(item, caption=label) for k, item, label in zip('abcd', panels, labels)}


def draw_graphStrip(ax,d,i):
    from matplotlib.collections import LineCollection
    schematic(ax);p=np.array(d["nodes"]);p[:,0]=.302+.696*p[:,0]
    size=vector(d["sizes"])
    edges=np.array(d["edges"],int)
    ax.add_collection(LineCollection(p[edges],colors=color(0),lw=1.28))
    ax.scatter(*p.T,s=size,fc=[color(3 if a>520 else 2 if a>230 else 1) for a in size],lw=0,zorder=3,clip_on=False)
    for j,item in enumerate(d["caption"]):
        ax.text(.002,.579-.163*j,item,va="center",weight="bold" if not j else "normal",fontsize=13.53,color="#363636")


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


def vector(values,label='数据',minimum=1):
    arr=np.asarray(values,float)
    if arr.ndim!=1 or len(arr)<minimum or not np.isfinite(arr).all():
        raise ValueError(label+" 应是一维有限数值，长度至少为 "+str(minimum))
    return arr


DRAW = {
    'graphStrip': draw_graphStrip,
}
EXAMPLE = sample_clustering
make_example = page_sample
render = page_render


if __name__ == "__main__":
    main()
