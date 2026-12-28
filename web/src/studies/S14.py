"""S14 · 树种排放潜力与相关性
独立示例 · A 风格接近。使用模拟数据，仅用于看画法。
Reference: https://pmc.ncbi.nlm.nih.gov/articles/PMC13488892/figure/F5/

python S14.py --write-example demo.json
python S14.py --data demo.json --out result --format svg pdf png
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
ID = 'S14'
SEED = 1014
PALETTE = ['#8bd3c5', '#1d76aa']
SIZE = (10.48, 3.97)
PANELS = [
    ('a', 'dotRank', (0.078, 0.373, 0.55, 0.513)),
    ('b', 'dotFit', (0.749, 0.197, 0.225, 0.696)),
]
MARKS = [[0.01, 0.957], [0.659, 0.96]]
DESIGN = {'font': 8.19}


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
    if loc:=d.get("position_source"):
        d.update(x=spec[loc]["x"],y=spec[loc]["y"])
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


def paired(s):
    x=vector(s['x'],'横坐标')
    y=vector(s['y'],'纵坐标')
    if len(x)!=len(y):
        raise ValueError('横坐标和纵坐标长度不同')
    return x,y


def sample_dotRank(rng):
    x = rng.uniform(5, 72, 23)
    y = np.maximum(0.1, 0.25 * x + 3 + rng.normal(0, 4.41, len(x)))
    nm = [f'Species {j + 1}' for j in range(len(x))]
    labels = ['Fraction (%)', 'Emission potential']
    return dict(a=dict(x=x, y=y, labels=nm, names=labels), b=dict(position_source='a', names=labels), **{})


def draw_dotRank(ax,d,i):
    x,y=paired(d);ix=np.argsort(-x);t=np.arange(len(x))
    a=ax.twinx()
    ax.bar(t,x[ix],fc=color(0),width=.66,label=d["names"][0])
    a.scatter(t,y[ix],s=14,fc=color(1),label=d["names"][1],lw=0)
    ax.set_xticks(t,np.array(d["labels"])[ix],ha="right",rotation=62,fontsize=7.92,style="italic")
    ax.set_ylabel(d["names"][0],fontsize=9.01,weight="bold")
    a.set_ylabel(d["names"][1],fontsize=8.29,weight="bold")
    ax.margins(x=.015);a.margins(y=.16)
    ax.legend(handles=[ax.containers[0],a.collections[0]],loc='lower right',bbox_to_anchor=(1,1.009),ncols=2,fontsize=7.95,borderpad=.022)
    a.tick_params(labelsize=7.6)


def draw_dotFit(ax,d,i):
    x,y=paired(d)
    if min(np.ptp(x),np.ptp(y))==0:raise ValueError("常量不能计算相关系数")
    m,b=np.polyfit(x,y,1);r=np.corrcoef(x,y)[0,1]
    ax.scatter(x,y,fc=color(1),ec=INK,lw=.41,s=17.16)
    t=np.linspace(min(x),max(x),60)
    ax.plot(t,m*t+b,lw=1.87,color=INK)
    ax.set_xlabel(d['names'][0],fontsize=8.81,weight="bold")
    ax.set_ylabel(d['names'][1],fontsize=8.66)
    ax.text(.954,.057,f"r = {r:.2f}\ny = {m:.2g}x {b:+.2g}",ha="right",va="bottom",fontsize=7.41,transform=ax.transAxes,
            bbox=dict(fc=PAPER,alpha=.9,ec="#888888",pad=1.55,lw=.51))
    ax.margins(x=.093,y=.169);ax.spines[:].set_visible(True)


DRAW = {
    'dotFit': draw_dotFit,
    'dotRank': draw_dotRank,
}
EXAMPLE = sample_dotRank
make_example = page_sample
render = page_render


if __name__ == "__main__":
    main()
