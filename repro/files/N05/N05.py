"""N05 · 连续组织界面与干预结果
独立示例 · B 部分接近。使用模拟数据，仅用于看画法。
Reference: https://www.nature.com/articles/s41467-026-69382-4/figures/1

python N05.py --data data.json --out figures --format svg pdf png
python N05.py --write-example copy.json
直接运行优先读取同目录 data.json。用 _style 改画布和主面板，固定颜色可在绘图函数中修改。
用 --panel a 单独导出一级面板。另核对整页共享图例、标注与跨面板连线。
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
ID = 'N05'
SEED = 5
PALETTE = ['#065682', '#EAD0CD', '#B3AAE1', '#5B232B']
SIZE = (10.51, 8.38)
PANELS = [
    ('a', 'surfaceRoute', (0.009, 0.033, 0.982, 0.956)),
]
MARKS = [[]]
DESIGN = {}


def color(i):
    return PALETTE[i % len(PALETTE)]


def blend(a, b=PAPER, t=.5):
    return (1 - t) * np.array(colors.to_rgb(a)) + t * np.array(colors.to_rgb(b))


def names(n, stem=""):
    return [stem + (chr(65 + i) if i < 26 else str(i + 1)) for i in range(n)]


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


# 面板的相对位置和基础版式可在 JSON 中修改。局部间距、字距和固定色在对应绘图函数里。
_ORIGINAL_SIZE, _ORIGINAL_PANELS = SIZE, list(PANELS)
_ORIGINAL_STYLE, _ORIGINAL_PALETTE = dict(STYLE), list(PALETTE)

def _before_panel(fig):
    return tuple(map(len,(fig.axes,fig.texts,fig.legends,fig.artists,fig.patches,fig.lines,fig.images)))

def _panel_groups(fig):
    return (fig.axes,fig.texts,fig.legends,fig.artists,fig.patches,fig.lines,fig.images)

def _tag_panel(fig,start,key):
    """SVG 中保留图号及面板组名，包含该面板派生的子图和手写标注。"""
    def tag(obj,part):
        obj._gallery_key=key
        obj.set_gid(ID+'-'+key+'-'+part)
        for idx,child in enumerate(getattr(obj,'child_axes',[])):
            tag(child,part+'-detail'+str(idx+1))
    for kind,n,group in zip(('axis','label','key','element','patch','line','image'),start,_panel_groups(fig)):
        for j,obj in enumerate(group[n:]):tag(obj,kind+str(j+1))

def _letter(index,x,y,top_down=False):
    _,_,(x0,y0,_,h0)=_ORIGINAL_PANELS[index]
    _,_,(x1,y1,_,h1)=PANELS[index]
    return x+(x1-x0), y+(-1 if top_down else 1)*((y1+h1)-(y0+h0))

def _isolate(fig,key,demo):
    """收起其余面板。共享图例、跨面板引线与跨图注释请回看整页。"""
    from matplotlib.backends.backend_agg import FigureCanvasAgg
    from matplotlib.transforms import Bbox
    from matplotlib.axes import Axes
    keep=[]
    for group in _panel_groups(fig):
        for obj in group:
            if getattr(obj,'_gallery_key',None)==key:
                if obj.get_visible():keep.append(obj)
            else:obj.set_visible(False)
    canvas=FigureCanvasAgg(fig)
    canvas.draw()
    renderer=canvas.get_renderer()
    boxes=[]
    for obj in keep:
        bounds=obj.get_tightbbox(renderer)
        if bounds is not None and np.isfinite(bounds.extents).all() and (bounds.width>0 or bounds.height>0):
            boxes.append(bounds.transformed(fig.dpi_scale_trans.inverted()))
    if not boxes:raise ValueError('面板没有可见元素 '+key)
    box=Bbox.union(boxes)
    if max(box.width,box.height)>48:raise ValueError('面板有远离画布的对象，请检查外置标签')
    crop=Bbox.from_extents(box.x0-.055,box.y0-(.179 if demo else .066),box.x1+.055,box.y1+.071)
    if demo:
        fig.text(box.x1/SIZE[0],(crop.y0+.022)/SIZE[1],ID+"   /   DEMO DATA",ha="right",va="bottom",
                 fontsize=6,color="#596b77")
    return crop


def configure(spec):
    """版式参数只在本次程序内生效。面板坐标用左下为原点的相对值。"""
    global SIZE, PALETTE, PANELS
    SIZE, PALETTE, PANELS = _ORIGINAL_SIZE, list(_ORIGINAL_PALETTE), list(_ORIGINAL_PANELS)
    STYLE.update(_ORIGINAL_STYLE)
    cfg = spec.get("_style", {})
    if not isinstance(cfg,dict):raise ValueError("_style 必须是对象")
    forbidden = set(cfg) - {"canvas_in", "panels", "palette", "font_family", "axis_pt"}
    if forbidden:
        raise ValueError("未知版式字段 " + ", ".join(sorted(forbidden)))
    def numbers(v, n):
        return (isinstance(v, (list, tuple)) and len(v) == n
                and all(type(x) in (int, float) and np.isfinite(x) for x in v))
    if "canvas_in" in cfg:
        x = cfg["canvas_in"]
        if not numbers(x, 2) or min(x) < 1 or max(x) > 32:
            raise ValueError("canvas_in 应给出 1 至 32 英寸的宽和高")
        SIZE = tuple(x)
    if "palette" in cfg:
        cols = cfg["palette"]
        if not isinstance(cols, list) or len(cols) < len(PALETTE) or not all(colors.is_color_like(c) for c in cols):
            raise ValueError("palette 需提供不短于原色板的有效颜色列表")
        PALETTE = list(cols)
    if "font_family" in cfg:
        family = cfg["font_family"]
        if not isinstance(family, list) or not family or not all(isinstance(v,str) and v.strip() for v in family):
            raise ValueError("font_family 请给字体名列表")
        STYLE["font.family"] = family
    if "axis_pt" in cfg:
        v = cfg["axis_pt"]
        if type(v) not in (float, int) or not 0 < v <= 8:
            raise ValueError("axis_pt 超过范围")
        STYLE["axes.linewidth"] = v
    positions = cfg.get("panels", {})
    if not isinstance(positions, dict) or set(positions) - {p[0] for p in PANELS}:
        raise ValueError("panels 面板键与当前图不符")
    for key, box in positions.items():
        if (not numbers(box, 4) or min(box[:2]) < 0 or min(box[2:]) <= 0
                or box[0]+box[2] > 1.00001 or box[1]+box[3] > 1.00001):
            raise ValueError(key + " 应为画布内的 [左, 下, 宽, 高]")
    PANELS = [(k, t, tuple(positions.get(k, box))) for k, t, box in PANELS]
    if type(spec.get("_demo")) is not bool:
        raise ValueError("保留布尔型 _demo。仅在全部换为自己的数据后才设为 false")
    if not spec["_demo"] and spec.get("_case"):
        raise ValueError("练习输入不能作为正式数据，请完整换数并移除 _case")
    if spec.get("_figure", ID) != ID:
        raise ValueError("输入与图号不符")
    missing = [k for k, _, _ in PANELS if not isinstance(spec.get(k), dict)]
    if missing:
        raise ValueError("缺少面板或其格式有误 " + ", ".join(missing))
    json.dumps(spec, default=normalise, allow_nan=False)


def editable_example():
    d = make_example()
    return {"_figure":ID, "_style":{"canvas_in":list(SIZE), "panels":{k:list(b) for k,t,b in PANELS},
                                  "palette":list(PALETTE), "font_family":STYLE["font.family"],
                                  "axis_pt":STYLE["axes.linewidth"]}, **d}


def main():
    p = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    choice = p.add_mutually_exclusive_group()
    choice.add_argument("--write-example", type=Path, help="导出完整示例及可编辑参数，保留已有文件")
    choice.add_argument("--data", type=Path, help="改图用 JSON，素材相对该文件定位")
    p.add_argument("--out", type=Path, default=Path("figures"))
    p.add_argument("--format", choices=("svg","pdf","png"), nargs="+", default=["svg","pdf","png"])
    p.add_argument("--dpi", type=int, default=300)
    p.add_argument("--panel", help="单独输出一级面板，隐藏其余面板，检查共享图例")
    args = p.parse_args()
    if args.write_example:
        with args.write_example.open("x", encoding="utf-8") as f:
            json.dump(editable_example(), f, default=normalise, ensure_ascii=False, indent=2, allow_nan=False)
        return
    if not 48 <= args.dpi <= 1200:
        p.error("dpi 应在 48 至 1200 之间")
    data = args.data
    if not data:
        default = Path(__file__).resolve().with_name("data.json")
        data = default if default.is_file() else None
    spec = json.loads(data.read_text("utf-8-sig")) if data else editable_example()
    root = data.parent if data else Path(".")
    configure(spec)
    suffix = "_trial" if spec.get("_case") else "_demo" if spec["_demo"] else ""
    stem = ID + suffix
    crop = None
    if args.panel:
        rect = next((rect for k, t, rect in PANELS if k == args.panel), None)
        if rect is None:
            p.error("可选面板 " + ", ".join(k for k,t,r in PANELS))
        stem += "_panel_" + args.panel
    args.out.mkdir(parents=True,exist_ok=True)
    with rc_context({**STYLE, "svg.hashsalt":ID}):
        fig = render(spec,root)
        if args.panel:
            crop = _isolate(fig, args.panel, spec["_demo"])
        for ext in args.format:
            dest = args.out/(stem+"."+ext)
            meta = {"Creator":None, "Date":None} if ext=="svg" else (
                {"Creator":None, "Producer":None, "CreationDate":None} if ext=="pdf" else {"Software":None})
            fig.savefig(dest,dpi=args.dpi,bbox_inches=crop,metadata=meta)
            print(dest)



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


def light_orb(ax,x,y,r,c,ry=None,edge=None,z=3,steps=5):
    if ry is None:ry=r
    for j in range(steps):
        q=j/steps
        ax.add_patch(patches.Ellipse((x-.229*r*q,y+.314*ry*q),2*r*(1-.813*q),2*ry*(1-.813*q),
                    ec=(edge if edge is not None else blend(c,INK,.31)) if j==0 else "none",lw=.354,fc=blend(c,PAPER,.835*q**1.74),
                    zorder=z+.012*j))


def ruffle_disc(ax,x,y,r,c,n=9,amp=.113,ratio=1,ec=None,z=1.2):
    t=np.linspace(0,2*np.pi,141)
    f=r*(1+amp*(np.cos(n*t+.7)+.61*np.cos(5*t)))
    v=np.c_[f*np.cos(t),ratio*f*np.sin(t)]
    for j in range(6):
        q=j*.14
        shape_fill(ax,v*(1-q)+[x,y],blend(c,PAPER,.874*q),ec if ec is not None and not j else "none",.48,z+.036*j)


def soft_path(ax,p,c=INK,lw=1,ls="-",z=2,fc="none"):
    n=(len(p)-1)//3
    if not n or len(p)!=3*n+1:raise ValueError("三次曲线每段需两控制点和终点")
    b=patches.PathPatch(Shape(p,[Shape.MOVETO]+[Shape.CURVE4]*3*n),fc=fc,ec=c,lw=lw,ls=ls,zorder=z,capstyle="round")
    ax.add_patch(b)
    return b


def dotted_ring(ax,x,y,r,n,tone,dot=2,ec=INK,lw=.22,z=3,turn=0):
    v=axis_poly(ax,x,y,r,int(n),turn)
    t=np.linspace(0,2*np.pi,14)
    from matplotlib.collections import PolyCollection
    poly=PolyCollection(v[:,None,:]+dot*np.c_[np.cos(t),np.sin(t)][None,:,:],facecolors=tone,
                     edgecolors=ec,linewidths=lw,zorder=z)
    ax.add_collection(poly)
    return v


def small_vial(ax,x,y,r,c):
    shape_fill(ax,[(x-r,y+r*1.4),(x-r*.78,y-r),(x,y-1.83*r),(x+r*.78,y-r),(x+r,y+r*1.4)],"#e1e6eb","#829ba4",.6)
    shape_fill(ax,[(x-r*.78,y+.36*r),(x-r*.58,y-r),(x,y-1.66*r),(x+r*.58,y-r),(x+r*.78,y+.36*r)],c,z=2.12)
    plate_rect(ax,[x-r*1.12,y+r*1.24,2.24*r,.513*r],fc="#b6bfc7",ec="#8e9096",lw=.536,r=.09*r,z=2.223)
    wire(ax,[[x-.51*r,y+r],[x-.39*r,y-.78*r]],PAPER,1.05,0,alpha=.633)


def small_mammal(ax,x,y,r,c="#484449",z=2):
    def q(v):return np.array(v)*r+[x,y]
    soft_path(ax,q([(1,0),(1.89,-.08),(1.86,-.56),(.69,-.58)]),"#c07d6e",1.231,z=z)
    soft_path(ax,q([(-1.03,.023),(-.66,.437),(-.43,.586),(.018,.521),(.695,.62),(1.05,.3),(1.04,-.14),
                   (.49,-.085),(-.46,-.21),(-1.03,.023)]),blend(c,INK,.235),.517,z=z+.05,fc=c)
    for k in [-.31,.59]:wire(ax,q([(k,.028),(k-.106,-.2),(k-.209,-.22)]),"#bb988b",1.252,0,z=z+.185)
    light_orb(ax,x-.483*r,y+.418*r,.132*r,"#cb9180",ry=.188*r,z=z+.31)
    light_orb(ax,x-.722*r,y+.156*r,.053*r,INK,z=z+.39)


def sample_surfaceRoute(rng):
    return dict(a=dict(inputs=['Discs', 'Fraction', 'Unit A', 'Core A', 'Input', 'Plates', 'Unit B', 'Connector', 'Group B', 'Packed unit'], titles=['Boundary', 'Focus', 'Output', 'Local response', 'Secondary process', 'Retention', 'Outcomes', 'Transfer', 'Flow'], labels=['T₁', 'T₂', 'T₃', 'T₄', 'R₁', 'R₂', 'R₃', 'R₄'], count=19, flip=[1, -1, 1, -1], flow=rng.uniform(24, 451, 19), links=[0.3, 0.28, 0.29, 0.31], volume=[8, 7, 6, 5], focus=221))


def delivery_badge(ax,x,y,r,n=6,z=3):
    light_orb(ax,x,y,r,"#fabcb6",z=z)
    dotted_ring(ax,x,y,.893*r,20,"#b7ddff",r*.125,ec="#3a87c8",z=z+.1)
    dotted_ring(ax,x,y,.594*r,12,"#ffddd3",r*.19,ec="#db918b",z=z+.21)
    dotted_ring(ax,x,y,.28*r,6,"#bbdaf4",r*.187,ec="#4a8ec6",z=z+.25)
    for p in axis_poly(ax,x,y,r,n,10):
        q=(p-[x,y])/r
        wire(ax,[p,p+.241*r*q],"#21a797",.826,0,z=z+.31)
        for j in [-1,1]:
            f=q+.897*j*np.array([-q[1],q[0]])
            wire(ax,[p+.201*r*q,p+.201*r*q+.166*r*f],"#21a797",.751,0,z=z+.46)


def stacked_discs(ax,x,y,r,c,nrow,ncol,spread=.92):
    for k in range(nrow):
        for h in range(ncol):
            u=x+(h-(ncol-1)*.5+.5*(k%2))*r*1.722
            v=y+(k-(nrow-1)*.5)*r*1.532
            light_orb(ax,u,v,r*spread,blend(c,PAPER,.521),z=2.01+k*.118)
            light_orb(ax,u,v,r*spread*.438,c,z=2.092+k*.118)


def draw_surfaceRoute(ax,d,i):
    drawing_board(ax,675,516)
    blue=color(0);burg=color(3);rose="#ef8787";teal="#69c4b1"
    for x,y,k in [(37,484,0),(108,484,1),(179,484,2),(298,484,3),(29,410,4),(104,410,5),
                  (179,410,6),(250,410,7),(392,410,8),(505,454,9)]:
        if k==0:
            light_orb(ax,x,y,24,"#b1c9e5",13)
            dotted_ring(ax,x,y,9,14,"#c5e4f5",3.515,"#8eb7d6",z=3.7)
        elif k in [1,4]:small_vial(ax,x,y,8,"#a7c6d5" if k==1 else "#ab2d2d")
        elif k in [2,3,5,6]:
            for u,v in axis_poly(ax,x,y,14,3,90):
                if k==5:ruffle_disc(ax,u,v,6,"#f0a383",6,.456)
                elif k==3:delivery_badge(ax,u,v,7,0)
                else:light_orb(ax,u,v,7.13,rose if k==6 else "#86bbf0")
        elif k==9:delivery_badge(ax,x,y,24,7)
        else:
            wire(ax,[[x-8,y+10],[x,y],[x+8,y+10]],teal,2.6,0)
            wire(ax,[[x,y],[x,y-10],[x+19,y-10]],teal,1.98,0)
        sheet_note(ax,x,y-31 if k!=9 else y-42,d["inputs"][k],9.13)
    for y in [410,484]:
        for x in [61,129]:wire(ax,[[x,y],[x+26,y]],blue,1.13,8.3)
    wire(ax,[[202,410],[228,410],[228,484],[271,484]],blue,1.33,9.26)
    wire(ax,[[202,484],[233,484]],blue,1.26,0)
    for x,y,w in [(323,484,40),(277,410,92)]:wire(ax,[[x,y],[x+w,y]],blue,1.159,8.6)
    delivery_badge(ax,394,484,20,4)
    for a,j in [(498,-1),(421,1)]:wire(ax,[[420,481 if j<0 else 415],[470,454]],blue,1.253,8.37,bend=.229*j)
    for j,r in enumerate(d["volume"]):delivery_badge(ax,566+j*28,483-7.56*j,r,4)
    small_mammal(ax,589,399,41.2)
    wire(ax,[[534,452],[645,423]],blue,1.338,10.31,bend=-.226)
    for x,w in [(1,471),(489,184)]:plate_rect(ax,[x,1,w,354],fc="#fffdfb",ec="#cfb9ad",lw=.647,z=.31)
    plate_rect(ax,[255,61,207,197],fc=PAPER,ec="#d6cfcb",r=13,lw=1.19,z=.61)
    x0=d["focus"]
    for lo,hi,n in [(1,472,d["count"]),(489,673,8)]:
        for j in range(n):
            x=lo+j*(hi-lo)/n;w=(hi-lo)/n
            c="#efcfbf" if j%9<6 else "#edc3c8"
            plate_rect(ax,[x+1,286,w-2,29],fc=blend(c,PAPER,.266),ec=c,r=6,lw=.5,z=1.023)
            light_orb(ax,x+w*.5,296,5.71,blend(c,burg,.147),z=1.34)
            for u in np.linspace(x+3,x+w-3,7):wire(ax,[[u,314],[u,320+2.21*np.sin(u)]],c,1.412,0,z=1.829)
    stacked_discs(ax,x0+16,302,15.5,"#c98778",2,5)
    sheet_note(ax,13,343,d["titles"][0],8.32,ha="left")
    sheet_note(ax,99,343,d["titles"][1],10.65,burg,True)
    sheet_note(ax,242,343,d["titles"][2],10.65,burg,True)
    wire(ax,[[133,343],[203,343]],burg,.97,9)
    for x in [39,73,114,133,511,547,612,643]:small_rod(ax,x,326+np.sin(x)*4,7.36,teal if x%2 else rose)
    for j in range(4):
        x=30+j%2*62;y=205-56*(j//2)
        t=d["flip"][j];c="#dc254b" if t>0 else "#28765a"
        light_orb(ax,x,y,15,[rose,color(2),color(2),"#ff956b"][j])
        sheet_note(ax,x,y-23,d["labels"][j],9.63)
        wire(ax,[[x+21,y-10*t],[x+21,y+10*t]],c,1.14,6.46)
        for k in range(3):
            light_orb(ax,x-12+k*11 if j<2 else 92+k*11,y+32 if j<2 else y-58,3.189,[rose,teal,color(2)][k])
    ruffle_disc(ax,43,96,17,rose,8,.367)
    wire(ax,[[130,333],[174,279]],burg,1.286,10.8,bend=-.253)
    for x in [160,197,568,624]:ruffle_disc(ax,x,235 if x<400 else 112,15,"#ec9a5e",6,.635,.64,"#dd9252")
    for j,(x,y,r) in enumerate([(172,162,23),(184,88,12),(170,59,8)]):delivery_badge(ax,x,y,r,6)
    for x,y in [(198,164),(193,146)]:wire(ax,[[x,y],[255,y+(39 if y>150 else -33)]],blue,1.2,8.5,bend=-.37 if y>150 else .25)
    sheet_note(ax,357,270,d["titles"][3],10.67,b=True)
    for j,y in enumerate([215,139]):
        sheet_note(ax,357,y+25,d["titles"][4+j],9.116,b=True)
        for k,x in enumerate([285,360,425]):
            if not k:ruffle_disc(ax,x,y-7,14,"#77c9b7" if not j else rose,9,.31)
            else:
                light_orb(ax,x,y-7,15,[color(2),"#ef9aaa"][k-1])
                sheet_note(ax,x,y-30,d["labels"][4+j*2+k-1],8.65)
                wire(ax,[[x-53 if k==1 else x-49,y-7],[x-19,y-7]],blue,1+1.8*d["links"][j*2+k-1],7.165)
                if k==2:sheet_note(ax,x-34,y-6,"×",13.5,"#d71b29",True)
    for j,y in enumerate([342,271,202,147]):
        sheet_note(ax,581,y,d["titles"][[2,6,5,7][j]],9.774,b=True)
    for j,x in enumerate([513,551,599,639]):
        if j%2:light_orb(ax,x,174,13.75,[color(2),rose][j//2])
        else:ruffle_disc(ax,x,174,14.217,"#f09e7a",7,.434)
    for j in range(3):
        for k in range(7-2*j):light_orb(ax,547+9*k+9*j,244-j*9,3.148,[rose,teal,color(2)][(k+j)%3])
    stacked_discs(ax,600,48,13.46,"#da8a82",2,3)
    for j,y in enumerate([37,112]):
        wire(ax,[[502,y],[544,y]],burg,1.42,0)
        wire(ax,[[544,y-7],[544,y+7]],burg,2,0)
    wire(ax,[[470,166],[488,166]],"#1fb63e",3.11,13.1)
    def value(x):return 32-10*np.sin(x/69)
    xs=np.linspace(3,470,98)
    ax.fill_between(xs,value(xs)-14,value(xs)+14,fc="#f8c7c9",ec="#e58686",lw=.78,zorder=1.36)
    for j,x in enumerate(d["flow"]):
        if j%2:delivery_badge(ax,x,value(x)+7*np.sin(x),4.08,3)
        else:light_orb(ax,x,value(x)+6*np.sin(x),5.403,"#e97d6b",3.238)
    sheet_note(ax,368,12,d["titles"][8],8.56)


def small_rod(ax,x,y,r,c,side=1,z=2):
    for j in (-1,0,1):
        p=x+side*r
        soft_path(ax,[(p,y),(p+side*4,y+j*5),(p+side*10,y-j*2),(p+side*13,y+j*5)],c,.526,z=z)
    light_orb(ax,x,y,r,c,ry=r*.339,z=z+.1)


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
            start=_before_panel(fig)
            d=page_data(spec,i,root)
            ax=fig.add_axes(rect,projection=DESIGN.get("proj",{}).get(kind))
            page_paint(ax,d,i)
            if MARKS[i]:
                x,y,*label=MARKS[i]
                x,y=_letter(i,x,y)
                default=label[0] if label else key.upper() if ID.startswith("S") else key
                fig.text(x,y,d.get("panel_label",default),fontsize=d.get("letter_size",DESIGN.get('letter',10)),
                         va="top",weight="bold",color=DESIGN.get('letter_color',INK))
            _tag_panel(fig,start,key)
        if DESIGN.get("same_y"):
            limits=np.array([ax.get_ylim() for ax in fig.axes]);lo,hi=limits.min(),limits.max()
            for a in fig.axes:a.set_ylim(lo,hi)
        if demo:
            fig.text(.99,.036/SIZE[1],ID+"   /   "+"DEMO DATA",
                     ha="right",va="bottom",color="#596b77",fontsize=DESIGN.get("foot",6.2))
        return fig


DRAW = {
    'surfaceRoute': draw_surfaceRoute,
}
EXAMPLE = sample_surfaceRoute
make_example = page_sample
render = page_render


if __name__ == "__main__":
    main()
