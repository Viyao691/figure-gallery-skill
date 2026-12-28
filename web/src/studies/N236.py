"""N236 · 社会与生态指标的双向偏差
独立示例 · A 风格接近。使用模拟数据，仅用于看画法。
Reference: https://www.nature.com/articles/s41586-025-09385-1/figures/2

python N236.py --write-example demo.json
python N236.py --data demo.json --out result --format svg pdf png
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
ID = 'N236'
SEED = 236
PALETTE = ['#8f002e', '#ce0042', '#ffbad1', '#a8d28f', '#227443']
SIZE = (10.46, 6.48)
PANELS = [
    ('a', 'boundaries', (0.069, 0.146, 0.901, 0.736)),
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


def sample_boundaries(rng):
    data = {}
    for key, n in [('top', 9), ('bottom', 12)]:
        sizes = rng.integers(1, 4, n)
        w = [1 / v for v in sizes for k in range(v)]
        y = rng.gamma(1.53, 0.39, sum(sizes))
        data[key] = dict(groups=[f'Group {k + 1}' for k in range(n)], names=[f'Indicator {k + 1}' for k in range(len(w))], widths=w, sizes=sizes, now=y, prior=y * rng.uniform(0.24, 1.84, len(w)))
    return dict(a=data)


def draw_boundaries(ax,d,i):
    schematic(ax)
    ax.add_patch(patches.Rectangle((0,.331),1,.345,fc="#a8d28f",ec="none"))
    for k,name in enumerate(["top","bottom"]):
        p=d[name];sign=1-2*k
        q=ax.inset_axes([0,.621 if not k else .015,1,.374])
        now=vector(p["now"]);prior=vector(p["prior"]);w=vector(p["widths"])
        if min(w)<=0 or min(now)<0 or min(prior)<0 or not len(now)==len(prior)==sum(p["sizes"])==len(w):
            raise ValueError('比率为非负数，指标权重大于零，组内数量与指标一致')
        pos=w.cumsum()-w*.5;mx=max(max(now),max(prior),.01)
        q.set_facecolor("none");q.set_xlim(0,w.sum())
        q.bar(pos,np.maximum(prior,now),width=.964*w,color=np.where(now>=prior,color(1),color(2)),lw=0)
        q.bar(pos,np.minimum(prior,now),width=.964*w,color=color(0),lw=0)
        q.axhline(0,c=color(4),lw=3.06)
        q.set_ylim(-.162*mx,1.054*mx)
        if k:q.invert_yaxis()
        else:q.xaxis.tick_top()
        q.set_xticks(pos,p["names"],rotation=41,ha="left" if not k else "right")
        q.tick_params(labelsize=6.39,pad=1.29,length=0)
        q.yaxis.set_major_locator(MaxNLocator(3))
        q.spines[:].set_visible(False)
        left=0.
        for j,n in enumerate(p["sizes"]):
            right=left+sum(w[sum(p["sizes"][:j]):sum(p["sizes"][:j+1])])
            q.axvline(right,c="white",lw=1.27)
            q.text((left+right)*.5,-mx*.104,p["groups"][j],fontsize=6.53,ha="center",va="center")
            left=right
    ax.legend(handles=[patches.Patch(fc=color(k),label=s) for k,s in enumerate(["Common level","Increase","Decrease"])],
        ncols=3,loc="center",bbox_to_anchor=(.5,.509),fontsize=7.43,columnspacing=3.41)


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
    'boundaries': draw_boundaries,
}
EXAMPLE = sample_boundaries
make_example = page_sample
render = page_render


if __name__ == "__main__":
    main()
