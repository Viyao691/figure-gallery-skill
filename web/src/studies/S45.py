"""S45 · 就业前景的跨期分布
独立示例 · A 风格接近。使用模拟数据，仅用于看画法。
Reference: https://pmc.ncbi.nlm.nih.gov/articles/PMC12965289/figure/F1/

python S45.py --write-example demo.json
python S45.py --data demo.json --out result --format svg pdf png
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
ID = 'S45'
SEED = 1045
PALETTE = ['#aa7044', '#28782a', '#f3c600']
SIZE = (9.16, 6.49)
PANELS = [
    ('a', 'rankStrip', (0.119, 0.148, 0.842, 0.726)),
]
MARKS = [[]]
DESIGN = {'font': 9.6}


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


def sample_outliers(rng):
    vals = [np.r_[rng.laplace(7 - j * 0.64, 9, 648), rng.uniform(-61, 79, 14)] for j in range(6)]
    return dict(a=dict(samples=vals, labels=[['Role ' + str(i + 1) for i in range(len(v))] for v in vals], categories=[str(2000 + 4 * j) for j in range(6)], xlabel='Years', ylabel='Projected change (%)', limits=[-4, 6], names=['Declining', 'Growing', 'Stable']))


def draw_rankStrip(ax,d,i):
    from matplotlib import transforms
    ax.set_facecolor("#ebebeb")
    ax.grid(lw=1.11,color=PAPER)
    ax.spines[:].set_visible(False)
    a,b=d["limits"]
    if a>b:raise ValueError("中间区间反向")
    if not len(d['samples'])==len(d['labels'])==len(d['categories']):raise ValueError("逐期数据与标签不匹配")
    rng=np.random.default_rng(93)
    for j,row in enumerate(d["samples"]):
        z=vector(row)
        if len(z)!=len(d['labels'][j]):raise ValueError("标注要与观测逐行对应")
        x=j+rng.uniform(-.349,.349,len(z))
        kinds=np.where(z<a,0,np.where(z>b,1,2))
        ax.scatter(x,z,c=[color(q) for q in kinds],s=15.6,alpha=.539,lw=0)
        order=np.argsort(z,kind="stable")
        callouts=[(order[-1],23),(order[0],-13)]
        if len(z)>2:callouts.append((order[-2],8))
        for idx,dy in callouts:
            c=color(kinds[idx]);top=dy>0
            pos=j
            if top and len(z)>2:
                shift=.173 if x[order[-1]]>x[order[-2]] else -.173
                pos=j+(shift if idx==order[-1] else -shift)
            ax.annotate(d["labels"][j][idx],(x[idx],z[idx]),xytext=(pos,max(z) if top else min(z)),
                        xycoords="data",textcoords=transforms.offset_copy(ax.transData,fig=ax.figure,y=dy,units="points"),
                        ha="center",va="center",color=c,fontsize=7.5,
                        arrowprops=dict(arrowstyle="-",lw=.59,color=c),
                        bbox=dict(boxstyle="round,pad=.25",lw=.54,fc=PAPER,ec=c))
    ax.set_xticks(np.arange(len(d["categories"])),d["categories"])
    ax.margins(.086,.19)
    ax.legend([Line2D([],[],marker="o",ms=6,lw=0,c=color(j)) for j in range(3)],d["names"],ncol=3,
              loc="lower center",bbox_to_anchor=(.5,1.01),fontsize=9.5,handlelength=.8,columnspacing=1.7)
    axis_names(ax,d,10.6)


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
    'rankStrip': draw_rankStrip,
}
EXAMPLE = sample_outliers
make_example = page_sample
render = page_render


if __name__ == "__main__":
    main()
