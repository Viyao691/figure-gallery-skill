"""N247 · 城乡差异与技术组合的交互
独立示例 · A 风格接近。使用模拟数据，仅用于看画法。
Reference: https://www.nature.com/articles/s41560-024-01542-6/figures/4

python N247.py --write-example demo.json
python N247.py --data demo.json --out result --format svg pdf png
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
ID = 'N247'
SEED = 247
PALETTE = ['#FFB9B9', '#64A8D8', '#DAEAF5', '#FF6D6D']
SIZE = (9.07, 8.04)
PANELS = [
    ('a', 'zoneTiles', (0.071, 0.086, 0.87, 0.889)),
]
MARKS = [[]]
DESIGN = {'font': 8.29}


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


def sample_costByZone(rng):
    scores = []
    for k in range(4):
        z = np.array([[-212, -79, 51, 147], [-198, -74, 73, 108], [-243, -102, 35, 18], [-261, -97, -59, -25]])
        if k == 3:
            z[0, :] = [-224, 199, 179, -75]
            z[1, :] = [-202, 221, 219, -53]
        scores.append(z + rng.normal(0, 47, (4, 4)))
    return dict(a=dict(scores=scores, labels=['Village', 'Town', 'City', 'Urban'], rows=['Very high', 'High', 'Medium', 'Low'], titles=['EV deployment', 'HP deployment', 'PV deployment', 'Meters per station'], xlabel='Rurality', limit=410, unit='Estimated change per site', scale='USD / site'))


def draw_zoneTiles(ax,d,i):
    schematic(ax)
    from matplotlib.cm import ScalarMappable
    cm=colors.LinearSegmentedColormap.from_list("zone",["#006bb6","#fdfdfd","#ff4d50"])
    limit=d["limit"]
    norm=colors.Normalize(-limit,limit)
    for j,s in enumerate(d["scores"]):
        q=ax.inset_axes([.074+.457*(j%2),.561-.553*(j//2),.384,.421])
        q.pcolormesh(s,cmap=cm,norm=norm)
        q.set_yticks(np.arange(len(d["rows"]))+.5,d["rows"],rotation=90,va="center")
        q.set_xticks(np.arange(len(d["labels"]))+.5,d["labels"])
        q.set_xlabel(d["xlabel"],fontsize=9.07,labelpad=2.06)
        q.set_ylabel(d["titles"][j],fontsize=9.55,labelpad=3.8)
        q.tick_params(axis="both",length=0,pad=2.93,labelsize=8.05)
        q.spines[:].set_visible(False)
        q.invert_yaxis()
        q.text(-.15 if j%2 else -.258,1.039,chr(97+j),transform=q.transAxes,fontsize=12.94,weight="bold")
    for j,limits in enumerate([[-limit,0],[0,limit]]):
        sub=ax.inset_axes([.953,.537-.317*j,.048,.313])
        s,t=limits
        g=np.arange(101)
        sub.pcolormesh([0,1],g,np.linspace(s,t,100)[:,None],cmap=cm,norm=norm)
        for v in [25,75]:sub.text(.5,v,f"{s+v*(t-s)/100:+.0f}",ha="center",fontsize=7.72)
        sub.invert_yaxis();sub.set_axis_off()
    ax.text(1.031,.514,d["unit"]+"  ("+d["scale"]+")",rotation=270,ha="center",va="center",fontsize=9.56)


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
    'zoneTiles': draw_zoneTiles,
}
EXAMPLE = sample_costByZone
make_example = page_sample
render = page_render


if __name__ == "__main__":
    main()
