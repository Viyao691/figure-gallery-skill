"""N132 · 集合预报的校准与技巧评分
独立示例 · A 风格接近。使用模拟数据，仅用于看画法。
Reference: https://www.nature.com/articles/s41586-026-10953-2/figures/3

python N132.py --write-example demo.json
python N132.py --data demo.json --out result --format svg pdf png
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
ID = 'N132'
SEED = 132
PALETTE = ['#0072b2', '#009e73', '#e69f00', '#b93f3a', '#c997ba', '#58934c', '#4938a5', '#88881c']
SIZE = (10.9, 6.59)
PANELS = [
    ('a', 'skillPanels', (0.068, 0.152, 0.916, 0.803)),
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


def sample_reliabilitySuite(rng):
    n = 44
    x = np.linspace(0.144, 5, n)
    panels = []
    for j in range(4):
        series = []
        for k in range(3):
            if not j:
                v = x ** 1.23 * (38 + k * 6.39)
            elif j == 1:
                v = 4 + np.minimum((24 + 13 * k) * x / 5, 15) * (0.92 + 0.051 * k)
            elif j == 2:
                v = 1 + (0.049 * k - 0.082) * np.sin(2 * x) - 0.12 * (k == 1)
            else:
                v = 0.816 + 0.31 * (k == 0) - 0.47 * k - 0.122 * np.sin(0.69 * x) + 0.53 * np.exp(-x * 5)
            series.append(v + rng.normal(0, 0.019 * np.max(v), n))
        panels.append(dict(values=series, label=['Position error', 'Intensity error', 'Spread / skill', 'Spread / skill'][j]))
    p = rng.uniform(0.03, 0.99, 617)
    return dict(a=dict(charts=panels, x=x, counts=rng.integers(30, 124, n), prediction=p, event=rng.binomial(1, p ** 1.3), recall=rng.uniform(0.07, 0.96, 32), precision=rng.uniform(0.43, 0.98, 32), group=rng.integers(0, 8, 32), key=['WN-C', 'Gen', 'ENS', 'HRES', 'HAFS', 'HMON', 'HWRF', 'REF']))


def draw_skillPanels(ax,d,i):
    schematic(ax)
    x=vector(d["x"]);n=len(x)
    for j,track in enumerate(d["charts"]):
        left=.382*(j%2);bottom=.59-.549*(j//2)
        q=subpanel(ax,[left,bottom,.309,.398],6.91)
        for k,v in enumerate(track["values"]):
            q.plot(x,v,c=color(k),lw=1.11,label=d["key"][k])
        if j>=2:
            q.axhline(1,c=INK,ls=":",lw=.68)
            q.set_ylim(0,1.44)
        ids=np.linspace(0,n-1,7,dtype=int)
        q.set_xticks(x[ids],[f"{a:.1f}  ({b})" for a,b in zip(x[ids],np.asarray(d["counts"])[ids])],rotation=34,ha="right",fontsize=6.37)
        q.set_xlabel("Lead time (days) and sample count",fontsize=7.13,labelpad=1.97)
        q.set_ylabel(track["label"],fontsize=7.93,labelpad=1.98)
        q.text(-.164,1.018,"abde"[j],transform=q.transAxes,weight="bold",fontsize=10.67)
    q=subpanel(ax,[.782,.59,.206,.398],6.85)
    u,v=np.meshgrid(np.linspace(.001,1,77),np.linspace(.001,1,65))
    z=2*u*v/(u+v)
    q.contourf(u,v,z,levels=np.linspace(0,1,11),cmap="BuPu")
    q.contour(u,v,z,levels=np.arange(.1,1,.1),colors="#777",linewidths=.36)
    q.scatter(d["precision"],d["recall"],s=11,c=[color(k) for k in d["group"]],ec=PAPER,lw=.34)
    q.set_xlabel("Precision",fontsize=7.78);q.set_ylabel("Recall",fontsize=7.78,labelpad=1.61)
    q.text(-.24,1.018,"c",transform=q.transAxes,weight="bold",fontsize=10.68)
    a=subpanel(ax,[.782,.041,.206,.398],6.86)
    p=vector(d["prediction"]);e=vector(d["event"])
    if not np.all(np.isin(e,[0,1])) or min(p)<0 or max(p)>1 or len(e)!=len(p):raise ValueError("预测概率与二元事件须配对")
    ids=np.minimum(np.floor(p*10).astype(int),9)
    pts=np.array([(p[ids==t].mean(),e[ids==t].mean()) for t in np.unique(ids)])
    a.plot([0,1],[0,1],c=INK,lw=.824);a.plot(*pts.T,c=color(0),lw=1.22)
    a.set_xlim(0,1);a.set_ylim(0,1)
    a.set_xlabel("Forecast probability",fontsize=7.69);a.set_ylabel("Observed frequency",fontsize=7.6,labelpad=1.6)
    a.text(-.246,1.013,"f",transform=a.transAxes,fontsize=10.61,weight="bold")
    ax.legend([Line2D([],[],c=color(j),lw=1.3 if j<3 else 0,marker='o',ms=3.15) for j in range(len(d["key"]))],d["key"],
           loc="upper center",bbox_to_anchor=(.52,-.074),fontsize=7.7,ncols=len(d["key"]),handlelength=1.19,columnspacing=1.13)


DRAW = {
    'skillPanels': draw_skillPanels,
}
EXAMPLE = sample_reliabilitySuite
make_example = page_sample
render = page_render


if __name__ == "__main__":
    main()
