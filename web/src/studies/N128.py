"""N128 · 延误来源的正负分层时间图
独立示例 · A 风格接近。使用模拟数据，仅用于看画法。
Reference: https://doi.org/10.1371/journal.pone.0246077.g004

python N128.py --write-example demo.json
python N128.py --data demo.json --out result --format svg pdf png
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
ID = 'N128'
SEED = 128
PALETTE = ['#e59ecd', '#ffc0aa', '#b0d8ff', '#acacac', '#ffdfa6', '#a5cea1', '#e2e2e2']
SIZE = (10.65, 5.45)
PANELS = [
    ('a', 'balanceDay', (0.067, 0.131, 0.862, 0.839)),
]
MARKS = [[]]
DESIGN = {'font': 9.36}


def color(i):
    return PALETTE[i % len(PALETTE)]


def blend(a, b=PAPER, t=.5):
    return (1 - t) * np.array(colors.to_rgb(a)) + t * np.array(colors.to_rgb(b))


def scale(diverging=False, dark=False):
    stops = [INK, color(1), color(0), "#ffd677", PAPER] if dark else (
        [color(0), "#f6f7f6", color(1)] if diverging else ["#f6f8f9", blend(color(0)), color(0), blend(color(0), INK, .65)])
    return colors.LinearSegmentedColormap.from_list("local", stops)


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


def sample_delays(rng):
    n = 218
    t = np.linspace(4, 24, n)

    def wave(mu, w):
        return np.exp(-((t - mu) / w) ** 2)
    a = rng.uniform(0.25, 0.98, n)
    traces = [0.046 * a, 0.072 * (1 + 0.57 * np.sin(t * 3.6)) * a, 0.066 + (0.15 + wave(18, 1.56) * 0.555 + wave(22, 1.312) * 0.422) * a, 0.44 * wave(6, 0.86) + 0.19 * wave(12, 2.35), -0.23 * (1 - a + wave(21, 3)), -0.29 * (a * (1 + wave(18, 1.32))), -0.155 * rng.random(n)]
    return dict(a=dict(time=t, bands=traces, names=['Initial effect', 'Knock-on', 'Other losses', 'Residual +', 'Rerouting', 'Rescheduling', 'Residual −'], edges=[4, 9, 14, 19, 24], classes=['I', 'II', 'III', 'IV'], ylabel='Duration change (h)', xlabel='Hour of day'))


def balance_layers(v):
    bottom=np.zeros(v.shape[1]);negative=bottom.copy();out=[]
    for row in v:
        base=np.where(row>=0,bottom,negative)
        out.append((base,base+row))
        bottom+=np.maximum(row,0);negative+=np.minimum(row,0)
    return out,bottom,negative


def draw_balanceDay(ax,d,i):
    schematic(ax);t=vector(d["time"]);v=np.asarray(d["bands"])
    if v.shape!=(len(d['names']),len(t)) or np.any(np.diff(t)<=0):
        raise ValueError("时间须严格递增，分量与时间点一一对应")
    q=ax.inset_axes([0,.036,.717,.961]);q.set_xlim(*[t[0],t[-1]])
    layers,top,low=balance_layers(v)
    for k,(a,b) in enumerate(layers):
        q.fill_between(t,a,b,fc=color(k),ec=blend(color(k),INK,.29),lw=.458,label=d["names"][k])
    lim=max(np.max(top),-np.min(low))*1.042
    q.set_ylim(-lim,lim);q.axhline(0,c=INK,lw=.821)
    q.set_xlabel(d["xlabel"],fontsize=9.01,labelpad=3.26)
    q.set_ylabel(d["ylabel"],fontsize=9.05,labelpad=2.03)
    q.tick_params(labelsize=7.61)
    q.legend(ncols=2,fontsize=6.81,loc="lower left",framealpha=.9,frameon=True,handlelength=1.65,labelspacing=.28)
    q.text(.021,.938,"(a)",transform=q.transAxes,fontsize=9.83,weight="bold",bbox=dict(fc=PAPER,ec="none",alpha=.7,pad=.88))
    r=ax.inset_axes([.744,.036,.256,.961]);r.yaxis.tick_right();r.yaxis.set_label_position("right")
    edges=vector(d["edges"])
    if len(edges)!=len(d["classes"])+1 or edges[0]<t.min() or edges[-1]>t.max() or np.any(np.diff(edges)<=0):
        raise ValueError("逐时分段必须在数据范围内，且连续递增")
    shares=[]
    for a,b in zip(edges[:-1],edges[1:]):
        x=np.r_[a,t[(t>a)&(t<b)],b]
        amount=np.array([np.trapezoid(np.interp(x,t,vv),x) for vv in v])
        scale=max(np.maximum(amount,0).sum(),-np.minimum(amount,0).sum(),1e-12)
        shares.append(amount*100/scale)
    layers,_,_=balance_layers(np.array(shares).T);x=np.arange(len(shares))
    for k,(a,b) in enumerate(layers):
        r.bar(x,b-a,bottom=a,width=1,fc=color(k),ec="#686866",lw=.28)
        if k==4:
            for j,u in enumerate(b-a):
                r.text(j,a[j]+u*.57,f"{abs(u):.0f}%",ha="center",fontsize=7.21,weight="bold")
    r.axhline(0,lw=.79,c=INK);r.set_xlim(-.5,len(x)-.5);r.set_ylim(-100,100)
    r.set_xticks(x,d["classes"]);r.tick_params(labelsize=7.32)
    r.set_ylabel("Relative magnitude (%)",fontsize=8.61,labelpad=1.92)
    r.text(.033,.937,"(b)",transform=r.transAxes,fontsize=9.71,weight="bold")


DRAW = {
    'balanceDay': draw_balanceDay,
}
EXAMPLE = sample_delays
make_example = page_sample
render = page_render


if __name__ == "__main__":
    main()
