"""N350 · 海洋碳氧循环的分层收支
独立示例 · A 风格接近。使用模拟数据，仅用于看画法。
Reference: https://www.nature.com/articles/s41586-023-06772-4/figures/1

python N350.py --write-example demo.json
python N350.py --data demo.json --out result --format svg pdf png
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
ID = 'N350'
SEED = 350
PALETTE = ['#231F20', '#5A5758', '#C8C7C7', '#918F8F']
SIZE = (7.625, 10.931)
PANELS = [
    ('a', 'exchangeGrid', (0.015, 0.648, 0.979, 0.343)),
    ('b', 'exchangeGrid', (0.015, 0.162, 0.979, 0.467)),
    ('c', 'exchangeGrid', (0.015, 0.038, 0.979, 0.117)),
]
MARKS = [[0.017, 0.994], [0.017, 0.635], [0.017, 0.15]]
DESIGN = {'letter': 13.22}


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


def plate_rect(ax,box,label="",fc=PAPER,ec=INK,fs=8.23,lw=.71,r=.0,tc=INK,bold=False,z=2,rotation=0,pattern="-"):
    x,y,w,h=box
    style=dict(fc=fc,ec=ec,lw=lw,zorder=z,ls=pattern)
    if r<0:a=patches.Ellipse((x+w/2,y+h/2),w,h,**style)
    elif r==0:a=patches.Rectangle((x,y),w,h,**style)
    else:a=patches.FancyBboxPatch((x,y),w,h,boxstyle=f"round,pad=0,rounding_size={r}",**style)
    ax.add_patch(a)
    if label:
        ax.text(x+.5*w,y+.5*h,label,fontsize=fs,color=tc,ha="center",va="center",rotation=rotation,
                weight="bold" if bold else "normal",zorder=z+.4,linespacing=1.16)
    return a


def wire(ax,pts,c=INK,lw=.851,head=6.53,ls="-",z=3,bend=0,alpha=1):
    v=np.asarray(pts,float)
    if len(v)>2 or not head:
        ax.plot(*(v[:-1] if head else v).T,color=c,lw=lw,ls=ls,zorder=z,alpha=alpha)
    if head:
        ax.add_patch(patches.FancyArrowPatch(v[-2],v[-1],connectionstyle=f"arc3,rad={bend}",arrowstyle="-|>",
                    mutation_scale=head,shrinkA=.0,shrinkB=.413,color=c,lw=lw,zorder=z,ls=ls,alpha=alpha))


def sheet_note(ax,x,y,s,fs=8.41,c=INK,b=False,ha="center",va="center",rot=0,ital=False,z=4,**kw):
    return ax.text(x,y,s,fontsize=fs,color=c,ha=ha,va=va,rotation=rot,style="italic" if ital else "normal",
                  weight="bold" if b else "normal",zorder=z,**kw)


def drawing_board(ax,w,h):
    """制图坐标以左下为原点。矢量图元共享等比例坐标，字号另用点指定。"""
    schematic(ax)
    ax.set(xlim=(0,w),ylim=(0,h))
    ax.set_aspect("equal",adjustable="box")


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


def sample_pools(rng):
    a = dict(board=[417, 209], boxes=[[209, 175, 68, 66], [113, 64, 68, 66], [213, 64, 68, 66], [309, 64, 68, 66]], arcs=[[[175, 184], [113, 184], [113, 97]], [[243, 184], [309, 184], [309, 97]], [[126, 97], [126, 160], [175, 160]], [[297, 97], [297, 160], [243, 160]], [[193, 142], [193, 97]], [[226, 97], [226, 142]], [[142, 31], [142, 7]]], tags=[[144, 194, 0], [270, 194, 0], [150, 136, 0], [268, 136, 0], [182, 119, 0], [249, 116, 0], [102, 10, 0]], stocks=['DIP', 'POP', 'DOPᵣ', 'DOP'], flow=['(1 − σ − δ)G', 'σG', 'κₚ [POP]', 'κ [DOP]', 'δG', 'κᵣ[DOP]', '∂ [POP] / ∂z'], vents=[])
    boxes = [[199, 223, 91, 38]] + [[x, 132, 38, 38] for x in [43, 124, 202, 280, 370]] + [[199, 33, 91, 38]]
    arcs = [[[154, 239], [43, 239], [43, 151]], [[54, 151], [54, 228], [154, 228]], [[166, 204], [120, 151]], [[135, 151], [177, 204]], [[202, 151], [202, 204]], [[219, 204], [267, 151]], [[285, 151], [234, 204]], [[245, 224], [370, 224], [370, 151]], [[382, 151], [382, 239], [245, 239]], [[143, 132], [183, 132]], [[34, 113], [34, 64]], [[376, 113], [376, 39], [245, 39]], [[245, 25], [387, 25], [387, 113]], [[51, 113], [51, 24], [153, 24]], [[154, 41], [64, 41], [64, 113]], [[114, 113], [155, 46]], [[171, 52], [131, 113]], [[193, 113], [193, 52]], [[211, 52], [211, 113]], [[270, 113], [233, 52]], [[243, 45], [288, 113]]]
    tags = [[84, 248, 0], [88, 218, 0], [135, 183, 45], [162, 178, 54], [192, 179, 90], [236, 172, -43], [269, 179, -46], [315, 211, 0], [307, 247, 0], [162, 143, 0], [18, 82, 90], [320, 49, 0], [310, 15, 0], [99, 15, 0], [109, 50, 0], [118, 78, -56], [158, 92, -58], [184, 82, 90], [221, 82, 90], [244, 92, 54], [279, 76, 57]]
    b = dict(board=[417, 276], boxes=boxes, arcs=arcs, tags=tags, stocks=['DIC', 'POC', 'DOC', 'DOCᵣ', 'DOCₛ', 'PIC', 'ALK'], flow=['(1 − σ − δ)G', 'κ [POC]', 'δG', 'κ [DOC]', 'κᵣ [D]', 'δG', 'κₛ [D]', '(1 − σ) G', 'κ [PIC]', 'κ [DOC]', '∂ [P] / ∂z', '2 κ [PIC]', '2 (1 − σ)G', 'Δ [POC]', 'κ [POC]', 'κ [D]', 'σG', 'κᵣ [D]', 'δG', 'κₛ [D]', 'δG'], dash=list(range(11, 21)), vents=[[175, 242, 28, 'F₁'], [220, 242, 28, 'F₂'], [198, 14, -13, 'F₃']])
    c = dict(board=[417, 68], boxes=[[207, 23, 106, 42]], arcs=[[[65, 23], [154, 23]], [[260, 23], [344, 23]]], tags=[[107, 33, 0], [302, 33, 0]], stocks=['O₂'], flow=['r G', 'κ [TOC] R'], vents=[[207, 44, 21, 'F']])
    return dict(a=a, b=b, c=c)


def draw_exchangeGrid(ax,d,i):
    drawing_board(ax,*d["board"]);ink="#231f20"
    for (x,y,w,h),s in zip(d["boxes"],d["stocks"]):
        plate_rect(ax,[x-w/2,y-h/2,w,h],s,PAPER,ink,8.493,.817)
    on=d.get("enabled",[True]*len(d["arcs"]))
    for j,(pts,(x,y,turn),t) in enumerate(zip(d["arcs"],d["tags"],d["flow"])):
        if not on[j]:continue
        wire(ax,pts,ink,.682,6.216,"--" if j in d.get("dash",[]) else "-")
        sheet_note(ax,x,y,t,7.466,ink,rot=turn,ital=True)
    for x,y,h,s in d["vents"]:
        v=np.linspace(y,y+h,37)
        wire(ax,np.c_[x+3.079*np.sin(10*np.pi*np.linspace(0,1,len(v))),v],ink,.765,0)
        wire(ax,[(x,v[-3]),(x,v[-1]+1.67*np.sign(h))],ink,.74,5.633)
        sheet_note(ax,x+9,y+h*.786,s,7.853,ha="left")


DRAW = {
    'exchangeGrid': draw_exchangeGrid,
}
EXAMPLE = sample_pools
make_example = page_sample
render = page_render


if __name__ == "__main__":
    main()
