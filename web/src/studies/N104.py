"""N104 · 充电需求日内剖面小多图
独立示例 · A 风格接近。使用模拟数据，仅用于看画法。
Reference: https://www.nature.com/articles/s41560-022-01105-7/figures/2

python N104.py --write-example demo.json
python N104.py --data demo.json --out result --format svg pdf png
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
ID = 'N104'
SEED = 104
PALETTE = ['#dfc27d', '#f6e8c3', '#80cdc1', '#299689', '#015749']
SIZE = (11.04, 7.66)
PANELS = [
    ('a', 'patternLoad', (0.066, 0.096, 0.918, 0.855)),
]
MARKS = [[]]
DESIGN = {'font': 7.95}


def color(i):
    return PALETTE[i % len(PALETTE)]


def blend(a, b=PAPER, t=.5):
    return (1 - t) * np.array(colors.to_rgb(a)) + t * np.array(colors.to_rgb(b))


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


def sample_charging(rng):
    x = np.linspace(0, 24, 289)

    def kernel(cx, s):
        return np.exp(-(((x - cx + 12) % 24 - 12) / s) ** 2)
    scenarios = []
    for j in range(14):
        peak = 0
        load = np.stack([16.42 * kernel(21 + peak, 4.58), 6 * kernel(19 + peak, 5.03), 4 * kernel(9 + peak, 2.28), 6.8 * kernel(10 + peak, 3.45), 7.72 * kernel(11 + peak, 4.21)])
        factors = [[1, 1, 0.77, 0, 0], [0.72, 0.77, 0.15, 0, 0], [0.07, 0.06, 1, 1.51, 0.28], [0.28, 0.52, 0.16, 0.077, 0.26], [0.14, 0.56, 0.53, 0.64, 0.47], [0.11, 0.15, 1.42, 1.89, 1.39], [0.25, 0.21, 0.15, 0.094, 0.07], [0.236, 0.084, 1.57, 2.0, 1.02], [0.261, 0.25, 0.09, 0.093, 0.13], [0.9, 1, 0.58, 0.06, 0.11], [0.41, 0.76, 0.9, 1.46, 0.24], [0.36, 0.44, 0.24, 0.62, 0.93], [0.12, 0.73, 0.88, 1.36, 1.53], [0.26, 0.51, 0.72, 0.82, 0.77]][j]
        scenarios.append(load * np.asarray(factors)[:, None] + 0.45 * rng.uniform(0, 0.28, (5, len(x))))
    return dict(a=dict(x=x, scenarios=scenarios, names=['Home L2', 'Shared L2', 'Workplace', 'Public L2', 'Fast charge'], hatches=['//', '///', '\\\\', 'x', '.'], xlabel='Hour of day', ylabel='Load (GW)'))


def draw_patternLoad(ax,d,i):
    schematic(ax)
    x=vector(d["x"]);s=np.array(d["scenarios"])
    if s.shape!=(14,len(d["names"]),len(x)) or (s<0).any() or np.any(np.diff(x)<=0):raise ValueError("十四个日内场景按组别和时刻给出非负负荷")
    top=np.ceil(s.sum(1).max()/5)*5
    for j,curves in enumerate(s):
        row=0 if j<5 else 1 if j<9 else 2;col=j-[0,5,9][row]
        left=.205*col;bottom=.703-.348*row
        q=ax.inset_axes([left,bottom,.189,.285])
        base=np.zeros_like(x)
        for k,z in enumerate(curves):
            q.fill_between(x,base,base+z,facecolor=color(k),edgecolor=blend(color(k),INK,.45),lw=.591,
                    hatch=d["hatches"][k],label=d["names"][k])
            base=base+z
        q.plot(x,base,lw=1.2,c="#143831")
        q.spines[:].set_linewidth(.55)
        q.set_xlim(x[0],x[-1]);q.set_ylim(0,top)
        q.set_xticks([4,8,12,16,20]);q.yaxis.set_major_locator(MaxNLocator(6))
        q.tick_params(labelleft=col==0,labelsize=7.19,pad=1.7,length=1.71)
        if not col:q.set_ylabel(d["ylabel"],fontsize=8.47,labelpad=1.21)
        if row!=1:q.set_xlabel(d["xlabel"],fontsize=7.75,labelpad=1.71)
        if j in [0,2,4,5,7,9,10,11,12,13]:q.text(.0,1.05,chr(97+[0,2,4,5,7,9,10,11,12,13].index(j)),
                transform=q.transAxes,fontsize=10.38,weight="bold")
        if j==8:q.legend(loc="center left",bbox_to_anchor=(1.12,.51),fontsize=7.86,handlelength=2.26)


DRAW = {
    'patternLoad': draw_patternLoad,
}
EXAMPLE = sample_charging
make_example = page_sample
render = page_render


if __name__ == "__main__":
    main()
