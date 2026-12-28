"""N269 · 三种隧道内场强的截面对比
独立示例 · B 部分接近。使用模拟数据，仅用于看画法。
Reference: https://www.nature.com/articles/s41467-026-71221-5/figures/2

python N269.py --write-example demo.json
python N269.py --data demo.json --out result --format svg pdf png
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
ID = 'N269'
SEED = 269
PALETTE = ['#ff7a1a', '#ef5667', '#5cc166']
SIZE = (9.03, 6.55)
PANELS = [
    ('a', 'sectionField', (0.101, 0.63, 0.301, 0.319)),
    ('b', 'sectionField', (0.61, 0.63, 0.292, 0.321)),
    ('c', 'sectionField', (0.359, 0.129, 0.283, 0.318)),
]
MARKS = [[0.014, 0.992], [0.531, 0.992], [0.301, 0.486]]
DESIGN = {}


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


def sample_tunnels(rng):
    doc = {}
    for i, (key, _, _) in enumerate(PANELS):
        x = np.linspace(-1, 1, 100)
        u, v = np.meshgrid(x, x)
        centres = [(-0.33, -0.56), (0.376, -0.56)] if i == 0 else [(-0.366, -0.51), (0.486, -0.51), (0.486, 0.265)] if i == 1 else [(a, b) for a in (-0.44, 0.44) for b in (-0.08, 0.19, 0.46)]
        z = sum((0.005 / ((u - a) ** 2 + (v - b) ** 2 + 0.0048) for a, b in centres))
        doc[key] = dict(x=x, y=x, field=z, centres=centres, shape='rectangle' if i == 1 else 'circle', name=['AC round tunnel', 'DC square tunnel', 'GIL tunnel'][i], unit='Index', span=f'L = {i + 1} m', levels=[0.08, 0.25, 0.6], sides=['Base', 'Revised'] if i != 2 else [], scaling=1.53)
    return doc


def draw_sectionField(ax,d,i):
    x,y=vector(d["x"]),vector(d["y"])
    rect=d["shape"]=="rectangle";ax.set_axis_off();ax.set_box_aspect(1)
    ax.set_xlim(min(x),max(x));ax.set_ylim(min(y),max(y))
    z=np.asarray(d["field"])
    if z.shape!=(len(y),len(x)):raise ValueError("截面热场与坐标不匹配")
    p=patches.Rectangle((0,0),1,1) if rect else patches.Circle((.5,.5),.493)
    p.set(transform=ax.transAxes,fc="none",ec="#6b6d80",lw=.73,zorder=4);ax.add_patch(p)
    art=ax.pcolormesh(x,y,z,cmap="jet",shading="nearest");art.set_clip_path(p)
    if d.get("sides"):
        left=ax.pcolormesh(x,y,np.ma.masked_where(np.broadcast_to(x>=np.mean(x),z.shape),z*d["scaling"]),cmap="jet",shading="nearest")
        left.set_clip_path(p)
        bar=inset_bar(ax,left,[-.163,.04,.045,.924],6.63,"vertical")
        bar.ax.yaxis.set_ticks_position("left")
        bar.ax.set_title(d["unit"],fontsize=6.86,pad=3)
        ax.plot([.5,.5],[.01,.99],c=PAPER,lw=1.19,transform=ax.transAxes)
        for m,name in enumerate(d["sides"]):
            ax.text(.295+.402*m,.722,name,transform=ax.transAxes,ha="center",fontsize=6.95,color=PAPER,weight="bold")
    contour=ax.contour(x,y,z,levels=d["levels"],linewidths=.33,colors="#ffffff",alpha=.76)
    contour.set_clip_path(p)
    for j,(u,v) in enumerate(d["centres"]):
        ax.scatter(u,v,fc=PAPER,ec=INK,s=6.72,lw=.43).set_clip_path(p)
    ax.text(.5,.111,d.get("span",""),transform=ax.transAxes,color=PAPER,ha="center",fontsize=7.46,weight="bold")
    cb=inset_bar(ax,art,[1.128,.04,.045,.924],6.75,"vertical")
    cb.ax.set_title(d["unit"],fontsize=6.86,pad=3)
    ax.add_patch(patches.Rectangle((-.319,-.211),1.652,.145,transform=ax.transAxes,clip_on=False,fc=color(i),ec="none"))
    ax.text(.5,-.143,d["name"],transform=ax.transAxes,ha="center",va="center",color=PAPER,fontsize=10.36,weight="bold")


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
    'sectionField': draw_sectionField,
}
EXAMPLE = sample_tunnels
make_example = page_sample
render = page_render


if __name__ == "__main__":
    main()
