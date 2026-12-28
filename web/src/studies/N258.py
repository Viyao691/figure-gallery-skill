"""N258 · 电力供给低谷与储能调节
独立示例 · A 风格接近。使用模拟数据，仅用于看画法。
Reference: https://www.nature.com/articles/s41467-026-72681-5/figures/1

python N258.py --write-example demo.json
python N258.py --data demo.json --out result --format svg pdf png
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
ID = 'N258'
SEED = 258
PALETTE = ['#B4CACC', '#C9E442', '#318244', '#F18429']
SIZE = (11.27, 7.55)
PANELS = [
    ('a', 'calendarEvents', (0.082, 0.797, 0.821, 0.128)),
    ('b', 'calendarEvents', (0.082, 0.603, 0.821, 0.129)),
    ('c', 'calendarEvents', (0.082, 0.407, 0.821, 0.131)),
    ('d', 'calendarEvents', (0.082, 0.214, 0.821, 0.124)),
]
MARKS = [[0.02, 0.982], [0.02, 0.791], [0.02, 0.591], [0.02, 0.399]]
DESIGN = {'font': 7.2}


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


def sample_supply(rng):
    doc = {}
    for i, key in enumerate('abcd'):
        t = np.arange(365)
        signal = 0.52 + 0.33 * np.sin((t + (i - 1) * 35) * 0.016) + rng.normal(0, 0.078, len(t))
        load = 2.1 + np.cos(0.022 * t) + rng.normal(0, 0.27, len(t))
        events = rng.gamma(0.86, 0.19, len(t)) * (0.91 + 1.57 * ((t > 145 - 11 * i) & (t < 213 + 3 * i)))
        doc[key] = dict(x=t, trace=signal, demand=load, event=events, level=0.313, window=11, ylabel='Supply', right='Demand', units='Deficit relative to critical level', xlabel='Day')
    return doc


def draw_calendarEvents(ax,d,i):
    from matplotlib.cm import ScalarMappable
    x=vector(d["x"]);v=vector(d["trace"]);z=vector(d["event"]);u=vector(d["demand"])
    span=d["window"]
    if not len(x)==len(v)==len(z)==len(u) or not 0<span<=len(x) or span%2!=1 or d["level"]<=0 or min(np.diff(x))<=0:
        raise ValueError("按递增时间提供一致长度的序列，窗口为正奇数，阈值为正")
    def moving(y):
        return np.convolve(y,np.ones(span),"same")/np.convolve(np.ones_like(y),np.ones(span),"same")
    b=ax.twinx()
    b.spines[["top"]].set_visible(False)
    b.plot(x,moving(u),c="#666666",lw=.66)
    b.set_ylabel(d["right"],fontsize=7.46)
    b.tick_params(labelsize=6.81,pad=1.43,length=2.24)
    ax.plot(x,moving(v),c="#162326",lw=.88)
    for q in [ax,b]:
        q.yaxis.set_major_locator(MaxNLocator(3))
        q.margins(y=.14)
    band=ax.inset_axes([0,1.017,1,.37])
    band.set_xticks([]);band.set_yticks([]);band.set_ylim(-1.76,.06)
    scale=ScalarMappable(colors.Normalize(0,1.5),"RdYlGn_r")
    event=z/d["level"];w=np.r_[np.diff(x),x[-1]-x[-2]]
    band.bar(x,-np.minimum(event,1.76),width=w,color=scale.to_rgba(event),lw=0)
    for q in [ax,b,band]:
        q.set_xlim(x[0]-w[0]*.5,x[-1]+w[-1]*.5)
    for start,end in zip(np.where(np.diff(np.r_[0,event>=1,0])==1)[0],np.where(np.diff(np.r_[0,event>=1,0])==-1)[0]):
        band.axvspan(x[start]-w[start]*.5,x[end-1]+w[end-1]*.5,fc="#b9d4d3",zorder=0,lw=0)
    ax.set_ylabel(d["ylabel"],fontsize=7.6)
    ax.xaxis.set_major_locator(MaxNLocator(12))
    if i<3:ax.tick_params(labelbottom=False)
    else:
        ax.set_xlabel(d["xlabel"],fontsize=7.85)
        cb=inset_bar(ax,scale,[.015,-.91,.553,.076],7)
        cb.set_label(d["units"],fontsize=7.63)
        ax.legend(handles=[Line2D([],[],c=c,label=t) for c,t in zip(["#162326","#666"],["Left axis","Right axis"])],
               bbox_to_anchor=(.795,-.561),loc="upper center",ncols=2,fontsize=7.87)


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


def inset_bar(ax,artist,box,fs=6,orient="horizontal",ticks=None):
    sub=ax.inset_axes(box)
    cb=ax.figure.colorbar(artist,cax=sub,orientation=orient,ticks=ticks)
    sub.tick_params(labelsize=fs,length=2,pad=1.7,width=.52)
    cb.outline.set_linewidth(.48)
    if cb.solids is not None:cb.solids.set_rasterized(False)
    return cb


DRAW = {
    'calendarEvents': draw_calendarEvents,
}
EXAMPLE = sample_supply
make_example = page_sample
render = page_render


if __name__ == "__main__":
    main()
