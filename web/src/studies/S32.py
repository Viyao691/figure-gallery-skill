"""S32 · 国家暴露水平与复合风险
独立示例 · A 风格接近。使用模拟数据，仅用于看画法。
Reference: https://pmc.ncbi.nlm.nih.gov/articles/PMC13666011/figure/F5/

python S32.py --write-example demo.json
python S32.py --data demo.json --out result --format svg pdf png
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
ID = 'S32'
SEED = 1032
PALETTE = ['#ffa778', '#6fcc86', '#fd6166', '#e8bfca', '#154f88', '#9fc0dc']
SIZE = (7.87, 5.79)
PANELS = [
    ('a', 'exposureBubble', (0.106, 0.605, 0.384, 0.325)),
    ('b', 'exposureBubble', (0.602, 0.605, 0.373, 0.325)),
    ('c', 'exposureBubble', (0.106, 0.139, 0.384, 0.321)),
]
MARKS = [[], [], []]
DESIGN = {'font': 8.1}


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


def sample_continents(rng):
    doc = {}
    names = ['Africa', 'Asia', 'Europe', 'North', 'Oceania', 'South']
    for j in range(3):
        x = rng.beta(1.47, 0.89, 340)
        y = x ** (0.55 if j == 2 else 0.72) * rng.uniform(0.6, 1.0, len(x)) + rng.beta(2.0, 5.0, len(x)) * 0.43 * (1 - x)
        if j == 1:
            y = rng.beta(2, 1.3, len(x)) * (1 - 0.51 * x)
        a = rng.integers(0, len(names), len(x))
        doc['abc'[j]] = dict(x=x * 100, y=y * 100, group=a, scale=100 * x * y, categories=names, title=['Annual person days', 'Days per person', 'Annual persons'][j], xlabel='Exposure to heat (%)', ylabel='Exposure to risk (%)', size_key='Product × 100', legend=j == 2)
    return doc


def draw_exposureBubble(ax,d,i):
    x,y=paired(d)
    size=vector(d["scale"])
    group=np.asarray(d['group'])
    if (size<0).any() or not len(size)==len(group)==len(y) or not np.isin(group,np.arange(len(d['categories']))).all():
        raise ValueError("气泡面积与组别必须逐行对应")
    for j,name in enumerate(d['categories']):
        mask=group==j
        ax.scatter(x[mask],y[mask],s=.58*size[mask],color=color(j),lw=.22,ec=INK,alpha=.66)
    ax.set(xlim=(-4,104),ylim=(-4,105))
    ax.set_xticks([0,25,50,75,100]);ax.set_yticks([0,25,50,75,100])
    ax.set_title(d["title"],loc="left",weight="bold",family="DejaVu Serif",fontsize=9.7)
    ax.set_xlabel(d['xlabel'],fontsize=8.4);ax.set_ylabel(d['ylabel'],fontsize=8.4)
    if d.get("legend"):
        handles=[Line2D([],[],marker="o",ms=5.3,color=color(j),lw=0,label=s) for j,s in enumerate(d["categories"])]
        ax.legend(handles=handles,title="Group",loc="center left",bbox_to_anchor=(1.82,.5),fontsize=8.4)
        for j,q in enumerate(range(20,101,20)):
            ax.scatter([1.28],[.745-.138*j],s=.58*q,c="#9f9f9f",transform=ax.transAxes,clip_on=False)
            ax.text(1.345,.745-.138*j,str(q),va="center",transform=ax.transAxes,fontsize=8)
        ax.text(1.235,.892,d["size_key"],transform=ax.transAxes,fontsize=8.4)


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


def paired(s):
    x=vector(s['x'],'横坐标')
    y=vector(s['y'],'纵坐标')
    if len(x)!=len(y):
        raise ValueError('横坐标和纵坐标长度不同')
    return x,y


DRAW = {
    'exposureBubble': draw_exposureBubble,
}
EXAMPLE = sample_continents
make_example = page_sample
render = page_render


if __name__ == "__main__":
    main()
