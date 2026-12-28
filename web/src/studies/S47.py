"""S47 · 职业状态的转移与自循环
独立示例 · A 风格接近。使用模拟数据，仅用于看画法。
Reference: https://pmc.ncbi.nlm.nih.gov/articles/PMC12965289/figure/F4/

python S47.py --write-example demo.json
python S47.py --data demo.json --out result --format svg pdf png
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
ID = 'S47'
SEED = 1047
PALETTE = ['#008400', '#ffdf00', '#a87339']
SIZE = (8.09, 4.78)
PANELS = [
    ('a', 'stateTransition', (0.091, 0.093, 0.814, 0.842)),
]
MARKS = [[]]
DESIGN = {}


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


def sample_stateTransition(rng):
    v = np.array([[1.05, 1, 0.83], [0.6, 1, 1.01], [0.52, 1, 1.46]])
    return dict(a=dict(weights=v, labels=['Growing', 'Stable', 'Declining'], codes=['G', 'S', 'D']))


def draw_stateTransition(ax,d,i):
    schematic(ax)
    p=np.array([[.5,.697],[.183,.183],[.817,.183]])
    v=np.asarray(d["weights"])
    if v.shape!=(3,3) or np.any(v<0):raise ValueError('请提供三个状态之间的非负权重')
    for k,(a,name,code) in enumerate(zip(p,d['labels'],d["codes"],strict=True)):
        ax.scatter(*a,fc=color(k),s=1121,lw=.91,ec=INK,zorder=5)
        ax.text(*a,code,fontsize=12.1,ha="center",va="center",zorder=6)
        dx,dy=[(0,78),(-88,0),(88,0)][k]
        ax.annotate(name,a,xytext=(dx,dy),textcoords="offset points",ha="center",va="center",fontsize=11.12)
    for j in range(3):
        for k in range(3):
            w=v[j,k];c=INK if w>1 or w<.9 else "#9c9c9c"
            line=.69+1.93*min(1,abs(w-1)*2)
            a,b=p[j],p[k]
            if k==j:
                v1=np.array([[0,.153],[-.077,0],[.077,0]])[j];v2=np.array([-.042,0]) if not j else np.array([0,.057])
                q=Shape([a+v1*.428+v2*.44,a+v2*2.35+v1*1.786,a-v2*2.35+v1*1.786,a+v1*.428-v2*.44],[1,4,4,4])
                ax.add_patch(patches.FancyArrowPatch(path=q,arrowstyle="->",mutation_scale=9.86,color=c,lw=line))
                a0=a+v1*.936
            else:
                ax.add_patch(patches.FancyArrowPatch(a,b,arrowstyle='->',color=c,linewidth=line*.681,
                         connectionstyle='arc3,rad=.19',mutation_scale=10.38,shrinkA=19,shrinkB=19))
                disp=ax.transData.transform(b)-ax.transData.transform(a)
                a0=ax.transData.inverted().transform(ax.transData.transform((a+b)/2)+np.array([disp[1],-disp[0]])*.128)
            ax.text(*a0,f"{w:.2f}",ha="center",va="center",fontsize=9.69,bbox=dict(fc=PAPER,ec='none',pad=.73),zorder=4)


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
    'stateTransition': draw_stateTransition,
}
EXAMPLE = sample_stateTransition
make_example = page_sample
render = page_render


if __name__ == "__main__":
    main()
