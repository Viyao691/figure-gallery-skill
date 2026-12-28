"""N216 · 人类活动对群落同质化的效应
独立示例 · A 风格接近。使用模拟数据，仅用于看画法。
Reference: https://www.nature.com/articles/s41586-025-08752-2/figures/2

python N216.py --write-example demo.json
python N216.py --data demo.json --out result --format svg pdf png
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
ID = 'N216'
SEED = 216
PALETTE = ['#525252', '#14ad63', '#fa850b', '#de0c3c', '#6141bb']
SIZE = (10.72, 5.68)
PANELS = [
    ('a', 'groupForest', (0.189, 0.08, 0.264, 0.812)),
    ('b', 'groupForest', (0.706, 0.08, 0.252, 0.812)),
]
MARKS = [[0.012, 0.99], [0.505, 0.99]]
DESIGN = {'font': 7.3}


def color(i):
    return PALETTE[i % len(PALETTE)]


def blend(a, b=PAPER, t=.5):
    return (1 - t) * np.array(colors.to_rgb(a)) + t * np.array(colors.to_rgb(b))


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


def sample_effects(rng):
    doc = {}
    groups = ['Overall', 'Biome', 'Pressure', 'Organism', 'Scale']
    labels = [['All samples'], ['Forest', 'Marine', 'Freshwater'], ['Climate', 'Resources', 'Land', 'Invasion', 'Air'], ['Reptiles', 'Mammals', 'Fish', 'Plants', 'Birds', 'Microbes', 'Fungi', 'Other'], ['Local', 'Regional', 'Fine', 'Area', 'Global']]
    for j, key in enumerate('ab' if ID == 'N216' else 'a'):
        names = []
        cats = []
        values = []
        n = 1139 if ID == 'N217' else 3667
        index = [rng.choice(len(row), n, p=rng.dirichlet(np.full(len(row), 3.4))) for row in labels]
        y = rng.normal([-0.156, 0.32][j], 0.842, n)
        for r, g in enumerate(index):
            y += rng.normal(0, 0.081 if r != 3 else 0.173, len(labels[r]))[g]
        for r, row in enumerate(labels):
            splits = [y[index[r] == i] for i in range(len(row))]
            for k in np.argsort([-v.mean() for v in splits]):
                names.append(row[k])
                cats.append(r)
                values.append(splits[k])
        title = 'Change in diversity' if ID == 'N217' else ['Homogeneity', 'Shift'][j]
        doc[key] = dict(samples=values, categories=names, groups=groups, group=cats, title=title, baseline=0, critical=[1.96, 2.576])
    return doc


def draw_groupForest(ax,d,i):
    samples=d.get("estimates",d.get("samples",[]));labels=d["categories"];g=np.asarray(d["group"])
    if len(labels)!=len(samples) or len(g)!=len(labels) or not np.isin(g,np.arange(len(d["groups"]))).all():
        raise ValueError("类别、分组序号和样本必须逐行对应")
    widths=vector(d["critical"])
    if len(widths)!=2 or not 0<widths[0]<=widths[1]:raise ValueError("内外临界值设置有误")
    rows=np.arange(len(samples))+.705*np.r_[0,np.cumsum(np.diff(g)!=0)]
    counts=[v["n"] if isinstance(v,dict) else len(v) for v in samples]
    nmax=max(counts)
    for j,v in enumerate(samples):
        n=counts[j]
        if isinstance(v,dict):
            lo2,lo,m,hi,hi2=vector(v["limits"],"嵌套区间",5)
            if not(lo2<=lo<=m<=hi<=hi2 and n>0):raise ValueError("区间顺序须为外下限、内下限、估计、内上限、外上限")
        else:
            s=vector(v,"分组样本",2)
            m=np.mean(s);se=np.std(s,ddof=1)/np.sqrt(n)
            lo2,lo=m-se*widths[1],m-se*widths[0]
            hi,hi2=m+se*widths[0],m+se*widths[1]
        tint=color(g[j]);tint=blend(tint,PAPER,.09*(j%4))
        ax.plot([lo2,hi2],[rows[j]]*2,c=tint,lw=.78)
        ax.plot([lo,hi],[rows[j]]*2,c=tint,lw=2.54,alpha=.63)
        ax.scatter(m,rows[j],s=14+132*np.sqrt(n/nmax),fc=tint,ec="white",lw=.75,zorder=4)
    ax.set_yticks(rows,[f"{s} ({n:,})" for s,n in zip(labels,counts)])
    ax.axvline(d["baseline"],c="#303030",lw=.62,ls=(0,(4,3)),zorder=0)
    ax.set_ylim(rows[-1]+.77,-.83)
    ax.spines['top'].set_visible(True);ax.spines['bottom'].set_visible(False)
    ax.spines[:].set_color("#8d8d8d")
    ax.xaxis.tick_top();ax.xaxis.set_major_locator(MaxNLocator(4))
    ax.tick_params(labelsize=8.1,pad=2,length=1.6)
    ax.set_title(d['title'],fontsize=8.7,pad=5.3)
    for j,text in enumerate(d["groups"]):
        selected=rows[g==j]
        if len(selected)>1:
            ax.text(1.061,np.mean(selected),text,ha="center",va="center",rotation=90,fontsize=7.2,
                    transform=ax.get_yaxis_transform())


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
    'groupForest': draw_groupForest,
}
EXAMPLE = sample_effects
make_example = page_sample
render = page_render


if __name__ == "__main__":
    main()
