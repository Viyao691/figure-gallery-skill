"""N313 · 海葵式感光软体结构
独立示例 · B 部分接近。使用模拟数据，仅用于看画法。
Reference: https://www.nature.com/articles/s41467-026-69611-w/figures/1

python N313.py --write-example demo.json
python N313.py --data demo.json --out result --format svg pdf png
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
ID = 'N313'
SEED = 313
PALETTE = ['#D8F6FD', '#79FBFB', '#F6C8C8', '#0095D0']
SIZE = (10.9, 10.764)
PANELS = [
    ('a', 'gelBlade', (0.009, 0.394, 0.978, 0.587)),
    ('b', 'sensingCycle', (0.009, 0.032, 0.979, 0.351)),
]
MARKS = [[0.014, 0.986], [0.015, 0.381]]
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


def glow_disc(ax,x,y,r,tone,z):
    for j in range(7):
        a=r*(1.21-.043*j)
        c=blend(tone,PAPER,.73 if not j else .983*(abs(j-2.6)/3.54))
        plate_rect(ax,[x-a,y-a,2*a,2*a],fc=c,ec="none",r=-1,z=z+j*.023)
    plate_rect(ax,[x-r,y-r,2*r,2*r],fc=PAPER,ec=tone,r=-1,z=z+.168,pattern="--")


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


def sample_gelBlade(rng):
    return dict(a=dict(tentacles=rng.uniform(0.713, 1.401, 71), sites=[0.194, 0.229, 0.283, 0.338, 0.366], grid=rng.uniform(-2, 2, (6, 11, 2)), dots=rng.uniform([0.1, 0.1], [0.86, 0.92], (32, 2)), labels=['Infrared\nradiation', 'Light-sensitive film', 'Composite', 'Heat', 'Cool', 'Straight', 'Bent', 'Water', 'Network', 'Stimulus', 'Light-driven actuator']), b=dict(bends=22, shift=[0, 1, 0, 0, -0.4, 0], n=3, tags=['Move', 'Detect', 'Motion and sensing']))


def gel_strip(ax,x,y,r,bend,spots,tilt=0):
    def path(u):return y+bend*(1-(2*u-1)**2)+tilt*r*(u-.5)
    t=np.linspace(0,1,56);v=x+r*t
    p=np.c_[v,path(t)]
    shape_fill(ax,[*p,*(p[::-1]+[0,7])],"#72d4ea","#5198af",.593)
    shape_fill(ax,[*(p+[0,7]),*(p[::-1]+[4,17])],"#caebf7","#8ad1eb",.343,z=2.12)
    for d in spots:
        a=np.array([x+r*d,path(d)+7])
        k=tilt-4*(2*d-1)*bend/r
        vec=np.array([-k,1]);vec/=np.linalg.norm(vec)
        wire(ax,[a,a+vec*26],"#56b3de",7.64,0,z=2.289)
        wire(ax,[a+[.9,0],a+vec*26],"#c7f6ff",3.36,0,z=2.36)
        light_orb(ax,*(a+vec*27),5.36,"#eb2234",z=2.553)


def draw_gelBlade(ax,d,i):
    drawing_board(ax,600,378);t=d["labels"];red="#e8273a";blue="#239bcf";pink="#e685a9"
    tinted_poly(ax,[(0,0),(600,0),(600,377),(0,377)],"#e6ffff","#f6ffff",z=.32)
    gel_strip(ax,86,187,408,-9.3,d["sites"],-.642)
    for j,v in enumerate(d["tentacles"]):
        a=j*.835;t1=np.cos(a)*v;t2=np.sin(a)*v
        soft_path(ax,[(70,326),(62+15*t1,328+15*t2),(71+22*t1,321+19*t2),(71+41*t1,327+26*t2)],
                  blend(red,"#ffa6a5",.17+.741*(.5+.5*np.sin(3.21*j))),.63,z=3.33)
    shape_fill(ax,[(181,375),(131,256),(214,281)],"#fc7265",z=1.684,alpha=.423)
    sheet_note(ax,210,319,t[0],9.27,b=True)
    sheet_note(ax,294,251,t[1],10.04,b=True)
    plate_rect(ax,[4,142,124,107],fc=PAPER,ec=blue,pattern="--")
    for j,c in enumerate(["#e66664","#76bfde","#2360a3"]):wire(ax,[(15,224-23*j),(113,224-23*j)],c,2.169,0)
    wire(ax,[(52,153),(52,235)],"#fcdd47",4.719,12.974)
    for x,y in [(79,86),(193,139),(313,320)]:
        glow_disc(ax,x,y,39,"#bde8ff",1.341)
        for u in [-22,-11,0,11,22]:
            wire(ax,[(x+u-10,y-21),(x+u+10,y+21)],pink,.816,0)
            wire(ax,[(x-25,y+u+6),(x+25,y+u-6)],blue,.801,0)
        for j in range(12):light_orb(ax,x+21*np.sin(2.817*j),y+17*np.cos(5.677*j),2.81,blue if j%2 else red)
    sheet_note(ax,191,83,t[2],10.665,b=True)
    plate_rect(ax,[412,268,173,104],fc="#ebffff",ec="#ace6ff",r=11)
    for j,row in enumerate(d["grid"]):
        q=np.asarray(row)*1.527+[427,284+j*13]+np.c_[14*np.arange(len(row)),4*np.sin(np.arange(len(row)))]
        wire(ax,q,"#966274" if j>=3 else "#aaa11e",.821,0)
        for a,b in q:light_orb(ax,a,b,2.85,pink if j>=3 else "#fdbb18")
    for j,x in enumerate([381,513]):
        plate_rect(ax,[x,148,71,81],fc=PAPER,ec=blue,r=3,pattern=":")
        for k in range(4):plate_rect(ax,[x+9+k*13,159,11,58],fc="#baebff",ec="none")
        for a,b in d["dots"]:
            light_orb(ax,x+7+a*56,159+b*(60+j*17),1.599,blue if a>.5 else red,steps=3)
        sheet_note(ax,x+36,124,t[5+j],10.112,b=True)
        wire(ax,[(x+6,139),(x+61,139)],INK if not j else red,4.15,0)
        wire(ax,[(456+52*j,202-17*j),(506-51*j,202-17*j)],red if not j else blue,1.623,8.92,bend=-.335)
        sheet_note(ax,480,215-46*j,t[3+j],8.672,red if not j else blue)
    for j,c in enumerate([red,blue,pink]):
        light_orb(ax,137+121*j,46,4.62,c);sheet_note(ax,156+121*j,46,t[j+7],8.678,ha="left")
    sheet_note(ax,300,15,t[-1],14.528,b=True)


def draw_sensingCycle(ax,d,i):
    drawing_board(ax,600,211)
    tinted_poly(ax,[(0,0),(600,0),(600,211),(0,211)],"#f7ffff","#e4ffff",z=.34)
    for j in range(2):
        x=154+294*j;y=94
        for k,(a,b) in enumerate([(x-86,y-37),(x,y+45),(x+87,y-37)]):
            gel_strip(ax,a-48,b,96,d["shift"][3*j+k]*d["bends"],np.linspace(.27,.76,d["n"]))
            wire(ax,[(a-39,b+44),(a-19,b+26)],"#ffbc00" if not j else "#e54937",1.654,8.97)
            if j:wire(ax,[(a-29,b+21),(a-27,b-4),(a+27,b-4),(a+29,b+21)],INK,.718,0)
        for k in range(3):
            a=(.5+k*2/3)*np.pi
            p=np.linspace(a,a+1.723,31)
            wire(ax,np.c_[x+31*np.cos(p),y+26*np.sin(p)],"#7bcce6",2.46,8.121)
        sheet_note(ax,x,35,d["tags"][j],10.243,b=True)
    wire(ax,[(154,26),(154,21),(448,21),(448,26)],INK,1,0)
    sheet_note(ax,300,9,d["tags"][2],11.228,b=True)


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
    'gelBlade': draw_gelBlade,
    'sensingCycle': draw_sensingCycle,
}
EXAMPLE = sample_gelBlade
make_example = page_sample
render = page_render


if __name__ == "__main__":
    main()
