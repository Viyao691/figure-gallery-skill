"""N150 · 光伏退役规模与地区构成
独立示例 · A 风格接近。使用模拟数据，仅用于看画法。
Reference: https://www.nature.com/articles/s41586-026-10905-w/figures/1

python N150.py --write-example demo.json
python N150.py --data demo.json --out result --format svg pdf png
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
ID = 'N150'
SEED = 150
PALETTE = ['#30a6de', '#263984', '#f9bf21', '#c61012']
SIZE = (8.39, 7.08)
PANELS = [
    ('a', 'floatingRanges', (0.105, 0.586, 0.378, 0.361)),
    ('b', 'fanLimits', (0.587, 0.586, 0.385, 0.361)),
    ('c', 'rankSteps', (0.105, 0.209, 0.867, 0.286)),
]
MARKS = [[0.014, 0.984], [0.507, 0.984], [0.014, 0.531]]
DESIGN = {'font': 7.97}


def color(i):
    return PALETTE[i % len(PALETTE)]


def blend(a, b=PAPER, t=.5):
    return (1 - t) * np.array(colors.to_rgb(a)) + t * np.array(colors.to_rgb(b))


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


def sample_sharesGrowth(rng):
    x = np.arange(2020, 2061, 2)
    a = (x - 2020) / 40.0
    names1 = ['High income', 'Low income', 'Upper-middle', 'Lower-middle']
    ends = np.array([7.69, 0.92, 12.64, 5.75])
    n = 32
    start = np.array([304, 310, 302, 302, 301, 299])
    y = np.array([401, 344, 319, 396, 337, 309])
    curves = []
    for j, v in enumerate(ends):
        y0 = v * a ** (2.67 - j * 0.21) * (1 + 0.062 * np.sin(13 * a))
        curves.append(dict(name=names1[j], low=y0 * 0.821, high=y0 * 1.161))
    values = rng.lognormal(0, 1.32, n)
    values /= values.sum()
    return dict(a=dict(categories=['Case A', 'Case B', 'Case C'], start=start, end=y, headers=['Low price', 'High price'], tones=['#742385', '#39b1e2', '#eca020'], ylabel='Cumulative output (Mt)'), b=dict(x=x, curves=curves, xlabel='Year', ylabel='Annual output (Mt)'), c=dict(amount=values, types=rng.integers(0, 4, n), keys=names1, labels=['Region ' + f'{k + 1:02d}' for k in range(n)], ylabel='Cumulative share (%)'))


def draw_floatingRanges(ax,d,i):
    v,w=vector(d["start"]),vector(d["end"])
    labels=d["categories"];n=len(labels)
    if len(v)!=len(w) or len(v)!=n*len(d["headers"]) or np.any(w<v):raise ValueError("各类上界与下界要逐组对应")
    ax.spines[:].set_visible(True)
    for j,name in enumerate(d["headers"]):
        x=np.arange(n)+j*n
        ax.bar(x,w[x]-v[x],bottom=v[x],ec=INK,lw=.632,color=d["tones"],width=.598)
        if j:ax.axvline(x[0]-.5,lw=1.023,ls=":",c=INK)
        ax.text((j+.5)/len(d["headers"]),.927,name,ha="center",va="center",transform=ax.transAxes,fontsize=7.34)
    ax.set_xticks(np.arange(len(v)),labels*len(d["headers"]));ax.tick_params(axis="x",labelsize=6.91,pad=2)
    ax.set_ylim(min(v)-np.ptp(w)*.163,max(w)+np.ptp(w)*.305)
    axis_names(ax,d,7.97)


def draw_fanLimits(ax,d,i):
    x=vector(d["x"])
    ax.spines[:].set_visible(True)
    for j,row in enumerate(d["curves"]):
        lo=vector(row["low"]);hi=vector(row["high"])
        if np.any(lo>hi):raise ValueError("区间顺序相反")
        ax.fill_between(x,lo,hi,ec=color(j),lw=1.18,ls=(0,(2,2)),fc=blend(color(j),PAPER,.86),label=row["name"])
    ax.set_xlim(x[0],x[-1])
    ax.set_ylim(bottom=0)
    ax.legend(loc="upper left",fontsize=6.93,labelspacing=.49)
    ax.xaxis.set_major_locator(MaxNLocator(4,integer=True))
    axis_names(ax,d,8.02)


def draw_rankSteps(ax,d,i):
    v=vector(d["amount"]);g=np.asarray(d["types"])
    if min(v)<0 or not sum(v) or len(v)!=len(g):raise ValueError("份额要求非负且总量为正")
    ax.spines[:].set_visible(True)
    order=np.argsort(v);h=100*v[order]/sum(v)
    total=np.cumsum(h)
    ax.bar(range(len(v)),h,bottom=total-h,color=[color(k) for k in g[order]],width=.876,lw=0)
    ax.set_xticks(range(len(v)),[d["labels"][k] for k in order],rotation=90)
    ax.set_ylim(0,114);ax.set_xlim(-.55,len(v)-.45)
    ax.legend(handles=[patches.Patch(fc=color(j),label=t) for j,t in enumerate(d["keys"])],fontsize=7.6,ncols=2,loc="upper left")
    axis_names(ax,d,8.08)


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
    'fanLimits': draw_fanLimits,
    'floatingRanges': draw_floatingRanges,
    'rankSteps': draw_rankSteps,
}
EXAMPLE = sample_sharesGrowth
make_example = page_sample
render = page_render


if __name__ == "__main__":
    main()
