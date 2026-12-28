"""N71 · 多策略的生态与经济双目标对照
独立示例 · B 部分接近。使用模拟数据，仅用于看画法。
Reference: https://www.nature.com/articles/s41467-025-64179-3/figures/2

python N71.py --write-example demo.json
python N71.py --data demo.json --out result --format svg pdf png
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
ID = 'N71'
SEED = 71
PALETTE = ['#abdbdc', '#77a1d1', '#9fc457', '#ad8d40', '#86267f', '#f6f4f9']
SIZE = (8.87, 8.93)
PANELS = [
    ('a', 'jointBoxes', (0.021, 0.048, 0.956, 0.941)),
]
MARKS = [[]]
DESIGN = {}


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


def sample_harvest(rng):
    n = 6
    data = []
    for k in range(5):
        scores = []
        for j in range(n):
            if k < 2:
                y = -abs(rng.standard_t(6.11, 109)) * 0.021 * (j + 1) * (2 - k)
            else:
                y = rng.lognormal(-4 + 0.219 * j, 0.756, 107) * [1.37, 0.038, 0.224, 1.06, 0.196, 0.274][j]
            if k == 4:
                y = rng.binomial(1, 0.18 + 0.06 * j, 79)
            scores.append(y)
        data.append(scores)
    return dict(a=dict(names=['Random', 'Productivity', 'Price', 'Similar', 'Balanced', 'Directed'], scores=data, rows=['Ecological indicators', 'Economic indicators'], labels=['Persistence', 'Biomass change', 'Total cost', 'Total revenue', 'Sustained']))


def draw_jointBoxes(ax,d,i):
    schematic(ax)
    ax.add_patch(patches.Rectangle((0,.51),.681,.487,fc="#e9f0d8",ec="none"))
    ax.add_patch(patches.Rectangle((0,0),1,.503,fc="#efe5dd",ec="none"))
    for j,s in enumerate(d["rows"]):
        ax.text(.339+.149*j,.953-.516*j,s,weight="bold",ha="center",fontsize=11)
    for k,group in enumerate(d["scores"]):
        col=k%2 if k<2 else k-2
        left=.089+.329*col;bottom=.561 if k<2 else .051
        q=subpanel(ax,[left,bottom,.212,.301],7.13);q.patch.set_alpha(0)
        ax.text(left-.027,bottom+.335,chr(65+k)+") "+d["labels"][k],fontsize=8.47,weight="bold")
        for j,v in enumerate(group):
            if k==4:
                q.bar(j,np.mean(v),fc=color(j),ec=INK,lw=.68,width=.766)
            else:
                q.boxplot(vector(v),positions=[j],widths=.684,manage_ticks=False,patch_artist=True,
                          boxprops=dict(fc=color(j),lw=.76),whiskerprops=dict(lw=.76),medianprops=dict(c=INK,lw=.91),
                          flierprops=dict(marker='o',ms=4.13,mec=INK,mfc=color(j),mew=.68))
        q.set_xticks([]);q.set_ylabel("Fraction" if k==4 else "Change" if k<2 else "Total",fontsize=8.02,labelpad=2.25)
        q.axhline(0,ls="--",lw=.767,c=INK)
        if k==4:q.set_ylim(0,1.035)
    ax.legend(handles=[patches.Patch(fc=color(j),ec=INK,label=s) for j,s in enumerate(d["names"])],
         title="Scenario",title_fontsize=9.51,loc="center left",bbox_to_anchor=(.705,.752),fontsize=8.61,labelspacing=1.076,handlelength=1.64)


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


def subpanel(ax,box,fs=6.8,frame=False,ticks=4):
    a=ax.inset_axes(box)
    if not frame:a.spines[["top","right"]].set_visible(False)
    a.xaxis.set_major_locator(MaxNLocator(ticks))
    a.yaxis.set_major_locator(MaxNLocator(ticks))
    a.tick_params(length=1.95,width=.55,pad=1.53,labelsize=fs)
    a.spines[:].set_linewidth(.621)
    return a


DRAW = {
    'jointBoxes': draw_jointBoxes,
}
EXAMPLE = sample_harvest
make_example = page_sample
render = page_render


if __name__ == "__main__":
    main()
