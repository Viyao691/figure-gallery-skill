"""N137 · 定植波高阈值的站点排序
独立示例 · A 风格接近。使用模拟数据，仅用于看画法。
Reference: https://www.nature.com/articles/s41586-026-11089-z/figures/3

python N137.py --write-example demo.json
python N137.py --data demo.json --out result --format svg pdf png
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
ID = 'N137'
SEED = 137
PALETTE = ['#67b9ec', '#ff893b', '#86bb4e', '#eecc41']
SIZE = (10.33, 4.54)
PANELS = [
    ('a', 'siteBox', (0.086, 0.261, 0.383, 0.62)),
    ('b', 'siteEnvelope', (0.592, 0.261, 0.384, 0.62)),
]
MARKS = [[0.007, 0.972], [0.518, 0.972]]
DESIGN = {'font': 7.4}


def color(i):
    return PALETTE[i % len(PALETTE)]


def names(n, stem=""):
    return [stem + (chr(65 + i) if i < 26 else str(i + 1)) for i in range(n)]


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


def sample_sites(rng):
    n = 22
    labels = ['Site ' + str(1 + j) for j in range(n)]
    samples = [[], []]
    for j in range(n):
        m = 0.04 + 0.08 * np.sqrt(j)
        for k in (0, 1):
            v = rng.lognormal(np.log(m) + 0.185 * k, 0.215 + 0.324 / (1 + j) + k * 0.041, 53)
            samples[k].append(v)
    names = ['Low', 'High']
    order = np.argsort([np.median(v) for v in samples[0]])
    labels = [labels[j] for j in order]
    series = [dict(name=names[k], samples=[a[j] for j in order]) for k, a in enumerate(samples)]
    return dict(a=dict(series=series, categories=labels, ylabel='Height (m)', log=True), b=dict(source_samples='a', categories=labels, ylabel='Height (m)', key='Median and limits'))


def draw_siteBox(ax,d,i):
    ax.spines[:].set_visible(True)
    for j,s in enumerate(d["series"]):
        if d['log'] and any(min(r)<=0 for r in s["samples"]):raise ValueError("对数箱线要求全部观测为正")
        ax.boxplot(s["samples"],positions=np.arange(len(s['samples']))+.365*j-.18,widths=.348,patch_artist=True,showfliers=False,manage_ticks=False,
                   boxprops=dict(fc=color(j),ec="none"),whiskerprops=dict(color=color(j)),capprops=dict(color=color(j)),medianprops=dict(color="white",lw=.8))
    if d["log"]:ax.set_yscale("log")
    ax.set_xticks(range(len(d["categories"])),d["categories"],ha='right',rotation=57,fontsize=6.8)
    ax.legend(handles=[patches.Patch(color=color(j),label=r["name"]) for j,r in enumerate(d["series"])],fontsize=7.2,loc="upper left")
    axis_names(ax,d,8.4)


def draw_siteEnvelope(ax,d,i):
    rows=d['samples']
    x=np.arange(len(rows))
    if len(x)!=len(d['categories']):raise ValueError("站点名称与观测不匹配")
    q=np.array([np.percentile(vector(v),[5,25,50,75,95]) for v in rows]).T
    ax.fill_between(x,0,q[2],fc="#cbe8f8",alpha=.94)
    for j in range(5):ax.scatter(x,q[j],s=15,label=f"P{[5,25,50,75,95][j]}",c=color(j),ec='white',lw=.24)
    ax.set_ylim(0,q.max()*1.12)
    ax.legend(loc="upper left",fontsize=6.7,handletextpad=.16,labelspacing=.11)
    ax.set_xticks(x,d["categories"],ha="right",rotation=57,fontsize=6.8)
    ax.text(.637,.211,d["key"],transform=ax.transAxes,fontsize=7.8,ha="center")
    ax.spines[:].set_visible(True)
    axis_names(ax,d,8.4)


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
    if source:=d.get("source_samples"):
        if spec[source]['categories']!=d['categories']:raise ValueError("两图需用同一站点排序")
        d["samples"]=spec[source]['series'][d.get('series_index',0)]['samples']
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
    'siteBox': draw_siteBox,
    'siteEnvelope': draw_siteEnvelope,
}
EXAMPLE = sample_sites
make_example = page_sample
render = page_render


if __name__ == "__main__":
    main()
