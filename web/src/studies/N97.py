"""N97 · 相对环境阈值的极坐标分组柱
独立示例 · A 风格接近。使用模拟数据，仅用于看画法。
Reference: https://www.nature.com/articles/s41893-022-01054-9/figures/2

python N97.py --write-example demo.json
python N97.py --data demo.json --out result --format svg pdf png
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
ID = 'N97'
SEED = 97
PALETTE = ['#636363', '#f6a800', '#0097a2', '#eb2020']
SIZE = (7.89, 7.83)
PANELS = [
    ('a', 'logRays', (0.027, 0.043, 0.946, 0.898)),
]
MARKS = [[]]
DESIGN = {'font': 9.93}


def color(i):
    return PALETTE[i % len(PALETTE)]


def names(n, stem=""):
    return [stem + (chr(65 + i) if i < 26 else str(i + 1)) for i in range(n)]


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


def radial_frame(ax,x=1.45,y=None):
    ax.set_aspect("equal")
    ax.set_xlim(-x,x);ax.set_ylim(-(y or x),y or x);ax.set_axis_off()


def orbit(degree,radius):
    t=np.deg2rad(degree)
    return np.cos(t)*radius,np.sin(t)*radius


def circular_note(ax,angle,r,text,fs,c=INK,bold=False):
    x,y=orbit(angle,r)
    ax.text(x,y,text,rotation=angle%180-90,rotation_mode="anchor",va="center",ha="center",
            fontsize=fs,color=c,weight="bold" if bold else "normal")


def sample_lograys(rng):
    labels = ['Climate change', 'Ocean acidification', 'Biosphere\nintegrity', 'Nitrogen', 'Phosphorus', 'Freshwater', 'Land use', 'Air quality', 'Aerosols']
    a = np.array([[50, 1.6, 1.1], [19, 3.6, 1.26], [4.7, 8.9, 1.53], [3.6, 6.43, 3.5], [2.73, 0.89, 0.71], [0.72, 1.48, 0.869], [0.748, 0.966, 1.02], [0.121, 0.146, 0.22], [0.034, 0.097, 0.16]])
    return dict(a=dict(categories=labels, groups=[dict(name=n, values=a[:, j]) for j, n in enumerate(['Baseline', 'Optimized', 'Balanced'])], limits=[0.01, 100], target=1, unit='Reference'))


def draw_logRays(ax,d,i):
    radial_frame(ax,1.233)
    lo,hi=d["limits"]
    if not 0<lo<d["target"]<hi:raise ValueError("对数轴与参考值必须为正数，参考值要在界限内")
    def radius(v):
        if v<lo or v>hi:raise ValueError("超出显示范围，请调整对数刻度")
        return np.log(v/lo)/np.log(hi/lo)
    n=len(d["categories"]);s=360/n
    ax.add_patch(patches.Wedge((0,0),1.22,0,360,width=.218,fc="#f1f1f1",ec="none"))
    for j,name in enumerate(d["categories"]):
        start=90-j*s
        circular_note(ax,start-s/2,1.115,name,10.54)
        ax.plot([0,orbit(start,1)[0]],[0,orbit(start,1)[1]],c=INK,lw=1.42)
        for k,v in enumerate(d["groups"]):
            if len(v["values"])!=n:raise ValueError("方案的指标数不一致")
            w=.692*s/len(d["groups"]);p=start-w*k
            ax.add_patch(patches.Wedge((0,0),radius(v["values"][j]),p-w,p,ec=PAPER,fc=color(k),lw=.51))
    for t in np.arange(np.ceil(np.log10(lo)),np.floor(np.log10(hi))+1):
        v=10**t;r=radius(v)
        if r<.001:continue
        ax.add_patch(patches.Circle((0,0),r,ec=INK,fc="none",lw=.74,zorder=2))
        ax.text(-.014,r-.043,f"{v:g}",ha="right",va="center",fontsize=8.84)
    ax.add_patch(patches.Circle((0,0),radius(d["target"]),ec=color(3),ls=(0,(4,2)),fc="none",lw=2.03,zorder=4))
    items=[Line2D([],[],color=color(k),lw=5,label=s["name"]) for k,s in enumerate(d["groups"])]
    items.append(Line2D([],[],c=color(3),lw=1.72,ls="--",label=d["unit"]))
    ax.legend(handles=items,loc="lower center",bbox_to_anchor=(.5,.987),ncols=4,fontsize=9.47,handlelength=1.6,columnspacing=1.36)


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


DRAW = {
    'logRays': draw_logRays,
}
EXAMPLE = sample_lograys
make_example = page_sample
render = page_render


if __name__ == "__main__":
    main()
