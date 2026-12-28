"""N326 · 多层光子结构中的传播路径
独立示例 · A 风格接近。使用模拟数据，仅用于看画法。
Reference: https://www.nature.com/articles/s41467-026-72316-9/figures/1

python N326.py --write-example demo.json
python N326.py --data demo.json --out result --format svg pdf png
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
ID = 'N326'
SEED = 326
PALETTE = ['#4989A7', '#0B4979', '#A6BAE3', '#081527']
SIZE = (9.2, 10.463)
PANELS = [
    ('a', 'waveBundle', (0.021, 0.505, 0.965, 0.482)),
    ('b', 'discretePass', (0.021, 0.031, 0.965, 0.474)),
]
MARKS = [[0.004, 0.994], [0.004, 0.502]]
DESIGN = {}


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


def sample_wavePass(rng):
    n = 7
    groups = 4
    pos = np.arange(n * n)
    x = pos % n
    y = pos // n
    v = [0.801 + 0.241 * np.sin(x * 0.72 + j) + 0.027 * y for j in range(3)]
    strength = rng.uniform(0, 1, (groups, n * n))
    edges = [rng.integers(0, n * n, (n * n, 5)).tolist() for _ in range(3)]
    return dict(a=dict(n=n, amplitude=v, labels=['Layer 1', 'Layer 2', 'Layer m', 'Input', 'Output', 'Phase shifters', 'Coupled region']), b=dict(n=n, intensity=strength, edges=edges, labels=['Layer 1', 'Layer 2', 'Layer m', 'Input', 'Output', 'Computing throughput']))


def draw_waveBundle(ax,d,i):
    from matplotlib.collections import LineCollection
    drawing_board(ax,480,263);t=d["labels"];n=d["n"]
    tinted_poly(ax,[(0,0),(480,0),(480,263),(0,263)],"#a5c0e5","#0b1e3b",z=.354)
    for j,y in enumerate([27,61,89]):
        plate_rect(ax,[5,y,438,97],fc=colors.to_rgba("#bacbe7",.083),ec="none",r=-1,z=.682)
    for j in range(3):
        curves=[];lights=[];tone=[]
        for k,A in enumerate(d["amplitude"][j]):
            a=k%n/(n-1);b=k//n/(n-1)
            s=np.linspace(0,1,53)
            env=np.clip(np.sin(np.pi*s)*1.48,0,1)**.57
            x=36+128*(j+s)+(a-.5)*42*env
            y=190-36*(j+s)+(b-.5)*9+env*(74*(a-.5)+63*(b-.5))*A
            q=np.c_[x,y]
            curves.append(q);lights.append(q[18:24]);tone.append(blend("#9c0272","#f66ad5",a*.51+b*.47))
        ax.add_collection(LineCollection(curves,colors=tone,linewidths=1.154,zorder=2.119))
        ax.add_collection(LineCollection(lights,colors="#ffdf74",linewidths=1.126,zorder=2.278))
        sheet_note(ax,87+122*j,244-26*j,t[j],9.265,PAPER,z=4.43)
    for j,(x,y) in enumerate([(22,179),(437,72)]):
        wire(ax,[(x-12,y+24),(x+19,y+13)],PAPER,1.482,9.423)
        sheet_note(ax,x+2,y,t[3+j],8.574,PAPER,rot=-18)
    for j,(x,y) in enumerate([(397,211),(99,27)]):
        plate_rect(ax,[x,y,65,46],fc="#677dac",ec=INK,pattern="--",z=2.973)
        for k in range(7):
            wire(ax,[(x+7,y+9+4*k),(x+33,y+24+2*k),(x+56,y+6+4*k)],blend("#86168c","#ed53cb",k/7),1.88,0,z=3.052)
            if not j:wire(ax,[(x+18,y+16+3*k),(x+25,y+20+2.4*k)],"#ffeb91",1.435,0,z=3.12)
        sheet_note(ax,x+28,y-11,t[5+j],8.046,INK if j else PAPER)
        wire(ax,[(x if not j else x+64,y),(323 if not j else 262,158 if not j else 124)],INK,.763,0,"--")


def draw_discretePass(ax,d,i):
    from matplotlib.collections import LineCollection
    drawing_board(ax,480,263);t=d["labels"]
    tinted_poly(ax,[(0,0),(480,0),(480,263),(0,263)],"#4085a4","#074774",z=.317)
    n=d["n"];r=np.arange(n*n);points=[]
    for j in range(4):
        v=r%n-(n-1)*.5;u=r//n-(n-1)*.5
        p=np.c_[69+118*j+v*9.276+u*1.263,194-39*j+u*11.75+v*5.637]
        points.append(p)
        if j<3:sheet_note(ax,132+116*j,239-j*35,t[j],9.318,PAPER)
    for j,links in enumerate(d["edges"]):
        edges=[[points[j][k],points[j+1][c]] for k,group in enumerate(links) for c in group]
        ax.add_collection(LineCollection(edges,colors="#cfcecc",lw=.374,alpha=.564,zorder=1.437))
    for j,(p,v) in enumerate(zip(points,d["intensity"])):
        high=np.asarray(v)>.83
        for w in [172,93,56]:ax.scatter(*p[high].T,s=w,c=PAPER,lw=0,alpha=.132,zorder=2.38)
        tint=np.asarray([blend("#0b0d18",PAPER,z**3) for z in v])
        ax.scatter(*p.T,c=tint,s=38,marker="h",ec="none",zorder=2.54)
    for x,y,j in [(43,89,3),(421,12,4),(85,22,5)]:sheet_note(ax,x,y,t[j],9.084,PAPER)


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


def tinted_poly(ax,v,c1,c2,horiz=False,edge="none",lw=.46,z=1.04,steps=61):
    """以矢量色带沿坐标方向填充自定义轮廓，保留可编辑的外缘。"""
    from matplotlib.collections import PolyCollection
    p=np.array(v);mask=shape_fill(ax,p,c1,edge,lw,z)
    low=p.min(axis=0);high=p.max(axis=0);scale=high-low
    xx=np.linspace(.0,1.,steps+1)
    out=np.array([[[0,s],[1,s],[1,t+.013],[0,t+.013]] for s,t in zip(xx,xx[1:])])
    if horiz:out=out[:,:,::-1]
    f=PolyCollection(out*scale+low,fc=[blend(c1,c2,t) for t in xx[:-1]],ec="none",lw=0,zorder=z+.011)
    f.set_clip_path(mask);ax.add_collection(f)
    if edge!="none":shape_fill(ax,p,"none",edge,lw,z+.02)
    return mask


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
    'discretePass': draw_discretePass,
    'waveBundle': draw_waveBundle,
}
EXAMPLE = sample_wavePass
make_example = page_sample
render = page_render


if __name__ == "__main__":
    main()
