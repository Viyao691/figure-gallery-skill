"""N158 · 大气甲烷记录的多尺度对读
独立示例 · A 风格接近。使用模拟数据，仅用于看画法。
Reference: https://www.nature.com/articles/s41586-026-10938-1/figures/1

python N158.py --write-example demo.json
python N158.py --data demo.json --out result --format svg pdf png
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
ID = 'N158'
SEED = 158
PALETTE = ['#2489c6', '#31a348', '#ef7c1c', '#a162c0', '#ed2525']
SIZE = (8.05, 9.28)
PANELS = [
    ('a', 'multiResolution', (0.094, 0.143, 0.883, 0.821)),
]
MARKS = [[]]
DESIGN = {'font': 8.42}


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


def sample_longRecords(rng):
    records = []
    for j in range(5):
        x = np.sort(np.unique(np.r_[rng.integers(0, 1799, 49), rng.integers(1800, 2019, 44)]))
        y = 613 + 34 * j + 0.06 * x + 1300 * np.clip((x - 1771) / 251, 0, 1) ** 2.93 + rng.normal(0, 11, len(x))
        t = x[::2]
        records.append(dict(x=x, y=y, error=rng.uniform(3, 14, len(x)), name=f'Site {j + 1}', secondary=-47 - 0.7 * np.cos(t / 196) - np.clip((t - 1370) / 340, 0, 2) * 1.35 + rng.normal(0, 0.378, len(t)), date=t))
    return dict(a=dict(records=records, window=[0, 1480], labels=['Concentration (ppb)', 'Concentration (ppb)', 'Companion index']))


def draw_multiResolution(ax,d,i):
    schematic(ax)
    for j in range(3):
        q=subpanel(ax,[.013,.746-.365*j,.976,.249],7.89,True);q.grid(True,c="#d8d8d8",lw=.38);q.set_axisbelow(True)
        for k,s in enumerate(d["records"]):
            x,y=paired(s)
            if j==2:
                q.scatter(s["date"],s["secondary"],marker=["o","^","^","o","s"][k%5],s=30,fc=color(k),ec=INK if k==4 else PAPER,lw=.355,label=s["name"])
            else:
                err=vector(s["error"])
                if len(err)!=len(x) or min(err)<0:raise ValueError("不确定度应为逐点非负幅值")
                idx=(x>=d["window"][0])&(x<=d["window"][1]) if not j else np.ones(len(x),bool)
                q.fill_between(x[idx],(y-err)[idx],(y+err)[idx],fc=color(k),alpha=.179,lw=0)
                q.plot(x[idx],y[idx],c=color(k),lw=1.05)
        if not j:q.set_xlim(d["window"])
        else:
            q.set_xlim(min(min(s["x"]) for s in d["records"]),max(max(s["x"]) for s in d["records"]))
        q.set_ylabel(d["labels"][j],fontsize=8.61,labelpad=2.25)
        q.xaxis.set_major_locator(MaxNLocator(14,integer=True));q.tick_params(axis="x",rotation=37,labelsize=7.16)
        q.set_xlabel("Year",fontsize=7.82,labelpad=1.38)
        q.text(-.077,1.021,chr(97+j),transform=q.transAxes,weight="bold",fontsize=10.83)
        if j==2:q.legend(loc="upper center",bbox_to_anchor=(.5,-.365),ncols=5,fontsize=8.53)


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


def subpanel(ax,box,fs=6.8,frame=False,ticks=4):
    a=ax.inset_axes(box)
    if not frame:a.spines[["top","right"]].set_visible(False)
    a.xaxis.set_major_locator(MaxNLocator(ticks))
    a.yaxis.set_major_locator(MaxNLocator(ticks))
    a.tick_params(length=1.95,width=.55,pad=1.53,labelsize=fs)
    a.spines[:].set_linewidth(.621)
    return a


DRAW = {
    'multiResolution': draw_multiResolution,
}
EXAMPLE = sample_longRecords
make_example = page_sample
render = page_render


if __name__ == "__main__":
    main()
