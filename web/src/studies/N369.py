"""N369 · 群体合作中的策略干预
独立示例 · A 风格接近。使用模拟数据，仅用于看画法。
Reference: https://www.nature.com/articles/s41562-023-01686-7/figures/1

python N369.py --write-example demo.json
python N369.py --data demo.json --out result --format svg pdf png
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
ID = 'N369'
SEED = 369
PALETTE = ['#fae1e1', '#92b6da', '#d88a8b', '#2aa756', '#c8e3db', '#e3f1e8', '#f5f5f5']
SIZE = (12.77, 9.91)
PANELS = [
    ('a', 'graphRounds', (0.026, 0.672, 0.944, 0.299)),
    ('b', 'selectEdge', (0.046, 0.372, 0.924, 0.251)),
    ('c', 'passGNN', (0.019, 0.045, 0.962, 0.272)),
]
MARKS = [[0.006, 0.994], [0.006, 0.616], [0.006, 0.323]]
DESIGN = {'letter': 14.8}


def color(i):
    return PALETTE[i % len(PALETTE)]


def small(ax):
    return ax.get_position().width * ax.figure.get_figwidth() < 2.35


def schematic(ax):
    ax.set(xlim=(0, 1), ylim=(0, 1))
    ax.set_axis_off()


def arrow(ax, start, end, c=INK, lw=.85, bend=0, **kwargs):
    ax.add_patch(patches.FancyArrowPatch(start, end, arrowstyle="-|>", mutation_scale=6,
                 connectionstyle=f"arc3,rad={bend}", color=c, lw=lw, **kwargs))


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


def sample_recommend(rng):
    points = np.array([[0.092, 0.57], [0.346, 0.856], [0.347, 0.523], [0.329, 0.173], [0.621, 0.702], [0.641, 0.364], [0.906, 0.786], [0.913, 0.131]])
    edges = [[0, 2], [1, 2], [2, 3], [2, 4], [2, 5], [4, 5], [4, 6], [3, 5], [5, 7]]
    labels = ['Players choose\nindividual actions', 'Planner recommends\nchanges to links', 'Players accept or\nreject connections', 'Players choose\nnew actions']
    proposals = [[1, 4, 1], [4, 7, 1], [3, 5, -1]]
    groups = [1, 1, 1, 2, 1, 2, 2, 1]
    stages = []
    for step in range(4):
        stages.append(dict(states=groups if step < 3 else [1, 1, 1, 2, 1, 1, 2, 1], connections=edges if step < 3 else [e for e in edges if e != [3, 5]] + [[1, 4]], changes=proposals if step == 1 else [[1, 4, 1], [3, 5, -1]] if step == 2 else [], title=labels[step]))
    return dict(a=dict(stages=stages, points=points), b=dict(points=points, before=stages[0], after=stages[1], labels=['Graph neural\nnetwork', 'Value  ω(s)', 'Policy  π(s)']), c=dict(inputs=['u', 'V', 'E'], outputs=['ω   (value estimate)', 'V′', 'E′   (policy logits)'], layer='MLP', merges=['ρ (V,u)', 'ρ (E,u)', 'ρ (E,V)'], depth=2))


def node_board(ax,p,s,diameter=25.52):
    schematic(ax);ax.add_patch(patches.Rectangle((0,0),1,1,fc=color(6),lw=0))
    p=np.asarray(p,float)
    for a,b in s["connections"]:ax.plot(*p[[a,b]].T,lw=1.48,c=INK,zorder=2)
    for a,b,k in s["changes"]:
        ax.plot(*p[[int(a),int(b)]].T,lw=2.42,c=color(3) if k>0 else "#d62a19",ls="--",zorder=3)
    ax.scatter(*p.T,fc=[color(k) for k in s["states"]],ec=INK,lw=1.18,s=diameter**2,zorder=4,clip_on=False)


def draw_graphRounds(ax,d,i):
    schematic(ax)
    for j,s in enumerate(d["stages"]):
        x=.258*j
        q=ax.inset_axes([x,.014,.213,.748])
        node_board(q,d["points"],s,24.66)
        ax.text(x+.105,.907,s["title"],ha="center",va="center",fontsize=11.45)
        if j<3:arrow(ax,(x+.218,.39),(x+.254,.39),lw=1.21)
    ax.text(1.005,.391,"…",fontsize=15.31)


def draw_selectEdge(ax,d,i):
    schematic(ax)
    for x,key in [(.0,"before"),(.794,"after")]:
        node_board(ax.inset_axes([x,.16,.203,.674]),d["points"],d[key],21.98)
    ax.add_patch(patches.FancyBboxPatch((.251,.023),.493,.941,boxstyle="round,pad=.014,rounding_size=.04",
                                     lw=.913,ec=INK,fc="#e4eef4"))
    ax.add_patch(patches.Rectangle((.283,.196),.216,.621,lw=.93,ec=INK,fc=color(5)))
    ax.text(.391,.5,d["labels"][0],fontsize=12.77,ha="center",va="center")
    for k,y in enumerate([.75,.251]):
        ax.add_patch(patches.Rectangle((.57,y-.132),.156,.264,lw=.94,ec=INK,fc=color(0)))
        ax.text(.648,y,d["labels"][k+1],ha="center",va="center",fontsize=11.32)
        z=.46 if k else .55
        ax.plot([.51,.532,.532],[z,z,y],c=INK,lw=.86);arrow(ax,(.532,y),(.569,y))
    arrow(ax,(.191,.5),(.283,.5));arrow(ax,(.73,.5),(.808,.5))
    ax.plot([.727,.739,.739],[.252,.252,.502],c=INK,lw=.84)


def draw_passGNN(ax,d,i):
    schematic(ax)
    ax.add_patch(patches.Rectangle((.08,.028),.754,.892,fc=color(5),lw=0))
    levels=np.array([.797,.482,.156])
    for j,y in enumerate(levels):
        for x,w,word,shade in [(0,.051,d["inputs"][j],6),(.864,.137,d["outputs"][j],6 if j==1 else 0)]:
            ax.add_patch(patches.Rectangle((x,y-.097),w,.194,fc=color(shade),lw=0))
            ax.text(x+w/2,y,word,ha="center",va="center",fontsize=9.72)
    depth=int(d["depth"])
    for y in levels:arrow(ax,(.047,y),(.863,y),lw=.972)
    for k in range(depth):
        origin=.083+k*.745/depth
        xs=origin+np.array([.856,.512,.134])*.745/depth
        for j,y in enumerate(levels):
            x=xs[j]
            ax.add_patch(patches.Rectangle((x-.023,y-.089),.046,.178,ec=INK,fc=color(4),lw=.913,zorder=4))
            ax.text(x,y,d["layer"],ha="center",va="center",fontsize=8.414,zorder=5)
            if j:
                arrow(ax,(origin-.018,levels[j-1]),(x-.019,y),lw=.747)
                arrow(ax,(x+.019,y),(xs[j-1]-.016,levels[j-1]),lw=.781)
        mid=((xs[0]+xs[1])/2,.326)
        arrow(ax,(xs[2]+.019,levels[2]),mid,bend=.19,lw=.73)
        arrow(ax,mid,(xs[0]-.01,levels[0]-.073),bend=.26,lw=.773)
        for j,(x,y) in enumerate([((xs[0]+xs[1])/2,.636),((xs[0]+xs[1])/2,.326),((xs[1]+xs[2])/2,.326)]):
            ax.add_patch(patches.Ellipse((x,y),.052,.112,fc=color(4),ec=INK,lw=.763,zorder=4))
            ax.text(x,y,d["merges"][j],fontsize=6.93,ha="center",va="center",zorder=5)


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
    'graphRounds': draw_graphRounds,
    'passGNN': draw_passGNN,
    'selectEdge': draw_selectEdge,
}
EXAMPLE = sample_recommend
make_example = page_sample
render = page_render


if __name__ == "__main__":
    main()
