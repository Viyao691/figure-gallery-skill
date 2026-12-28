"""S18 · 气旋预报的配对误差箱线
独立示例 · A 风格接近。使用模拟数据，仅用于看画法。
Reference: https://pmc.ncbi.nlm.nih.gov/articles/PMC12577690/figure/F4/

python S18.py --write-example demo.json
python S18.py --data demo.json --out result --format svg pdf png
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
ID = 'S18'
SEED = 1018
PALETTE = ['#190de1', '#f9363e']
SIZE = (7.11, 7.62)
PANELS = [
    ('a', 'groupBoxes', (0.091, 0.577, 0.389, 0.377)),
    ('b', 'groupBoxes', (0.577, 0.577, 0.394, 0.377)),
    ('c', 'groupBoxes', (0.091, 0.144, 0.389, 0.373)),
    ('d', 'groupBoxes', (0.577, 0.144, 0.394, 0.373)),
]
MARKS = [[0.012, 0.987], [0.498, 0.987], [0.012, 0.548], [0.498, 0.548]]
DESIGN = {'font': 7.4}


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


def sample_boxGroups(rng):
    doc = {}
    big = ID == 'N72'
    for i, key in enumerate('a' if big else 'abcd'):
        series = []
        n = 9 if big else 6
        for j in range(6 if big else 2):
            runs = []
            for k in range(n):
                if big:
                    x = k / (n - 1)
                    v = rng.normal((-0.744 if j == 2 else -0.21 if j == 4 else -0.082) * x ** 2.38, 0.019 + 0.16 * x ** 2 * (1.1 if j == 2 else 0.44), 87)
                    if j == 1:
                        v *= -0.18
                else:
                    v = rng.normal(0 if i >= 2 else (k + 1) ** 1.57 * (31 - 9 * j), 18 + float(k) ** 1.63 * (14 - 8 * j), 167)
                    if i < 2:
                        v = abs(v)
                runs.append(v)
            label = ['Random', 'Balanced', 'Similar', 'Prices', 'Productive', 'Distant'][j] if big else ['Control', 'Test'][j]
            series.append(dict(samples=runs, name=label))
        doc[key] = dict(series=series, categories=[str(k + 1) for k in range(n)], xlabel='Group level' if big else 'Lead time (h)', ylabel='Relative change' if big else ['Distance', 'Range', 'Bias', 'Shift'][i], hollow=not big, baseline=0 if i >= 2 or big else None, whisker_iqr=1.5, outliers=False)
    return doc


def draw_groupBoxes(ax,d,i):
    n=len(d["categories"]);groups=d["series"];k=len(groups);step=.744/k
    hollow=d.get("hollow",True);handles=[]
    for j,g in enumerate(groups):
        if len(g["samples"])!=n:raise ValueError("分组箱线和刻度长度不一致")
        c=color(j);edge=c if hollow else INK
        fc=colors.to_rgba(c,.094) if hollow else c
        x=np.arange(n)+(j-(k-1)/2)*step
        ax.boxplot([vector(s) for s in g["samples"]],positions=x,widths=step*.71,whis=d['whisker_iqr'],patch_artist=True,
                   showfliers=d["outliers"],manage_ticks=False,boxprops=dict(facecolor=fc,lw=.79,color=edge),
                   whiskerprops=dict(color=edge,lw=.67),capprops=dict(color=edge,lw=.69),medianprops=dict(lw=.87,color=edge))
        handles.append(patches.Patch(fc=fc,ec=edge,lw=.72,label=g['name']))
    ax.set_xticks(np.arange(n),d['categories'])
    ax.set_xlim(-.55,n-.45)
    if d.get("baseline") is not None:ax.axhline(d['baseline'],ls='--',lw=.55,c="#999",zorder=0)
    axis_names(ax,d,8.3 if hollow else 10.4)
    if hollow:
        ax.spines[:].set_visible(True)
        if i==2:ax.legend(handles=handles,ncol=k,loc="upper center",bbox_to_anchor=(1.125,-.211),fontsize=9.3)
    else:
        ax.legend(handles=handles,loc="lower center",bbox_to_anchor=(.5,1.006),fontsize=9,ncol=3,handlelength=1.03)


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
    'groupBoxes': draw_groupBoxes,
}
EXAMPLE = sample_boxGroups
make_example = page_sample
render = page_render


if __name__ == "__main__":
    main()
