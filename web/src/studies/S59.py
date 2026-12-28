"""S59 · 竞技项目中运气与竞争深度的后验
独立示例 · B 部分接近。使用模拟数据，仅用于看画法。
Reference: https://pmc.ncbi.nlm.nih.gov/articles/PMC11540035/figure/F2/

python S59.py --write-example demo.json
python S59.py --data demo.json --out result --format svg pdf png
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
ID = 'S59'
SEED = 1059
PALETTE = ['#1c73ab', '#4c982f', '#b73037', '#02834e', '#ce4532', '#f3950b', '#913489', '#1b1b1b']
SIZE = (10.0, 4.22)
PANELS = [
    ('a', 'posterior', (0.077, 0.214, 0.577, 0.705)),
    ('b', 'rates', (0.741, 0.214, 0.241, 0.705)),
]
MARKS = [[0.011, 0.99], [0.659, 0.99]]
DESIGN = {'font': 8.4}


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


def sample_mixtures(rng):
    groups = []
    labels = ['Mice', 'Dogs', 'Chess', 'Tennis', 'Football', 'Soccer', 'Video', 'League']
    curves = []
    for j, name in enumerate(labels):
        a = [3.4, 2.71, 2.16, 1.02, 1.38, 1.75, 0.72, 0.83][j]
        b = [0.246, 0.128, 0.037, 0.076, 0.047, 0.018, 0.148, 0.067][j]
        v = rng.normal(0, 1, 840)
        x = np.exp(a + (0.49 if j == 0 else 0.091 * (j % 4 + 1)) * v + rng.normal(0, 0.084, len(v)))
        y = np.clip(b + 0.021 * v + rng.normal(0, 0.009, len(v)), 0, 0.36)
        groups.append(dict(x=x, y=y, name=name))
        xx = np.linspace(-2, 2, 101)
        curves.append(dict(x=xx, y=np.mean(1 / (1 + np.exp(-x[:, None] * xx[None, :])) * (1 - y[:, None]) + y[:, None] / 2, axis=0), name=name))
    return dict(a=dict(series=groups, xlabel='Depth of competition', ylabel='Chance share'), b=dict(series=curves, xlabel='Score gap', ylabel='Success probability'))


def draw_posterior(ax,d,i):
    from matplotlib.ticker import ScalarFormatter
    ax.spines[:].set_visible(True)
    ax.set_xscale("log")
    ax.xaxis.set_major_formatter(ScalarFormatter())
    from matplotlib.ticker import FixedLocator
    ax.xaxis.set_major_locator(FixedLocator([.5,1,2,3,5,7,10,20,40,80]))
    allpts=[]
    for j,s in enumerate(d["series"]):
        x,y=paired(s)
        if np.min(x)<=0 or np.min(y)<0:raise ValueError("深度应为正，概率应非负")
        c=color(j)
        ax.scatter(x,y,s=33,c=c,alpha=.068,lw=0)
        a,b=np.median(x),np.median(y)
        ax.scatter([a],[b],s=28,fc=c,marker="P",ec=INK,zorder=4,lw=.74)
        allpts.append((s['name'],a,b,c))
    ax.margins(x=.047,y=.072)
    for j,(label,x,y,c) in enumerate(allpts):
        p=d.get("tag_at",{}).get(label)
        if not p:
            p=[.807,.719,.611,.228,.34,.484,.068,.143][j%8], [.612,.671,.38,.555,.348,.217,.801,.483][j%8]
        ax.annotate(label,(x,y),xytext=p,textcoords='axes fraction',ha="center",fontsize=7.7,color=c,
                    arrowprops=dict(arrowstyle="-",lw=.83,color=INK,shrinkB=3))
    axis_names(ax,d,9)


def draw_rates(ax,d,i):
    ax.spines[:].set_visible(True)
    for j,s in enumerate(d["series"]):
        x,y=paired(s)
        if y.min()<0 or y.max()>1:raise ValueError('概率需落在 0 与 1 之间')
        ax.plot(x,y,c=color(j),lw=1.58,label=s['name'])
    ax.axhline(.5,color='#666',ls='--',lw=.62)
    ax.axvline(0,color='#666',ls='--',lw=.62)
    ax.set_ylim(-.019,1.032)
    ax.legend(loc='upper left',fontsize=6.4,labelspacing=.16,handlelength=1.15,handletextpad=.38)
    axis_names(ax,d,9)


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


def axis_names(ax,d,fs=8.3):
    if d.get('xlabel'):ax.set_xlabel(d['xlabel'],fontsize=fs,labelpad=2.7)
    if d.get('ylabel'):ax.set_ylabel(d['ylabel'],fontsize=fs,labelpad=2.7)
    if d.get('title'):ax.set_title(d['title'],fontsize=d.get('title_size',fs),pad=d.get('pad',4),weight=d.get('weight','normal'))
    if 'xlim' in d:ax.set_xlim(*d['xlim'])
    if 'ylim' in d:ax.set_ylim(*d['ylim'])


DRAW = {
    'posterior': draw_posterior,
    'rates': draw_rates,
}
EXAMPLE = sample_mixtures
make_example = page_sample
render = page_render


if __name__ == "__main__":
    main()
