"""N141 · 循环计算单元展开图
独立示例 · A 风格接近。使用模拟数据，仅用于看画法。
Reference: https://www.nature.com/articles/s41586-025-09430-z/figures/3

python N141.py --write-example demo.json
python N141.py --data demo.json --out result --format svg pdf png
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
ID = 'N141'
SEED = 141
PALETTE = ['#F38B31', '#6EB859', '#3C7BBC', '#37482F']
SIZE = (11.6, 2.33)
PANELS = [
    ('a', 'unfoldNet', (0.017, 0.109, 0.965, 0.848)),
]
MARKS = [[]]
DESIGN = {'font': 10.44}


def color(i):
    return PALETTE[i % len(PALETTE)]


def small(ax):
    return ax.get_position().width * ax.figure.get_figwidth() < 2.35


def schematic(ax):
    ax.set(xlim=(0, 1), ylim=(0, 1))
    ax.set_axis_off()


def arrow(ax, start, end, c=INK, lw=.85, bend=0, **kwargs):
    ax.add_patch(patches.FancyArrowPatch(start, end, arrowstyle="-|>", mutation_scale=6,
                 connectionstyle=f"arc3,rad={bend}", color=c, lw=lw, **kwargs))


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


def sample_recurrence(rng):
    n = 3
    return dict(a=dict(names=['Input', 'State', 'Output'], weights=rng.uniform(0.6, 1, (n, n)), caption='Recurrent unit', inputs=['x', 's₀', 's′'], footer='Recurrence'))


def draw_unfoldNet(ax,d,i):
    schematic(ax)
    w=np.asarray(d["weights"]);n=len(d["names"])
    if w.shape!=(n,n) or n<2 or n>6:raise ValueError("请输入二至六步的方阵")
    def box(x,y,text):
        ax.add_patch(patches.Rectangle((x-.018,y-.103),.036,.206,fc=PAPER,ec=INK,lw=1.23,zorder=5))
        ax.text(x,y,text,va="center",ha="center",fontsize=10.93,zorder=6)
    def node(x,y):
        ax.plot(x,y,"s",ms=4.99,c=INK)
    def merge(x):
        ax.text(x,.488,"=",fontsize=27,va="center",ha="center")
    def cell(x,y,c,side=.076):
        ax.add_patch(patches.Rectangle((x-side*.096,y-side*.55),side*.192,side*1.1,fc=c,ec=INK,lw=.7,zorder=4))
    x,a,b=d["inputs"]
    for p in [.024,.272,.336,.737,.823,.977]:ax.plot([p,p],[.086,.87],c=INK,lw=1.1)
    for p,t in [(.024,a),(.272,b),(.737,b),(.823,a),(.977,b)]:box(p,.883,t)
    for p in [.024,.336]:box(p,.115,x)
    ax.add_patch(patches.Rectangle((.078,.266),.156,.404,fc="#e8e9ea",ec="none"))
    ax.text(.159,.717,d["caption"],ha="center",fontsize=10.51)
    ax.plot([.024,.272],[.482]*2,lw=1.18,c=INK)
    for q in [.053,.251,.272,.823,.977]:node(q,.482)
    for j in range(n):
        cell(.093+.126*j/(n-1),.482,color(j),.191*3/n)
    merge(.303);merge(.779)
    for j in range(n):
        p=.379+.272*j/(n-1)
        ax.plot([p,p,p+.211/n,p+.211/n],[.271,.682,.682,.271],c=INK,lw=.81)
        for k in range(n):
            f=.158+.884*np.clip(w[j,k],0,1)
            cell(p+.1055/n+.053*(k-(n-1)*.5)/(n-1),.555-.161*k/(n-1),color(k),.122*f*3/n)
        ax.text(p+.1055/n,.793,d["names"][j],ha="center",fontsize=8.34)
        arrow(ax,(p+.1055/n,.116),(p+.1055/n,.335),lw=1.11)
    ax.plot([.379,.737,.737],[.115,.115,.766],lw=1.28,c=INK)
    arrow(ax,(.379,.492),(.341,.492));arrow(ax,(.71,.492),(.737,.492))
    ax.plot([.823,.874,.922,.977,.977,.818],[.482,.482,.482,.482,.113,.113],lw=1.15,c=INK)
    for j in range(n):
        p=.867+.068*j/(n-1);q=.281+.412*j/(n-1)
        ax.add_patch(patches.Polygon([[p-.012,q-.129],[p+.012,q-.021],[p+.012,q+.129],[p-.012,q+.021]],fc=color(j),ec=INK,lw=.8))
    arrow(ax,(.817,.115),(.817,.473))
    ax.text(.904,.005,d["footer"],ha="center",fontsize=10.11)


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


DRAW = {
    'unfoldNet': draw_unfoldNet,
}
EXAMPLE = sample_recurrence
make_example = page_sample
render = page_render


if __name__ == "__main__":
    main()
