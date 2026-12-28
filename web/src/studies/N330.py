"""N330 · 空气取水与滴灌的衔接
独立示例 · B 部分接近。使用模拟数据，仅用于看画法。
Reference: https://www.nature.com/articles/s41467-024-50715-0/figures/1

python N330.py --write-example demo.json
python N330.py --data demo.json --out result --format svg pdf png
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
ID = 'N330'
SEED = 330
PALETTE = ['#DAE8F7', '#74A8FC', '#398736', '#F2F997']
SIZE = (12.777, 7.943)
PANELS = [
    ('a', 'solarDrip', (0.011, 0.039, 0.979, 0.949)),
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


def soft_path(ax,p,c=INK,lw=1,ls="-",z=2,fc="none"):
    n=(len(p)-1)//3
    if not n or len(p)!=3*n+1:raise ValueError("三次曲线每段需两控制点和终点")
    b=patches.PathPatch(Shape(p,[Shape.MOVETO]+[Shape.CURVE4]*3*n),fc=fc,ec=c,lw=lw,ls=ls,zorder=z,capstyle="round")
    ax.add_patch(b)
    return b


def heavy_arrow(ax,pts,c,v=1.0):
    a=np.array(pts,float);u=a[-1]-a[-2];u/=np.linalg.norm(u)
    w=np.array([-u[1],u[0]])
    t=3.92+1.55*v;z=a[-1]-3.06*t*u
    wire(ax,[*a[:-1],z+u*t*.51],c,3.216+3.243*v,0,z=2.128)
    shape_fill(ax,[a[-1],z+1.5*t*w,z+t*.557*u,z-1.5*t*w],c,z=2.342)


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


def slanted_slab(ax,x,y,w,h,c,b=.183,t=6,edge="none",z=2):
    v=np.array([[x,y],[x+w*.386,y-b*w*.386],[x+w,y+h],[x+w*.678,y+h+b*w*.315]])
    for j in range(2):
        q=v[j:j+2];shape_fill(ax,[*q,*(q[::-1]-[0,t])],blend(c,INK,.42-.27*j),edge,.44,z+.025)
    shape_fill(ax,v,c,edge,.576,z+.058)


def broad_tip(ax,x,y,h,c,w=6,z=3.23):
    tip=min(abs(h)*.395,w*1.87);v=y+h-np.sign(h)*tip
    shape_fill(ax,[(x,y+h),(x-w,v),(x-w*.438,v),(x-w*.438,y),(x+w*.438,y),(x+w*.438,v),(x+w,v)],c,z=z)


def water_token(ax,x,y,r=5):
    light_orb(ax,x,y,r,"#cb0305",z=4.632)
    for j in (-1,1):light_orb(ax,x+j*.701*r,y-.55*r,.642*r,"#eeeeee",z=4.99)


def sample_solarDrip(rng):
    return dict(a=dict(root_scale=[1.16, 0.65, 1.19, 0.76, 1.06], n=10, heat=1, particles=rng.uniform([0, 0], [1, 1], (55, 2)), roots=rng.uniform(-2.6, 2.6, (11, 17)), soil=rng.uniform([0, 0], [1, 1], (715, 2)), labels=['Chamber', 'Solar absorber', 'Transfer tubes', 'Container', 'Heat and mass transport', 'Water', 'Sorbent', 'Drip irrigation', 'Heat conduction', 'Water transfer', 'Return flow']))


def root_seedling(ax,x,y,h,root,tone="#64932a",z=3):
    for j,dx in enumerate(root):
        col=blend(tone,"#a98e48",.35+.2*np.sin(j*5.625))
        v=np.stack([np.cumsum(dx)*.458,np.linspace(-.048,-1,len(dx))*(h-1.683*j)],axis=-1)
        wire(ax,v+[x,y],col,.573,0,z=z+.0017*j)
    wire(ax,[(x,y-3),(x+.231,y+h*.473)],tone,2.106,0,z=z+.136)
    for s in (-1,1):
        a=x+.31;b=y+h*.453
        soft_path(ax,[(a,b),(x+3*s,b+9),(x+17*s,b+12),(x+21*s,b+5),(x+11*s,b+10),(x+6*s,b+3),(a,b)],
                 tone,.61,z=z+.227,fc=blend(tone,"#b5d946",.59))


def draw_solarDrip(ax,d,i):
    drawing_board(ax,683,417);t=d["labels"];blue="#86bde7";green="#4eae45"
    for j,(x,y) in enumerate([(7,406),(355,406),(355,149)]):sheet_note(ax,x,y,"abc"[j],13.1,b=True)
    tinted_poly(ax,[(87,405),(240,405),(270,167),(96,167)],"#d9e8f4","#ffffff",z=1.201)
    for j in range(10):
        u=76+j*7.2;shape_fill(ax,[(u,416),(u+8,416),(200+j*4,257),(171+j*2,257)],"#fffa58",alpha=.074,z=2.192)
    slanted_slab(ax,97,204,171,28,"#c7dce5",b=.161,t=12,z=1.64)
    plate_rect(ax,[122,12,125,61],fc="#bfdce8",ec="#8aacbc",z=1.766)
    for x in np.linspace(142,225,int(d["n"])):
        tinted_poly(ax,[(x-4,41),(x+3,41),(x+3,264),(x-4,264)],"#274c6d","#adc6d8",True,z=1.923)
        plate_rect(ax,[x-4,260,7,5],fc="#253448",ec="none",r=-1)
    plate_rect(ax,[122,248,121,16],fc="#39474b",ec=INK,r=5,z=2.188)
    plate_rect(ax,[118,199,148,45],fc="#dce6ec91",ec="#a6b3bb",lw=.57,z=2.408)
    plate_rect(ax,[135,27,98,39],fc="#74a4bf4f",ec=PAPER,z=2.438)
    wire(ax,[(265,202),(304,202),(304,117),(357,117)],"#c3ddeb",7.383,18.655,z=2.493)
    for j,(x,y) in enumerate([(72,145),(103,122),(99,161),(60,113),(126,171)]):water_token(ax,x,y,3.249)
    heavy_arrow(ax,[(56,92),(127,143)],blue,1.641)
    for j,(x,y,h) in enumerate([(160,344,364),(186,256,277),(178,155,179),(153,49,47)]):
        wire(ax,[(85,h),(x,y)],INK,.614,0,"--",z=3.451)
        sheet_note(ax,77,h,t[j],9.283,ha="right",z=3.668)
    for j,(x,y) in enumerate([(98,139),(236,283),(248,377),(325,149)]):sheet_note(ax,x,y,"I II III IV".split()[j],12.148,"#355fe3")
    plate_rect(ax,[369,174,311,204],fc=PAPER,ec=INK,lw=.563,pattern=":")
    sheet_note(ax,382,393,t[4],12.131,"#2c65be",ha="left")
    for x,c in [(410,"#fa6253"),(519,"#9ee481")]:tinted_poly(ax,[(x,181),(x+67,181),(x+67,368),(x,368)],"#a7cbf4",c,z=2.294)
    for j,(a,b) in enumerate(d["particles"]):
        light_orb(ax,523+57*a,185+179*b,3.12,green if b>.4 else blue,edge=PAPER,z=2.518,steps=3)
    for j,(x,y,h,c) in enumerate([(443,356,-105,"#df5344"),(538,202,136,"#51d3e9"),(565,348,-142,"#1ab946")]):
        if d["heat"]<0:h=-h;y-=h
        broad_tip(ax,x,y,h,c,15.2,z=3.06)
        sheet_note(ax,x,y+h*.5,t[j+8],8.553,rot=90)
    for j in range(2):
        light_orb(ax,605,209+37*j,6.56,[blue,green][j])
        sheet_note(ax,617,209+37*j,t[j+5],8.95,ha="left")
    sheet_note(ax,376,150,t[7],11.939,"#2c65be",ha="left")
    plate_rect(ax,[369,4,310,88],fc="#323033",ec="none")
    v=np.asarray(d["soil"])*[308,80]+[370,5]
    ax.scatter(*v.T,s=1.646,c="#8b7361",lw=0,alpha=.559,zorder=2.33)
    plate_rect(ax,[369,76,310,18],fc="#447d2a",ec="none",z=2.433)
    wire(ax,[(361,86),(677,89)],"#90cfec",3.56,0)
    for x,h in zip(np.linspace(398,647,len(d["root_scale"])),d["root_scale"]):
        root_seedling(ax,x,82,54.38*h,d["roots"])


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
    'solarDrip': draw_solarDrip,
}
EXAMPLE = sample_solarDrip
make_example = page_sample
render = page_render


if __name__ == "__main__":
    main()
