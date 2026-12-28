"""N283 · 气溶胶多组分误差热图
独立示例 · A 风格接近。使用模拟数据，仅用于看画法。
Reference: https://www.nature.com/articles/s41586-026-10234-y/figures/3

python N283.py --write-example demo.json
python N283.py --data demo.json --out result --format svg pdf png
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
ID = 'N283'
SEED = 283
PALETTE = ['#D5E7F1', '#E31A1C', '#78B4D5', '#3885BC']
SIZE = (10.63, 9.51)
PANELS = [
    ('a', 'leadCards', (0.058, 0.08, 0.917, 0.899)),
]
MARKS = [[]]
DESIGN = {'font': 6.86}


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


def sample_scoreCards(rng):
    x = np.arange(0, 121, 3)
    docs = []
    for k in range(2):
        array = []
        for j in range(12):
            base = rng.uniform(0.31, 0.68, len(x)) + 0.561
            pct = rng.normal(9, 2.5, len(x)) * ((1 + k) * 0.616) + np.sin(0.28 * x + j) * 3.1
            if j in [5, 7, 10]:
                pct += rng.normal(0, 12.61, len(x))
            array.append((base, base * (1 - pct * 0.01)))
        docs.append(dict(values=array, labels=names(12, 'Channel '), legend='Improvement (%)' if not k else 'Relative error increase (%)', limits=[-42, 42]))
    lines = {}
    for i in range(5):
        u = x if i < 2 else np.arange(1, 6)
        v = 0.156 + 0.09 * np.sin(0.27 * u) + 0.00086 * u if i < 2 else np.linspace(1.0, 1.0 + i * 0.3, len(u))
        lines[str(i)] = dict(x=u, reference=v + rng.normal(0, 0.026 if i < 2 else 0.203, len(v)), output=v * 0.828 + rng.normal(0, 0.019, len(v)) if i < 2 else 0.86 * np.exp(-u / 7), title=['AOD', 'Fine', 'SOIL', 'Sea salt', 'Carbon'][i])
    return dict(a=dict(x=x, sets=docs, lines=lines, labels=['Forecast A', 'Forecast B']))


def draw_leadCards(ax,d,i):
    schematic(ax);x=vector(d["x"])
    for k,m in enumerate(d["sets"]):
        ax.text(-.052,.992-.369*k,chr(97+k),fontsize=10.5,weight="bold")
        for j,(a,b) in enumerate(m["values"]):
            q=ax.inset_axes([.237*(j%4),.955-.369*k-.094*(j//4),.203,.025])
            if len(a)!=len(x) or len(b)!=len(x) or min(a)<=0:raise ValueError("时效与各列数值不一致，或基准非正")
            v=(1 if not k else -1)*100*(1-vector(b)/vector(a))
            lo,hi=m["limits"]
            art=q.pcolormesh(np.r_[x[0]-.5*(x[1]-x[0]),(x[1:]+x[:-1])/2,x[-1]+.5*(x[-1]-x[-2])],[0,1],v[None,:],cmap="RdBu" if not k else "RdBu_r",vmin=lo,vmax=hi,shading="flat")
            q.set_title(m["labels"][j],fontsize=6.28,pad=1.38)
            q.set_yticks([]);q.set_xticks(np.linspace(min(x),max(x),6));q.tick_params(labelsize=5.82,length=1.29,pad=1.24)
            q.spines[:].set_linewidth(.381)
            q.set_xlabel("Forecast time (h)",fontsize=6.3,labelpad=.83)
        bar=inset_bar(ax,art,[.177,.692-.369*k,.604,.018],6.26,ticks=np.linspace(*m["limits"],7))
        bar.set_label(m['legend'],fontsize=6.9,labelpad=1.8)
    ax.text(-.052,.237,"c",fontsize=10.67,weight="bold")
    for j,s in enumerate(d["lines"].values()):
        q=ax.inset_axes([.195*j,.021,.157,.183])
        for k,key in enumerate(["reference","output"]):
            q.plot(s["x"],s[key],c=["#80b5d5","#e61921"][k],lw=.847,marker="o",ms=2.34,label=d["labels"][k])
        q.tick_params(labelsize=6.08,pad=1.03,length=1.8)
        q.xaxis.set_major_locator(MaxNLocator(4,integer=True))
        q.yaxis.set_major_locator(MaxNLocator(4))
        q.set_title(s["title"],pad=2.65,fontsize=7.61)
        q.set_ylabel("Error",labelpad=1.01,fontsize=6.69)
        q.set_xlabel("Time (h)" if j<2 else "Time (d)",fontsize=6.73,labelpad=1.54)
        q.spines[["top","right"]].set_visible(False)
        if j==2:q.legend(loc="upper center",bbox_to_anchor=(.56,-.254),ncols=2,fontsize=6.78)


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
    'leadCards': draw_leadCards,
}
EXAMPLE = sample_scoreCards
make_example = page_sample
render = page_render


if __name__ == "__main__":
    main()
