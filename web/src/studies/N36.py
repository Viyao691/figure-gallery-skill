"""N36 · 累计暴露曲线与阈值分布
独立示例 · A 风格接近。使用模拟数据，仅用于看画法。
Reference: https://www.nature.com/articles/s41586-025-08907-1/figures/1

python N36.py --write-example demo.json
python N36.py --data demo.json --out result --format svg pdf png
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
ID = 'N36'
SEED = 36
PALETTE = ['#8a0000', '#ba8504', '#4182ba']
SIZE = (8.87, 7.51)
PANELS = [
    ('a', 'lifespan', (0.106, 0.127, 0.859, 0.83)),
]
MARKS = [[]]
DESIGN = {'font': 7.6}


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


def sample_lifespan(rng):
    rows = []
    for i in range(3):
        year = np.arange(1890 + 35 * i, 2120, 1)
        raw = rng.gamma(1.1, 0.266, len(year)) * (1 + 0.91 * np.sin(np.arange(len(year)) * 0.21))
        t = np.maximum((year - (1984 - i * 11)) / 100, 0)
        curves = np.array([t ** 1.45 * (2.65 + i ** 2 * 4.42) * a for a in [1.03, 0.696, 0.41]])
        background = rng.gamma(1.7, 0.64, 367)
        names = ['High', 'Central', 'Low']
        unit = 'Cumulative excess'
        yearlab = 'Year'
        rows.append(dict(x=year, raw=curves, reference=background, trace=raw, quantile=0.98, names=names, ylabel=unit, xlabel=yearlab))
    return dict(a=dict(rows=rows), **{})


def draw_lifespan(ax,d,i):
    schematic(ax)
    if len(d['rows'])!=3:raise ValueError("需要三组轨迹")
    for j,(s,y,h) in enumerate(zip(d["rows"],[.783,.512,.028],[.171,.171,.374])):
        a=ax.inset_axes([.02,y,.641,h])
        b=ax.inset_axes([.816,y,.143,h],sharey=a)
        x=vector(s['x']);base=vector(s["reference"]);cut=np.quantile(base,s["quantile"])
        a.plot(x,s["trace"],c="#b8b8b8",lw=.47,alpha=.71)
        for k,(vals,t) in enumerate(zip(s["raw"],s["names"],strict=True)):
            a.plot(x,vals,c=color(k),lw=1.13 if j<2 else 1.69,label=t)
            b.axhline(vals[-1],c=color(k),lw=1.01)
            hits=np.where(np.array(vals)>cut)[0]
            if k==0 and j==2 and len(hits):
                ix=hits[0]
                a.annotate(f"First above limit\n{x[ix]:g}",xy=(x[ix],vals[ix]),xycoords='data',
                        xytext=(.166 if ix>len(x)*.43 else .696,.741),textcoords="axes fraction",ha='center',
                        fontsize=7.4,arrowprops=dict(arrowstyle="->",lw=.81),bbox=dict(fc=PAPER,alpha=.77,ec="none",pad=.64))
        b.hist(base,bins=24,orientation='horizontal',density=True,fc="#e7e0d0",ec="#aeaaa4",lw=.34)
        for q,t in [(a,chr(97+2*j)),(b,chr(98+2*j))]:
            q.axhline(cut,ls='--',c="#606060",lw=.8)
            q.spines[["top","right"]].set_visible(False)
            q.tick_params(labelsize=7.15,pad=1.7)
            q.text(-.156 if q is a else -.439,1.061,t,weight="bold",fontsize=9.4,transform=q.transAxes)
            q.yaxis.set_major_locator(MaxNLocator(5 if j==2 else 3))
            q.xaxis.set_major_locator(MaxNLocator(5 if q is a else 2))
        a.margins(x=.015)
        a.set_ylabel(s["ylabel"],fontsize=7.77,labelpad=1.9)
        b.set_xlabel("Density",fontsize=7.3,labelpad=1.18)
        if j==2:
            a.set_xlabel(s['xlabel'],fontsize=7.6)
            a.legend(ncols=3,loc="upper center",bbox_to_anchor=(.58,-.216),fontsize=7.53)
        else:b.text(1.093,.857,f"Limit\n{cut:.2g}",transform=b.transAxes,va="top",fontsize=7.05)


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
    'lifespan': draw_lifespan,
}
EXAMPLE = sample_lifespan
make_example = page_sample
render = page_render


if __name__ == "__main__":
    main()
