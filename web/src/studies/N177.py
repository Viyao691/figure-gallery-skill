"""N177 · 量子优化的双向变换步骤
独立示例 · B 部分接近。使用模拟数据，仅用于看画法。
Reference: https://www.nature.com/articles/s41586-025-09527-5/figures/1

python N177.py --write-example demo.json
python N177.py --data demo.json --out result --format svg pdf png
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
ID = 'N177'
SEED = 177
PALETTE = ['#FFF3AC', '#ACC1FF', '#FF000B', '#BBB27E']
SIZE = (7.58, 9.667)
PANELS = [
    ('a', 'formulaSteps', (0.014, 0.035, 0.972, 0.951)),
]
MARKS = [[]]
DESIGN = {}


def color(i):
    return PALETTE[i % len(PALETTE)]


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


def shape_fill(ax,v,fc,ec="none",lw=.58,z=2,alpha=1,ls="-"):
    a=patches.Polygon(v,closed=True,fc=fc,ec=ec,lw=lw,zorder=z,alpha=alpha,linestyle=ls,joinstyle="round")
    ax.add_patch(a)
    return a


def axis_poly(ax,x,y,r,n=6,turn=0):
    t=np.linspace(0,2*np.pi,n,endpoint=False)+np.deg2rad(turn)
    return np.c_[x+r*np.cos(t),y+r*np.sin(t)]


def sample_formulaSteps(rng):
    return dict(a=dict(weights=[0.49, 0.29, 0.15, 0.07], matrix=rng.uniform(0.1, 0.917, (5, 4)), names=['Criterion weights', 'Input vector', 'Weighted sum', 'Center scores', 'Output'], variable='x', index='s'))


def draw_formulaSteps(ax,d,i):
    drawing_board(ax,504,610)
    s=d["names"];v=d["variable"];u=d["index"]
    weights=vector(d["weights"]);arr=np.asarray(d["matrix"],float)
    if arr.ndim!=2 or len(weights)!=arr.shape[1] or len(arr)<2 or min(weights)<0 or not sum(weights)>0:
        raise ValueError("需给出非负、总和为正的权重和列数相同的指标矩阵")
    w=weights/sum(weights);z=arr @ w
    blue=color(1);yellow=color(0)
    for j,x in enumerate([85,249]):
        sheet_note(ax,x,599,s[j],11.349)
        wire(ax,[[x,[516,549][j]],[x,[212,62][j]]],INK,2.116,0,z=1.344)
    sheet_note(ax,85,553,r"$w_j = \dfrac{a_j}{\sum_k a_k}$",16.213)
    sheet_note(ax,249,575,"$"+v+"_{ij}$",14.45)
    plate_rect(ax,[2,448,166,46],"  ".join([f"{x:.2f}" for x in w]),blue,INK,10.995,1.817)
    plate_rect(ax,[216,87,65,49],r"$\Delta "+u+"$",blue,INK,14.16,1.858)
    forms=[r"$"+u+r"_i=\sum_{j=1}^{m}w_j "+v+r"_{ij}$",r"$\bar{"+u+r"}=\dfrac{1}{n}\sum_{i=1}^{n}"+u+r"_i$",
           r"$\Delta "+u+r"_i="+u+r"_i-\bar{"+u+r"}$"]
    for j,(y,eq) in enumerate(zip([424,311,155],forms)):
        wire(ax,[[2,y],[294,y]],color(2),1.249,0,"--")
        sheet_note(ax,391,y+8,eq,14.519)
        label=[f"m = {len(w)}",f"n = {len(z)}",f"mean = {z.mean():.3f}"][j]
        sheet_note(ax,390,y-27,label,11.315)
    for j,y in enumerate([367,252]):
        x=85 if not j else 249;t=(1-2*j)
        a=167*t
        shape_fill(ax,[(x,y-25),(x+.61*a,y-25),(x+.61*a,y-51),(x+a,y),(x+.61*a,y+51),(x+.61*a,y+25),(x,y+25)],yellow,INK,1.637)
        sheet_note(ax,x+.389*a,y,s[2+j].replace(" ","\n"),11.626)
    shape_fill(ax,[(55,206),(74,158),(103,158),(114,206)],PAPER,INK,1.444)
    plate_rect(ax,[55,196,59,18],fc=PAPER,ec=INK,lw=1.427,r=-1)
    plate_rect(ax,[71,156,34,8],fc=PAPER,ec=INK,lw=1.159,r=-1)
    p=axis_poly(ax,85,181,12,3,90)
    for k in range(3):wire(ax,[p[k],p[(k+1)%3]],"#1975cf",2.573,8.148)
    sheet_note(ax,235,32,s[4]+"   "+"  ".join(f"{value:+.2f}" for value in z-z.mean()),10.175)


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


DRAW = {
    'formulaSteps': draw_formulaSteps,
}
EXAMPLE = sample_formulaSteps
make_example = page_sample
render = page_render


if __name__ == "__main__":
    main()
