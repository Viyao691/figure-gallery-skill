"""S44 · 速度变化分布与显著区域
独立示例 · A 风格接近。使用模拟数据，仅用于看画法。
Reference: https://pmc.ncbi.nlm.nih.gov/articles/PMC13440412/figure/F5/

python S44.py --write-example demo.json
python S44.py --data demo.json --out result --format svg pdf png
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
ID = 'S44'
SEED = 1044
PALETTE = ['#f69653', '#3884b3']
SIZE = (9.64, 6.35)
PANELS = [
    ('a', 'overlapHist', (0.088, 0.606, 0.254, 0.307)),
    ('b', 'overlapHist', (0.38, 0.606, 0.251, 0.307)),
    ('c', 'overlapHist', (0.67, 0.606, 0.251, 0.307)),
    ('d', 'countHeat', (0.088, 0.148, 0.254, 0.289)),
    ('e', 'countHeat', (0.38, 0.148, 0.251, 0.289)),
    ('f', 'countHeat', (0.67, 0.148, 0.251, 0.289)),
]
MARKS = [[0.01, 0.994, 'A'], [], [], [0.01, 0.52, 'B'], [], []]
DESIGN = {'font': 7.7}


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


def sample_binned(rng):
    doc = {}
    for i, key in enumerate('abc'):
        labels = ['Human–robot', 'Human–human']
        series = []
        for j in range(2):
            v = rng.normal(0.13 - 0.089 * j, 0.52 - 0.064 * i, 1720 + j * 880)
            series.append(dict(name=labels[j], values=v))
        doc[key] = dict(series=series, xlabel=['Angular speed', 'Linear acceleration', 'Linear jerk'][i] + ' difference', ylabel='Relative frequency' if i == 0 else '', bins=np.linspace(-1.5, 1.5, 112))
    fields = []
    for i in range(2):
        n = [785, 298][i]
        g = rng.integers(0, 2, n)
        x = np.clip(np.where(g, 0.31 - 0.12 * i, 0.63 + i * 0.07) + rng.normal(0, 0.105, n), 0, 1.49)
        y = np.clip(np.where(g, 50.0, 15.0) + rng.normal(0, 10, n), 0, 120.0)
        fields.append(dict(x=x, y=y, name=labels[i]))
    for i, key in enumerate('def'):
        doc[key] = dict(series=fields, index=i, xlabel='Speed change', ylabel='Angle change' if i == 0 else '', xbins=np.linspace(0, 1.5, 16), ybins=np.linspace(0, 120, 17))
        if i:
            del doc[key]['series']
            doc[key]['series_source'] = 'd'
    return doc


def draw_overlapHist(ax,d,i):
    bins=vector(d["bins"],minimum=2)
    for j,s in enumerate(d["series"]):
        v=vector(s["values"])
        ax.hist(v,bins=bins,weights=np.full(len(v),1/len(v)),color=color(j),alpha=.79,label=s["name"])
        ax.axvline(v.mean(),color=color(j),lw=1.31,ls="--")
        ax.text(.65,.835-.147*j,f"μ = {v.mean():.2f}",transform=ax.transAxes,color=color(j),fontsize=7.8)
    ax.spines[:].set_visible(True)
    if i==0:ax.legend(ncol=2,bbox_to_anchor=(0,1.015),borderaxespad=0,loc="lower left",fontsize=8.4,columnspacing=1.3)
    ax.set_xlim(bins[0],bins[-1])
    axis_names(ax,d,8.7)


def draw_countHeat(ax,d,i):
    tables=[]
    for s in d["series"]:
        x,y=paired(s)
        mat,xe,ye=np.histogram2d(x,y,bins=(d["xbins"],d["ybins"]))
        tables.append(mat.T/len(x))
    if len(tables)!=2:raise ValueError("请提供两组观测")
    tables.append(np.abs(tables[0]-tables[1]))
    k=d['index']
    obj=ax.pcolormesh(xe,ye,tables[k],cmap="hot",vmin=0,vmax=np.max(tables))
    if k==2:inset_bar(ax,obj,[1.022,0,.046,1],6.6,"vertical")
    if k<2:ax.text(.92,.885,f"n = {len(d['series'][k]['x'])}",transform=ax.transAxes,ha="right",c="white",fontsize=7.8)
    ax.set_title(d["series"][k]["name"] if k<2 else "Absolute difference",fontsize=9,pad=9,weight="bold")
    ax.tick_params(labelleft=k==0)
    ax.xaxis.set_major_locator(MaxNLocator(3))
    axis_names(ax,d,8)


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
    if source:=d.get("series_source"):
        d["series"]=spec[source]["series"]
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


def axis_names(ax,d,fs=8.3):
    if d.get('xlabel'):ax.set_xlabel(d['xlabel'],fontsize=fs,labelpad=2.7)
    if d.get('ylabel'):ax.set_ylabel(d['ylabel'],fontsize=fs,labelpad=2.7)
    if d.get('title'):ax.set_title(d['title'],fontsize=d.get('title_size',fs),pad=d.get('pad',4),weight=d.get('weight','normal'))
    if 'xlim' in d:ax.set_xlim(*d['xlim'])
    if 'ylim' in d:ax.set_ylim(*d['ylim'])


def inset_bar(ax,artist,box,fs=6,orient="horizontal",ticks=None):
    sub=ax.inset_axes(box)
    cb=ax.figure.colorbar(artist,cax=sub,orientation=orient,ticks=ticks)
    sub.tick_params(labelsize=fs,length=2,pad=1.7,width=.52)
    cb.outline.set_linewidth(.48)
    if cb.solids is not None:cb.solids.set_rasterized(False)
    return cb


DRAW = {
    'countHeat': draw_countHeat,
    'overlapHist': draw_overlapHist,
}
EXAMPLE = sample_binned
make_example = page_sample
render = page_render


if __name__ == "__main__":
    main()
