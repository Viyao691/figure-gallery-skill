"""N253 · 长时储能的参数响应
独立示例 · A 风格接近。使用模拟数据，仅用于看画法。
Reference: https://www.nature.com/articles/s41467-024-53274-6/figures/5

python N253.py --write-example demo.json
python N253.py --data demo.json --out result --format svg pdf png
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
ID = 'N253'
SEED = 253
PALETTE = ['#0f9bff', '#fbc30c', '#e91744', '#60a300', '#965219']
SIZE = (8.81, 8.37)
PANELS = [
    ('a', 'demand', (0.084, 0.601, 0.382, 0.35)),
    ('b', 'demand', (0.584, 0.601, 0.384, 0.35)),
    ('c', 'dispatch', (0.087, 0.118, 0.723, 0.348)),
]
MARKS = [[0.015, 0.994], [0.513, 0.994], [0.014, 0.499]]
DESIGN = {'font': 7.75}


def color(i):
    return PALETTE[i % len(PALETTE)]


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


def fog_grid(ax):
    ax.set_facecolor("#eaeaf1")
    ax.grid(c=PAPER,lw=.87)
    ax.spines[:].set_visible(False)
    ax.tick_params(length=0,pad=3)
    ax.set_axisbelow(True)


def sample_dispatch(rng):
    doc = {}
    for i, k in enumerate('ab'):
        x = np.linspace(0, 100, 12)
        curves = [np.exp(-x / 12) * 0.11, 1.39 * np.exp(-x / 11.95)] if i == 0 else [1 - x * 0.009, 1 - 0.104 * np.sin(x * 0.036), 0.907 + 0.092 * np.exp(-x * 0.08), 0.64 * np.exp(-x * 0.182) + 0.361 * np.exp(-x * 0.012)]
        doc[k] = dict(x=x, series=[dict(y=y, name=f'Case {j + 1}', marker='.', width=1.0) for j, y in enumerate(curves)], xlabel='Capacity (units)', ylabel='Loss' if not i else 'Fraction')
    t = np.linspace(0, 1, 300)
    base = np.maximum(0, 1.6 * np.sin(3.1 * t) ** 2 + 0.327 * np.cos(16 * t) - 0.18 + 0.084 * rng.normal(size=t.size))
    v = np.arange(0, 101, 10)
    y = np.array([base * k * 0.04 * (0.74 + 0.35 * np.cos(6 * t + k * 0.02)) + np.maximum(t - 0.52, 0) * k * 0.072 for k in v])
    doc['c'] = dict(x=t * 364, z=y, capacity=v, series=[dict(y=rng.normal(441, 28, len(t)) + 31 * np.cos(t * 5), color='#676767', ls='--', width=0.64, name='Demand')], xlabel='Day of year', ylabel='Stored energy', right='Demand', scale='Capacity')
    return doc


def draw_demand(ax,d,i):
    fog_grid(ax);draw_series(ax,d,i)
    ax.legend(loc="upper right" if not i else "center left",fontsize=7.51,frameon=True,framealpha=.69)


def draw_dispatch(ax,d,i):
    from matplotlib.cm import ScalarMappable
    fog_grid(ax)
    cap=vector(d["capacity"])
    levels=ScalarMappable(colors.Normalize(*tight_limits(cap,0)),"viridis")
    for c,y in zip(cap,d['z'],strict=True):
        ax.plot(d["x"],y,c=levels.to_rgba(c),lw=1.02)
    b=ax.twinx();b.spines[:].set_visible(False)
    draw_series(b,dict(x=d["x"],series=d["series"]),i)
    b.tick_params(labelsize=7.15,length=0)
    b.set_ylabel(d['right'],fontsize=8.5,labelpad=1.72);b.legend(loc="upper right",fontsize=7.8)
    axis_names(ax,d)
    cb=inset_bar(ax,levels,[1.126,.015,.027,.966],7.1,'vertical')
    cb.set_label(d['scale'],fontsize=8)


def draw_series(ax,d,i):
    for k,s in enumerate(d["series"]):
        x=vector(s.get("x",d.get("x")))
        y=vector(s["y"])
        tone=s.get('color',color(s.get('key',k)))
        if len(x)!=len(y):raise ValueError("横纵坐标数量不同")
        if 'low' in s:
            lo=vector(s["low"]);hi=vector(s["high"])
            if not len(lo)==len(x)==len(hi) or np.any(lo>hi):raise ValueError('区间端点与横坐标不一致')
            ax.fill_between(x,lo,hi,color=tone,alpha=s.get("fill",.214),lw=0,zorder=s.get("z",2)-.5)
        ax.plot(x,y,c=tone,label=s.get('name'),lw=s.get('width',1.16),ls=s.get('ls','-'),marker=s.get('marker'),
                ms=s.get("ms",3.1),mec=s.get('mec',tone),mfc=s.get('mfc',tone),mew=s.get('mew',.48),
                alpha=s.get("alpha",1),zorder=s.get("z",2),drawstyle=s.get("draw","default"))
    ax.margins(x=d.get("padx",.022))
    axis_names(ax,d,d.get("size",8.39))
    if "legend" in d:ax.legend(**d["legend"])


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


def axis_names(ax,d,fs=8.3):
    if d.get('xlabel'):ax.set_xlabel(d['xlabel'],fontsize=fs,labelpad=2.7)
    if d.get('ylabel'):ax.set_ylabel(d['ylabel'],fontsize=fs,labelpad=2.7)
    if d.get('title'):ax.set_title(d['title'],fontsize=d.get('title_size',fs),pad=d.get('pad',4),weight=d.get('weight','normal'))
    if 'xlim' in d:ax.set_xlim(*d['xlim'])
    if 'ylim' in d:ax.set_ylim(*d['ylim'])


def tight_limits(a,pad=.05):
    lo,hi=np.min(a),np.max(a)
    gap=(hi-lo)*pad if hi>lo else max(abs(lo)*pad,1e-3)
    return float(lo-gap),float(hi+gap)


def inset_bar(ax,artist,box,fs=6,orient="horizontal",ticks=None):
    sub=ax.inset_axes(box)
    cb=ax.figure.colorbar(artist,cax=sub,orientation=orient,ticks=ticks)
    sub.tick_params(labelsize=fs,length=2,pad=1.7,width=.52)
    cb.outline.set_linewidth(.48)
    if cb.solids is not None:cb.solids.set_rasterized(False)
    return cb


DRAW = {
    'demand': draw_demand,
    'dispatch': draw_dispatch,
}
EXAMPLE = sample_dispatch
make_example = page_sample
render = page_render


if __name__ == "__main__":
    main()
