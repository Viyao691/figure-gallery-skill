"""N331 · 直接照射与聚光传热
独立示例 · A 风格接近。使用模拟数据，仅用于看画法。
Reference: https://www.nature.com/articles/s41467-023-39190-1/figures/1

python N331.py --write-example demo.json
python N331.py --data demo.json --out result --format svg pdf png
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
ID = 'N331'
SEED = 331
PALETTE = ['#2788C8', '#78B4DD', '#D7E9F5', '#F7CA67']
SIZE = (9.344, 10.983)
PANELS = [
    ('a', 'focusBath', (0.009, 0.028, 0.982, 0.961)),
]
MARKS = [[]]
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


def light_orb(ax,x,y,r,c,ry=None,edge=None,z=3,steps=5):
    if ry is None:ry=r
    for j in range(steps):
        q=j/steps
        ax.add_patch(patches.Ellipse((x-.229*r*q,y+.314*ry*q),2*r*(1-.813*q),2*ry*(1-.813*q),
                    ec=(edge if edge is not None else blend(c,INK,.31)) if j==0 else "none",lw=.354,fc=blend(c,PAPER,.835*q**1.74),
                    zorder=z+.012*j))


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


def prism_house(ax,x,y,w,h,c,roof=None,z=3,windows=False):
    v=.346*w;g=.224*w
    plate_rect(ax,[x-w/2,y,w,h],fc=c,ec="none",z=z)
    shape_fill(ax,[(x+w/2,y),(x+w/2+v,y+g),(x+w/2+v,y+h+g),(x+w/2,y+h)],blend(c,INK,.31),z=z+.033)
    shape_fill(ax,[(x-w/2,y+h),(x-w/2+v,y+h+g),(x+w/2+v,y+h+g),(x+w/2,y+h)],roof or blend(c,PAPER,.62),z=z+.056)
    if windows:
        for k in np.arange(.4,h/w,.38):
            for j in [-.29,0,.29]:
                plate_rect(ax,[x+(j-.09)*w,y+k*w-.17*w,.157*w,.194*w],fc=blend(c,INK,.42),ec="none",z=z+.031)


def sample_focusBath(rng):
    return dict(a=dict(sheets=[rng.uniform(-5, 4, (36, 7)) for _ in range(2)], layers=7, rays=16, absorption=rng.uniform(0.21, 1, 14), tilt=9, tags=['Phase material', 'Flakes', 'Light', 'Focusing lens', 'Optical fibre']))


def foil_curve(ax,x,y,r,p,tone):
    p=np.array(p)*r/17;u=np.linspace(-r,r,len(p))
    for j in range(4):wire(ax,np.c_[u,p+.93*j]+[x,y],tone,.577,0,z=2.21)
    for v,w in zip(u,p):wire(ax,[(x+v,y+w),(x+v+1,y+w+3)],tone,.532,0,z=2.183)


def draw_focusBath(ax,d,i):
    drawing_board(ax,434,505)
    tinted_poly(ax,[(1,91),(1,505),(433,505),(433,91)],"#ffffff","#177fc1",z=.259)
    sun="#ffbb46";center=[148,451]
    light_orb(ax,*center,27.21,sun,edge="#f6b749",z=1.177)
    for k in range(12):
        t=k*np.pi/6;q=np.array([np.cos(t),np.sin(t)]);a=np.array([-q[1],q[0]])
        shape_fill(ax,[center+32*q+4*a,center+32*q-4*a,center+46*q],sun)
    for j,x in enumerate([110,320]):
        plate_rect(ax,[x-72,117,144,160],fc="#93c6be66",ec="#926964",r=9,z=1.367)
        plate_rect(ax,[x-69,123,138,139],fc="#6ca98281",ec="none",r=7,z=1.428)
        plate_rect(ax,[x-69,249,138,21],fc="#668c7e78",ec="#648f85",r=-1,z=1.503)
        plate_rect(ax,[x-78,271,156,20],fc="#a1d6ec77",ec="#977671",r=-1)
        sheet_note(ax,x-74,308,"ab"[j],12.39,b=True)
        for k,row in enumerate(d["sheets"][j][:d["layers"]*5]):
            u=x-52+25.721*(k%5)+4.3*np.cos(2.516*k);v=132+17.481*(k//5)
            foil_curve(ax,u,v,13.15,row,"#4e7573")
        for k,q in enumerate(d["absorption"]):
            u=x-59+k*9;v=254-68*q
            if j:
                v-=62*(k%4)/3
                wire(ax,[(x,v+29),(u,v)],"#dd4535",.816,4.391,z=3.183,alpha=.851)
            else:wire(ax,[(u,259),(u+6,273-46*q)],"#df5d4f",.886,4.15,z=3.41)
    ax.add_patch(patches.Ellipse((318,367),147,66,angle=d["tilt"],fc="#aad6de76",ec="#3c666e",lw=1.147,zorder=2.913))
    for k,u in enumerate(np.linspace(-68,68,d["rays"])):
        wire(ax,[(318+u,367+u*np.tan(np.deg2rad(d["tilt"]))),(320,291)],"#d80c29",.656+1.568*np.exp(-.003*u*u),0,alpha=.479)
    for x,y,h in [(314,133,158),(242,11,23)]:
        tinted_poly(ax,[(x,y),(x+13,y),(x+13,y+h),(x,y+h)],"#ffed29","#de1400",True,z=2.977)
    prism_house(ax,31,65,16,14,"#8ac7a8")
    foil_curve(ax,139,73,18.851,d["sheets"][0][0],"#3a475a")
    wire(ax,[(293,69),(339,77)],"#ef3828",1.473,6.38)
    plate_rect(ax,[14,12,43,21],fc="#bbeafa",ec="#95878b",r=-1)
    for j,(x,y) in enumerate([(50,71),(172,71),(349,71),(65,23),(271,23)]):sheet_note(ax,x,y,d["tags"][j],10.939,ha="left")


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
    'focusBath': draw_focusBath,
}
EXAMPLE = sample_focusBath
make_example = page_sample
render = page_render


if __name__ == "__main__":
    main()
