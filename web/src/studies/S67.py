"""S67 · 三轨网络架构与性能排名
独立示例 · A 风格接近。使用模拟数据，仅用于看画法。
Reference: https://pmc.ncbi.nlm.nih.gov/articles/PMC7612213/figure/F1/

python S67.py --write-example demo.json
python S67.py --data demo.json --out result --format svg pdf png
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
ID = 'S67'
SEED = 1067
PALETTE = ['#3174a1', '#e1812b', '#3a923b', '#c33739', '#9672b2', '#855b4b', '#d879bb']
SIZE = (10.86, 6.23)
PANELS = [
    ('a', 'trackLattice', (0.021, 0.466, 0.961, 0.49)),
    ('b', 'barScore', (0.182, 0.102, 0.309, 0.272)),
    ('c', 'barScore', (0.681, 0.102, 0.293, 0.272)),
]
MARKS = [[0.006, 0.991], [0.005, 0.405], [0.555, 0.405]]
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


def sample_blockChart(rng):
    mats = [rng.uniform(0, 1, (14, 22)) for _ in range(5)]
    m = 17
    for k in range(5):
        s = rng.normal(0, 0.09, (m, m))
        mats.append(np.eye(m) + s + s.T)
    t = np.linspace(0, 15, 143)
    doc = dict(a=dict(maps=mats, paths=[np.c_[np.sin(t * (0.66 + j * 0.07)), np.sin(t * 1.34 + j * 0.3) + 0.266 * np.sin(3.8 * t)] for j in range(3)], stages=['Input', 'Projection', 'Interaction', 'Refinement', 'Output'], labels=['1D block', '2D block', '3D block']))
    for j, key in enumerate(['b', 'c']):
        n = 7 if not j else 5
        score = np.sort(rng.uniform(0.431, 0.848, n))
        if j:
            score = score[::-1]
        doc[key] = dict(values=score, margin=rng.uniform(0.031, 0.081, n), labels=names(n, 'Method '), title='Set ' + chr(65 + j), xlabel='Score', limits=[0.31, 0.981])
    return doc


def draw_trackLattice(ax,d,i):
    schematic(ax)
    for y in [.431,.801]:ax.add_patch(patches.Rectangle((.057,y-.106),.709,.233,fc="#e5e5e5",ec="none"))
    for j in range(5):
        x=.066+.165*j
        for k,y in enumerate([.804,.432]):
            s=ax.inset_axes([x-.031,y-.08-.055*k,.064,.182+.114*k])
            s.pcolormesh(d["maps"][j+5*k],cmap="viridis");s.set_axis_off()
            if j<4:arrow(ax,(x+.032,y),(x+.131,y),lw=1.1)
        if j in [1,2,3,4]:arrow(ax,(x,.711),(x,.584),lw=.87)
        if j in [1,3]:arrow(ax,(x+.03,.723),(x+.141,.534),lw=.88)
        ax.text(x,.215,d["stages"][j],fontsize=7.33,ha="center")
    for j,p in enumerate(d["paths"]):
        x=.396+.248*j
        a=ax.inset_axes([x-.036,.002,.079,.181]);a.set_axis_off()
        p=np.asarray(p)
        for k,arr in enumerate(np.array_split(p,11)):
            a.plot(*arr.T,lw=1.66,color=colors.hsv_to_rgb([k/12,.89,.929]))
        arrow(ax,(x+.052,.329),(x+.033,.145),lw=.883)
        if j:arrow(ax,(x-.206,.094),(x-.045,.094))
    for k,(left,bottom,w,h,c) in enumerate([(.184,.269,.289,.671,"#e2ab19"),(.506,.009,.282,.93,"#527cae")]):
        ax.add_patch(patches.Rectangle((left,bottom),w,h,lw=1.6,fc="none",ec=c))
        ax.text(left+.01,bottom+h+.017,d["labels"][k],fontsize=7.73)
    q=ax.inset_axes([.856,.329,.078,.273]);q.pcolormesh(np.asarray(d["maps"][-1])+np.asarray(d["maps"][-2]),cmap="viridis")
    q.set_axis_off()
    for a,b in [((.76,.842),(.887,.63)),((.76,.442),(.856,.442)),((.89,.32),(.89,.18))]:arrow(ax,a,b,lw=.997)
    ax.text(.912,.708,d["labels"][2],fontsize=7.16)


def draw_barScore(ax,d,i):
    v=vector(d["values"]);m=vector(d["margin"])
    if len(m)!=len(v) or len(v)!=len(d["labels"]) or any(m<0):raise ValueError("名称、数值和非负误差应一一对应")
    y=np.arange(len(v))
    ax.barh(y,v,xerr=m,color=[color(j) for j in range(len(v))],error_kw=dict(lw=.88,ecolor="#454140"))
    ax.set_yticks(y,d["labels"]);ax.invert_yaxis();ax.set_xlim(d["limits"])
    ax.set_title(d["title"],fontsize=8.97,pad=1.78)
    ax.set_xlabel(d["xlabel"],fontsize=8.42,labelpad=1.64)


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
    'barScore': draw_barScore,
    'trackLattice': draw_trackLattice,
}
EXAMPLE = sample_blockChart
make_example = page_sample
render = page_render


if __name__ == "__main__":
    main()
