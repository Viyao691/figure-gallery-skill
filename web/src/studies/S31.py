"""S31 · 逐年暴露人天数的区域构成
独立示例 · A 风格接近。使用模拟数据，仅用于看画法。
Reference: https://pmc.ncbi.nlm.nih.gov/articles/PMC13666011/figure/F4/

python S31.py --write-example demo.json
python S31.py --data demo.json --out result --format svg pdf png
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
ID = 'S31'
SEED = 1031
PALETTE = ['#ed111b', '#3476b2', '#4aa949', '#9954af', '#a45815', '#faec36']
SIZE = (11.94, 7.94)
PANELS = [
    ('a', 'regionalAreas', (0.068, 0.077, 0.917, 0.901)),
]
MARKS = [[]]
DESIGN = {'font': 7.29}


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


def sample_annual(rng):
    years = np.arange(2000, 2020)
    nameset = [['Africa', 'Asia', 'Europe', 'North America', 'Oceania', 'South America'], ['Low income', 'Lower middle', 'Upper middle', 'High income'], ['Group I', 'Group II', 'Group III']]
    tables = []
    for k, labels in enumerate(nameset):
        level = np.exp(0.056 * (years - years[0]))
        first = rng.gamma(2.32, 3.11, (len(labels), len(years))) * level
        other = rng.gamma(3.36, 1.51, (len(labels), len(years))) * np.sqrt(level)
        tables.append(dict(labels=labels, top=first, bottom=other, divisors=rng.uniform(7, 33, (len(labels), len(years)))))
    return dict(a=dict(tables=tables, x=years, ylabels=['Annual total', 'Per unit', 'Secondary total']))


def draw_regionalAreas(ax,d,i):
    schematic(ax);x=vector(d["x"])
    for j,t in enumerate(d["tables"]):
        a,b,c=[np.asarray(t[z]) for z in ["top","bottom","divisors"]]
        if np.min(c)<=0 or not a.shape==b.shape==c.shape==(len(t["labels"]),len(x)):
            raise ValueError("两组总量和分母按相同分类、年份提供，分母为正")
        for k,v in enumerate([a,a/c,b]):
            q=ax.inset_axes([.342*j,.703-.351*k,.192,.282])
            labels=t["labels"];tones=[color(n) for n in range(len(labels))]
            if k==1:
                for n,h in enumerate(v):q.plot(x,h,label=labels[n],c=tones[n],lw=.976,ls=(0,(n+1,1.91)) if n else "-")
            else:q.stackplot(x,*v[::-1],colors=tones[::-1],labels=labels[::-1],lw=0)
            q.spines[:].set_color("#959797");q.spines[:].set_linewidth(.46)
            q.set_xlim(x.min(),x.max());q.set_ylim(bottom=0)
            q.set_axisbelow(True);q.grid(c=GRID,lw=.416)
            q.xaxis.set_major_locator(MaxNLocator(4,integer=True));q.yaxis.set_major_locator(MaxNLocator(4))
            q.tick_params(labelsize=6.84,pad=1.44,length=1.36)
            if not j:q.set_ylabel(d["ylabels"][k],fontsize=8.17,labelpad=1.96)
            q.legend(loc="center left",bbox_to_anchor=(1,.5),handlelength=1.41,labelspacing=.37,fontsize=6.84,reverse=k!=1)


DRAW = {
    'regionalAreas': draw_regionalAreas,
}
EXAMPLE = sample_annual
make_example = page_sample
render = page_render


if __name__ == "__main__":
    main()
