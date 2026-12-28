"""N237 · 不同群体的社会生态边界
独立示例 · A 风格接近。使用模拟数据，仅用于看画法。
Reference: https://www.nature.com/articles/s41586-025-09385-1/figures/3

python N237.py --write-example demo.json
python N237.py --data demo.json --out result --format svg pdf png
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
ID = 'N237'
SEED = 237
PALETTE = ['#CC0243', '#227443', '#93C477', '#E789A7']
SIZE = (11.32, 7.36)
PANELS = [
    ('a', 'breachRing', (0.007, 0.096, 0.323, 0.858)),
    ('b', 'breachRing', (0.336, 0.096, 0.323, 0.858)),
    ('c', 'breachRing', (0.665, 0.096, 0.323, 0.858)),
    ('d', 'abbreviations', (0.197, 0.036, 0.628, 0.114)),
]
MARKS = [[0.008, 0.715], [0.336, 0.715], [0.666, 0.715], []]
DESIGN = {'font': 6.24}


def color(i):
    return PALETTE[i % len(PALETTE)]


def blend(a, b=PAPER, t=.5):
    return (1 - t) * np.array(colors.to_rgb(a)) + t * np.array(colors.to_rgb(b))


def small(ax):
    return ax.get_position().width * ax.figure.get_figwidth() < 2.35


def schematic(ax):
    ax.set(xlim=(0, 1), ylim=(0, 1))
    ax.set_axis_off()


def arrow(ax, start, end, c=INK, lw=.85, bend=0, **kwargs):
    ax.add_patch(patches.FancyArrowPatch(start, end, arrowstyle="-|>", mutation_scale=6,
                 connectionstyle=f"arc3,rad={bend}", color=c, lw=lw, **kwargs))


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


def sample_twoDirections(rng):
    inside = 'Water Food Health Education Income Peace Voice Savings Equity Housing Networks Energy'.split()
    outside = ['Climate\nchange', 'Ocean\nacidification', 'Chemical\npollution', 'Nitrogen', 'Phosphorus', 'Water use', 'Land\nchange', 'Habitat\nloss', 'Air\npollution']
    doc = {}
    for i, (key, kind, _) in enumerate(PANELS):
        if kind == 'abbreviations':
            doc[key] = dict(labels=inside)
            continue
        one = ID == 'N235'
        labels = inside if one else [s[:2].upper() for s in inside]
        extent = [0.83, 0, 0.76, 0.72, 0, 0.96, 0.76, 0.821, 0] if one else [[0.01, 0.01, 0.09, 0.45, 0, 0.21, 0.09, 0.07, 0.09], [0.71, 0.05, 0.13, 0.71, 0.15, 0.08, 0.31, 0.03, 0], [2.56, 0.08, 0.31, 0.947, 0.09, 0, 0.21, 0.659, 0.04]][i]
        doc[key] = dict(outer_labels=outside, inner_labels=labels, inside=rng.uniform(0.08, 0.91, len(inside)) * (1 if one else 0.94 - i * 0.316), outside=extent, fade=[0, 2, 7] if one else [], inner_title='Social foundation', outer_title='Ecological ceiling', title='' if one else ['Lower group', 'Middle group', 'Upper group'][i])
    return doc


def ring_envelope(panels):
    x=1.615;y=1.414;t=1.473
    for p in panels:
        step=360/len(p["outside"])
        for j,v in enumerate(p["outside"]):
            u,z=orbit(90-j*step+np.linspace(-step/2,step/2,45),1+v)
            x=max(x,max(abs(u))+.057);y=max(y,max(-z)+.082);t=max(t,max(z)+.071)
    return x,y,t


def draw_breachRing(ax,d,i):
    one=ID=="N235"
    radial_frame(ax,2.076 if one else 1.679)
    if not one:
        xlim,low,high=d.get("extent",ring_envelope(d.get("envelope_panels",[d])))
        ax.set(xlim=(-xlim,xlim),ylim=(-low-.232,high))
    if len(d["inside"])!=len(d["inner_labels"]) or len(d["outside"])!=len(d["outer_labels"]):
        raise ValueError("请逐项配对数值和名称")
    for k,(v,name) in enumerate(zip(d["outside"],d["outer_labels"])):
        if not 0<=v<=(1.031 if one else 2.56):raise ValueError("外环溢出，需对所有组统一改尺")
        step=360/len(d["outside"]);c=90-k*step
        a,b=c-step*.493,c+step*.493
        if v:
            fade=k in d.get("fade",[])
            if fade:
                for j in range(52):
                    t=(j+1)/52
                    ax.add_patch(patches.Wedge((0,0),1+v*t,a,b,width=v*.03,fc=blend(color(0),PAPER,t**3),lw=0))
            else:ax.add_patch(patches.Wedge((0,0),1+v,a,b,width=v,fc=color(0),lw=0))
        offset=1.196 if v>.364 else 1.21+v
        circular_note(ax,c,offset,name,DESIGN["font"],PAPER if v>.364 else INK)
    for r,w,c in [(1,.104,"#128446"),(.892,.265,"#7db741"),(.629,.064,"#128446")]:
        ax.add_patch(patches.Wedge((0,0),r,0,360,width=w,fc=c,ec="none"))
    if one:
        circular_note(ax,90,.946,d["outer_title"],8.61,PAPER,True)
        circular_note(ax,90,.603,d["inner_title"],7.45,PAPER,True)
        angle=d.get("outer_arrow",30)
        ax.add_patch(patches.FancyArrowPatch(orbit(angle,1.014),orbit(angle,2.041),arrowstyle="simple",color="#477180",mutation_scale=14,zorder=2))
        arrow(ax,orbit(210,.54),(.006,.005),"#477180",2.69)
    s=360/len(d["inside"])
    for k,(v,name) in enumerate(zip(d["inside"],d["inner_labels"])):
        c=90-(k+.5)*s
        if not 0<=v<=1:raise ValueError("内环输入短缺比例，应在 0 至 1 之间")
        ax.add_patch(patches.Wedge((0,0),.568,c-s*.5,c+s*.5,width=.565*v,fc=color(0),ec=PAPER,lw=.48))
        circular_note(ax,c,.762,name,DESIGN["font"]-.25)
    if not one:
        ax.text(0,-low-.181,d["title"],ha="center",fontsize=8.34)


def draw_abbreviations(ax,d,i):
    schematic(ax)
    for j,name in enumerate(d["labels"]):
        x=.036+(j%4)*.245
        ax.text(x,.723-.294*(j//4),name[:2].upper(),fontsize=6.74,weight="bold")
        ax.text(x+.05,.723-.294*(j//4),name,fontsize=6.75)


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
    if kind=="breachRing" and ID=="N237":
        d["envelope_panels"]=[spec[k] for k,t,_ in PANELS if t==kind]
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
    'abbreviations': draw_abbreviations,
    'breachRing': draw_breachRing,
}
EXAMPLE = sample_twoDirections
make_example = page_sample
render = page_render


if __name__ == "__main__":
    main()
