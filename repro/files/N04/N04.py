"""N04 · 制备到细胞内部的跨尺度剖面
独立示例 · B 部分接近。使用模拟数据，仅用于看画法。
Reference: https://www.nature.com/articles/s41467-026-68636-5/figures/1

python N04.py --data data.json --out figures --format svg pdf png
python N04.py --write-example copy.json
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
ID = 'N04'
SEED = 4
PALETTE = ['#DFD4F4', '#BAE3F7', '#678BC8', '#F0FB6D']
SIZE = (8.63, 8.85)
PANELS = [
    ('a', 'envelope', (0.014, 0.028, 0.973, 0.96)),
]
MARKS = [[]]
DESIGN = {}


def color(i):
    return PALETTE[i % len(PALETTE)]


def blend(a, b=PAPER, t=.5):
    return (1 - t) * np.array(colors.to_rgb(a)) + t * np.array(colors.to_rgb(b))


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


def specimen_outline(ax,x,y,r,tone,stretch=1,az=0,irreg=.04,n=74,z=1.245):
    t=np.linspace(0,2*np.pi,220)
    v=1+irreg*(np.sin(3*t+az)+np.cos(4*t-az)*.62)
    xy=np.c_[np.cos(t)*v,np.sin(t)*stretch*v]
    for j in range(12):shape_fill(ax,xy*r*(1-j*.081)+[x,y],blend(tone,PAPER,.52+j*.036),z=z+j*.012)
    u=axis_poly(ax,0,0,1,n,0)
    t=np.arctan2(u[:,1],u[:,0]);v=1+irreg*(np.sin(3*t+az)+np.cos(4*t-az)*.62)
    u=u*v[:,None]*[1,stretch]
    from matplotlib.collections import LineCollection,PolyCollection
    t=np.linspace(0,2*np.pi,14)
    for j,c in enumerate([tone,blend(tone,"#6846d3",.42)]):
        centers=u*(r*(.946+j*.048))+[x,y]
        if not j:ax.add_collection(LineCollection(np.stack([centers,u*r*1.031+[x,y]],axis=1),colors=tone,lw=1.07,zorder=z+.357))
        for k in range(3):
            radius=r*(.771-k*.236)*np.pi/n
            p=(centers+[-.198*k*radius,.288*k*radius])[:,None,:]+radius*np.c_[np.cos(t),np.sin(t)][None,:,:]
            ax.add_collection(PolyCollection(p,facecolors=blend(c,PAPER,.32*k),edgecolors=blend(c,INK,.26) if not k else "none",
                                            lw=.217,zorder=z+.432+.015*k))


def pointer_arc(ax,start,end,bend=.3,c="#839ed2",size=8,z=3,lw=1.67,back="#f4f9ff"):
    for t,col,width in [(0,back,lw*1.77),(1,c,lw)]:
        ax.add_patch(patches.FancyArrowPatch(start,end,connectionstyle=f"arc3,rad={bend}",
            arrowstyle="Simple,head_length=6,head_width=5,tail_width=0.88",mutation_scale=size/6.31,
            color=col,lw=width*.296,zorder=z+t*.04))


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


def sample_envelope(rng):
    return dict(a=dict(inputs=['Carrier', 'Dispersion', 'Envelope', 'Enclosed unit', 'Fragments', 'Assembly'], steps=['Isolate', 'Separate', 'Combine', 'Mix', 'Disperse'], chamber=['Inlet', 'Release', 'Link', 'Unit R', 'Unit N', 'Relays', 'Load', 'Exchange', 'Outlet'], routes=[1, 0, -1, 1, -1], endpoints=['Group I', 'Group II', 'Next unit', 'Route A', 'Route B'], bits=[rng.uniform(-1, 1, 17) for j in range(3)], membranes=[82, 125], size=177, tag='Model'))


def plate_column(ax,x,y,w,h,tone,n,hot):
    for j in range(20):
        t=j/20
        plate_rect(ax,[x,y+h*t,w,h*.057],fc=blend(tone,PAPER,.732*np.sin(np.pi*t)),ec="none",z=1)
    for sign in [0,1]:
        u=y+sign*h
        wire(ax,[[x-5,u],[x+w+4,u]],"#cf494a",1.4,0,z=2)
        for k in range(n):
            light_orb(ax,x+w*(k+.43)/n,u+(1-2*sign)*4.19,2.55,"#477ac6" if k in hot else "#e4727e",z=2.08)
    light_orb(ax,x+w,y+.5*h,4.17,blend(tone,INK,.447),ry=.49*h,z=2.168)


def draw_envelope(ax,d,i):
    drawing_board(ax,640,640)
    blue="#749bdb";purple="#9652c3";cyan="#4aaeff"
    for j in range(61):
        a=j/61
        plate_rect(ax,[0,a*640,640,11.31],fc=blend(color(0),"#dbf6ff",a),ec="none",z=.1)
    for p in ([(434,640),(471,525),(536,516),(468,482),(440,411),(474,516)],
              [(91,266),(265,353),(215,45),(106,77)],[(80,288),(20,226),(133,227)]):
        shape_fill(ax,p,blend(blue,PAPER,.479),z=.55,alpha=.652)
    ruffle_disc(ax,62,581,29,"#ae9ae0",7,.064,1,blue)
    soft_path(ax,[(47,576),(48,602),(77,595),(74,573)],"#8765ac",5.2)
    small_vial(ax,212,582,17.4,cyan)
    for u,a in enumerate([65,133,235,326,16]):
        x,y=axis_poly(ax,390,583,24,5,18)[u]
        ax.add_patch(patches.Wedge((x,y),13.59,a,a+151,fc="#ba82e4",ec=blue,width=9,zorder=2.8,lw=.369))
    for x,y,k in [(355,444,0),(578,524,1),(232,345,2)]:
        r=[36.15,40.42,22.8][k]
        specimen_outline(ax,x,y,r,cyan if not k else purple,irreg=.024,n=38)
        specimen_outline(ax,x,y,r*.723,blue,n=24)
        for a in d["bits"][k]:light_orb(ax,x+a*r*.56,y+np.sin(16*a)*r*.342,r*.097,"#e7ac16",z=3.08,steps=3)
    for x,y,u,w,k in [(100,581,181,581,0),(247,581,338,581,1),(463,516,526,516,2),(112,448,308,448,3)]:
        pointer_arc(ax,(x,y),(u,w),0,blue,11)
        sheet_note(ax,(x+u)*.5,y+(18 if k!=2 else 20),d["steps"][k],8.6,b=True)
    for j,(x,y) in enumerate([(62,535),(212,535),(393,535),(578,467),(62,399),(355,398)]):sheet_note(ax,x,y,d["inputs"][j],8.71,b=True)
    sheet_note(ax,209,433,d["steps"][4],8.36,b=True)
    for j in range(2):
        x,y=57+j*9,491-36*j
        shape_fill(ax,axis_poly(ax,x,y,14,6,30),"none",INK,.72)
        wire(ax,[[x-27,y-15],[x-12,y-7],[x+13,y+6],[x+22,y+13]],INK,.514,0)
    for x in [45,60,75]:light_orb(ax,x,423+8*np.sin(x),3.51,"#e5bd19")
    wire(ax,[[98,503],[109,503],[109,416],[98,416]],blue,1.675,0)
    small_mammal(ax,67,310,42,"#ded9da")
    sheet_note(ax,60,277,d["tag"],8.63,b=True)
    wire(ax,[[145,351],[118,286]],blue,1.747,0)
    wire(ax,[[137,333],[128,309]],"#a8a9b6",5.76,0)
    for j in [0,1]:
        y=54+j*134
        plate_column(ax,17,y,107,45,"#cd7a66",11,[j,2+j,8,10])
        if not j:
            for u in d["bits"][1]:light_orb(ax,67+u*39,y+22+13*np.cos(18*u),3.24,"#7872cd")
    pointer_arc(ax,(74,174),(74,120),0,blue,17)
    x0,y0=339,208
    for j,n in enumerate(d["membranes"]):
        specimen_outline(ax,x0,y0,d["size"]*(1-.037*j),["#5989e9","#50bcfb"][j],.989,.763,.039,n,.84+j*.612)
    pairs=[(250,291),(270,217),(333,304),(374,165),(339,99),(428,269),(315,85),(397,137),(443,200)]
    for j,(x,y) in enumerate(pairs):
        c=[cyan,"#f1884a",purple,"#9268be",cyan,purple,"#ed6528","#498ed7","#c77bd9"][j]
        if j in [0,5]:specimen_outline(ax,x,y,17,c,n=22,z=2.13)
        elif j in [3,4]:
            for k in range(7):soft_path(ax,[(x-53+k*10,y-17),(x-22+k*10,y+56),(x-38+k*10,y-31),(x+1+k*10,y+22)],blend(c,PAPER,.37),3.723,z=2.24)
        elif j in [1,6]:ruffle_disc(ax,x,y,16,c,12,.291,.737,z=2.287)
        else:light_orb(ax,x,y,19,c,ry=11.06,z=2.329)
        sheet_note(ax,x,y+(26 if j in [0,4,5] else -23 if j in [1,7] else 1),d["chamber"][j],8.017,b=True,z=5.16)
    for a,b in [(0,1),(1,3),(3,4),(3,8),(8,5),(8,7),(2,5),(7,4)]:
        p,q=np.array(pairs[a]),np.array(pairs[b])
        pointer_arc(ax,p+.273*(q-p),q+.267*(p-q),-.247,PAPER,8,3.526,1.24,blue)
    for x,y,t in [(341,250,"R₁"),(384,273,"R₂"),(359,205,"R₃"),(280,273,"R₄")]:
        light_orb(ax,x,y,14,"#d158be",8.8,z=3.15)
        sheet_note(ax,x,y,t,8.21,b=True)
        sheet_note(ax,x+20,y,"↓",11.4,"#a77d00",True)
    for a,b in [([296,269],[326,249]),([342,238],[353,215]),([354,285],[379,281]),([354,246],[381,260])]:
        pointer_arc(ax,a,b,-.22,PAPER,8,3.246,1.23,blue)
    for j in range(2):
        a=np.linspace(0,2*np.pi,38)
        wire(ax,np.c_[435+9*np.cos(a+np.pi*j),148+a*5],"#d07dec" if j else "#d6ad0f",1.16,0,z=2.828)
    for u in d["bits"][0]:light_orb(ax,227+u*22,243+np.cos(11*u)*26,3.61,"#fbd328")
    points=[[587,329],[573,245],[591,161],[531,59],[601,58]]
    for j,((x,y),t) in enumerate(zip(points,d["routes"])):
        ruffle_disc(ax,x,y,14,["#a4ce6e",purple,"#9dc873",purple,"#ef7683"][j],8,.144 if j<2 else .51)
        sheet_note(ax,x,y-28,d["endpoints"][j],8.24,b=True)
        if t:
            sheet_note(ax,x+27,y,"↑" if t>0 else "↓",12.73,"#9d7700",True)
        if j:
            p=np.array(points[min(j-1,2)]);q=np.array([x,y])
            pointer_arc(ax,p+.296*(q-p),p+.729*(q-p),-.225,blue)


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
    'envelope': draw_envelope,
}
EXAMPLE = sample_envelope
make_example = page_sample
render = page_render


if __name__ == "__main__":
    main()
