"""N337 · 两个历史时期的大气环流
独立示例 · A 风格接近。使用模拟数据，仅用于看画法。
Reference: https://www.nature.com/articles/s41467-020-19021-3/figures/1

python N337.py --write-example demo.json
python N337.py --data demo.json --out result --format svg pdf png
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
ID = 'N337'
SEED = 337
PALETTE = ['#00BDFF', '#F64D56', '#964DB6', '#564DF6']
SIZE = (13.256, 5.635)
PANELS = [
    ('a', 'zonalCell', (0.014, 0.548, 0.973, 0.435)),
    ('b', 'zonalCell', (0.014, 0.067, 0.973, 0.435)),
]
MARKS = [[0.004, 0.996], [0.004, 0.518]]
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


def soft_path(ax,p,c=INK,lw=1,ls="-",z=2,fc="none"):
    n=(len(p)-1)//3
    if not n or len(p)!=3*n+1:raise ValueError("三次曲线每段需两控制点和终点")
    b=patches.PathPatch(Shape(p,[Shape.MOVETO]+[Shape.CURVE4]*3*n),fc=fc,ec=c,lw=lw,ls=ls,zorder=z,capstyle="round")
    ax.add_patch(b)
    return b


def dark_tip(ax,p,q,c=INK,s=4.6,z=3):
    """随画板缩放的尖箭头。"""
    v=np.array(q,dtype=float)-p;v=v/max(np.linalg.norm(v),1e-10)
    w=np.array([-v[1],v[0]])
    shape_fill(ax,[q,q-s*2.718*v+s*w,q-s*2.117*v,q-s*2.718*v-s*w],c,z=z)
    wire(ax,[p,q-2.376*s*v],c,.686,0,z=z)


def sample_airCirculation(rng):
    doc = {}
    for j in range(2):
        doc['ab'[j]] = dict(extent=[29, 21] if not j else [33, 27], center=4 - 6 * j, rain=[[-12, 10], [14, 21], [53, 11]] if not j else [[-18, 25], [11, 11], [43, 19]], high=[0.95, 0.99], jet=[0.45, 0.735], title=['Early period', 'Late period'][j], labels=['Polar cell', 'Ferrel cell', 'Hadley cell', 'ITCZ', 'Storm tracks', 'Monsoon'])
    return doc


def draw_zonalCell(ax,d,i):
    drawing_board(ax,740,135)
    t=d["labels"];k=d["center"];scale=3.968
    def x(lon):return 370+scale*lon
    for j,sgn in enumerate((-1,1)):
        a=x(k+sgn*1.397);b=x(k+sgn*d["extent"][j]);c=x(68*sgn);z=x(90*sgn)
        y=32;h=72*d["high"][j];w=b-a
        soft_path(ax,[(a,y),(a,y+h*.581),(a-4*sgn,y+h),(a+.141*w,y+h),
               (a+.58*w,y+h),(b,y+h*.196),(b,y+4),(b,y-1),(a,y),(a,y)],"black",1.856)
        dark_tip(ax,[a,39],[a,93*d["high"][j]],"black",5.21)
        dark_tip(ax,[a+.319*w,y+.958*h],[a+.558*w,y+.814*h],"black",4.68)
        soft_path(ax,[(c,y),(c+11*sgn,y+38),(z,y+62),(z,y),(z,y-1),(c,y),(c,y)],"black",1.934)
        dark_tip(ax,[z,y+18],[z,31],"black",4.966)
        soft_path(ax,[(b-14*sgn,y+h*.561),(b+26*sgn,y+h*.917),(c-11*sgn,y+29),(c,y)],"#626262",1.337,"--")
        for n in np.linspace(.03,.96,12):
            v=c+n*(b-c)
            h2=19+32*np.sin(n*1.66)
            soft_path(ax,[(v,y),(v-7*sgn,y+14),(v+9*sgn,y+h2),(v-9*sgn,y+h2)],"#737373",.71,"--")
        wire(ax,[(b,y+62),(b+41*sgn,y+57)],"#656565",1.379,9.198,bend=-.1)
        plate_rect(ax,[b-6,y+h*.893-6,12,12],fc=blend("#343434",PAPER,d["jet"][j]),r=-1,lw=.914,z=4.424)
        sheet_note(ax,(z+c)/2,80,t[0],8.339)
        sheet_note(ax,(b+c)/2,97,t[1],8.648)
        sheet_note(ax,(a+b)/2,118,t[2],9.057)
        sheet_note(ax,(b+c)/2,6,t[4] if not i else t[5],8.137)
    for lon,drops in d["rain"]:
        u=x(lon);r=7.45+drops*.643
        for p,q,s in [(-.51,0,.587),(.206,.203,.642),(.729,.112,.409)]:
            plate_rect(ax,[u+(p-s)*r,63+q*r-.464*r,2*s*r,.828*r],fc="#00bcf8",ec="none",r=-1,z=3.122)
        for m in range(int(drops)//4):
            q=u-r*.72+m*6.92
            wire(ax,[(q,61),(q-16,35)],"#06b9f6",.682,0,"--",z=3.131)
    for j in range(2):
        left=x(-90+j*90);right=left+90*scale
        tinted_poly(ax,[(left,15),(right,15),(right,27),(left,27)],["#5445ee","#f94950"][j],["#f94950","#5445ee"][j],True)
    for lon in [-90,-30,0,30,90]:
        sheet_note(ax,x(lon),6,str(abs(lon))+"°"+("S" if lon<0 else "N" if lon>0 else ""),7.767)
    sheet_note(ax,x(k),118,t[3],8.573)
    sheet_note(ax,716,123,d["title"],11.745,b=True,ha="right")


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
    'zonalCell': draw_zonalCell,
}
EXAMPLE = sample_airCirculation
make_example = page_sample
render = page_render


if __name__ == "__main__":
    main()
