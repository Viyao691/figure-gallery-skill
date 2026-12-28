"""N113 · 多情景预测线与外部基准范围
独立示例 · A 风格接近。使用模拟数据，仅用于看画法。
Reference: https://www.nature.com/articles/s41560-025-01898-3/figures/4

python N113.py --write-example demo.json
python N113.py --data demo.json --out result --format svg pdf png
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
ID = 'N113'
SEED = 113
PALETTE = ['#ea812d', '#6dacf0', '#ed82de', '#a926f5', '#f94140', '#9acf23', '#00bbff', '#0f4287', '#189721', '#111111']
SIZE = (10.68, 6.14)
PANELS = [
    ('a', 'indexFan', (0.087, 0.25, 0.899, 0.727)),
]
MARKS = [[]]
DESIGN = {'font': 8.38}


def color(i):
    return PALETTE[i % len(PALETTE)]


def small(ax):
    return ax.get_position().width * ax.figure.get_figwidth() < 2.35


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


def sample_baseline(rng):
    x = np.arange(2020, 2051)
    t = np.linspace(0, 1, len(x))
    s = []
    ranges = []
    for k, q in enumerate([-0.38, -0.41, -0.374, -0.162, -0.35, -0.514, -0.39, -0.434, -0.328, -0.575]):
        y = 1 + (1 - np.exp(-3 * t)) * q + 0.064 * np.sin(6 * t + k * 0.39) * np.exp(-2 * t) * np.minimum(16 * t, 1)
        if k == 3:
            y += 0.03 * np.sin(7 * t)
        s.append(dict(y=y, name=['BAU', 'Medium', 'Policy I', 'High', 'Target', 'Low', 'Policy II', 'Alternative', 'Mid-term', 'Rapid'][k], ls=['-', '-', '-', '-', '-', '-', '--', '--', ':', '-'][k], width=1.55 if k == 7 else 1.03))
    for k in range(2):
        c = 1 + 0.08 * np.sin(t * 7 + 0.21) * np.exp(-4 * t) + 0.11 * t if not k else 1 - 0.4 * (1 - np.exp(-2.6 * t))
        w = np.minimum(t * 6.7, 1) * (0.035 + 0.027 * k)
        ranges.append(dict(low=c - w, high=c + w, color=['#f1c1ea', '#c2e1f2'][k]))
    return dict(a=dict(series=s, x=x, ranges=ranges, xlabel='Year', ylabel='Indexed demand'), **{})


def draw_indexFan(ax,d,i):
    x=vector(d["x"])
    for r in d["ranges"]:
        lo=vector(r['low']);hi=vector(r['high'])
        if not len(x)==len(lo)==len(hi) or np.any(hi<lo):raise ValueError("指数参考区间有误")
        ax.fill_between(x,lo,hi,fc=r["color"],alpha=.72,lw=0)
    for j,s in enumerate(d["series"]):
        y=vector(s["y"])
        if y[0]==0:raise ValueError('指数不能使用零基期')
        ax.plot(x,y/y[0],label=s["name"],lw=s['width'],ls=s["ls"],c=color(j))
    ax.set_xticks(x[::max(1,len(x)//24)]);ax.tick_params(axis="x",rotation=90);ax.margins(x=0)
    axis_names(ax,d,10.2)
    ax.legend(loc="upper center",ncols=5,bbox_to_anchor=(.5,-.189),fontsize=8.46,columnspacing=3.49,handlelength=2.79)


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


def axis_names(ax,d,fs=8.3):
    if d.get('xlabel'):ax.set_xlabel(d['xlabel'],fontsize=fs,labelpad=2.7)
    if d.get('ylabel'):ax.set_ylabel(d['ylabel'],fontsize=fs,labelpad=2.7)
    if d.get('title'):ax.set_title(d['title'],fontsize=d.get('title_size',fs),pad=d.get('pad',4),weight=d.get('weight','normal'))
    if 'xlim' in d:ax.set_xlim(*d['xlim'])
    if 'ylim' in d:ax.set_ylim(*d['ylim'])


DRAW = {
    'indexFan': draw_indexFan,
}
EXAMPLE = sample_baseline
make_example = page_sample
render = page_render


if __name__ == "__main__":
    main()
