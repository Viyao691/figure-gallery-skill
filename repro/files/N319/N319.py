"""N319 · 集光装置与能量传输回路
独立示例 · B 部分接近。使用模拟数据，仅用于看画法。
Reference: https://www.nature.com/articles/s41560-023-01247-2/figures/1

python N319.py --data data.json --out figures --format svg pdf png
python N319.py --write-example copy.json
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
ID = 'N319'
SEED = 319
PALETTE = ['#DBEDF4', '#B36C5B', '#A6D599', '#95A4D3']
SIZE = (10.727, 10.494)
PANELS = [
    ('a', 'collectorPlan', (0.009, 0.414, 0.978, 0.567)),
    ('b', 'returnLoop', (0.011, 0.035, 0.978, 0.354)),
]
MARKS = [[0.007, 0.998], [0.009, 0.402, 'c']]
DESIGN = {}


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


def soft_path(ax,p,c=INK,lw=1,ls="-",z=2,fc="none"):
    n=(len(p)-1)//3
    if not n or len(p)!=3*n+1:raise ValueError("三次曲线每段需两控制点和终点")
    b=patches.PathPatch(Shape(p,[Shape.MOVETO]+[Shape.CURVE4]*3*n),fc=fc,ec=c,lw=lw,ls=ls,zorder=z,capstyle="round")
    ax.add_patch(b)
    return b


def prism_house(ax,x,y,w,h,c,roof=None,z=3,windows=False):
    v=.346*w;g=.224*w
    plate_rect(ax,[x-w/2,y,w,h],fc=c,ec="none",z=z)
    shape_fill(ax,[(x+w/2,y),(x+w/2+v,y+g),(x+w/2+v,y+h+g),(x+w/2,y+h)],blend(c,INK,.31),z=z+.033)
    shape_fill(ax,[(x-w/2,y+h),(x-w/2+v,y+h+g),(x+w/2+v,y+h+g),(x+w/2,y+h)],roof or blend(c,PAPER,.62),z=z+.056)
    if windows:
        for k in np.arange(.4,h/w,.38):
            for j in [-.29,0,.29]:
                plate_rect(ax,[x+(j-.09)*w,y+k*w-.17*w,.157*w,.194*w],fc=blend(c,INK,.42),ec="none",z=z+.031)


def tiny_walker(ax,x,y,r,c,z=4,bike=False):
    if bike:
        for k in [-1,1]:plate_rect(ax,[x+k*.41*r-r*.278,y-.25*r,r*.527,r*.57],fc="none",ec=INK,r=-1,lw=.723,z=z)
        wire(ax,np.array([[-.4,0],[0,0],[.24,.41],[-.13,.38],[-.4,0]])*r+[x,y],"#e9ba3c",1.52,0,z=z)
    for j in (-1,1):
        wire(ax,np.array([[0,.575],[j*.162,.304],[j*.18+.086,0]])*r+[x,y],"#4c6175",r*.141,0,z=z+.06)
        wire(ax,np.array([[0,.94],[j*.139,.776],[j*.219+.057,.53]])*r+[x,y],"#ebaf71",r*.091,0,z=z+.19)
    plate_rect(ax,[x-.142*r,y+.469*r,.288*r,.566*r],fc=c,ec="none",r=r*.147,z=z+.31)
    light_orb(ax,x,y+r*1.123,r*.162,"#dd946a",z=z+.45)
    ax.add_patch(patches.Wedge((x,y+r*1.124),r*.171,24,222,fc="#683b2c",ec="none",zorder=z+.52))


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


def sample_collectorPlan(rng):
    tags = ['Concentrating dish', 'Receiver', 'Storage', 'Supply', 'Pump', 'Modules', 'Switchboard', 'Power', 'Scale', 'Housing', 'Frame', 'Sensor']
    lower = ['Feed tank', 'Pump', 'Filter', 'Reflector', 'Integrated device', 'Module A', 'Module B', 'Return stream', 'Outlet A', 'Outlet B', 'Exchange']
    return dict(a=dict(tilt=-37, supports=19, thickness=0.476, tags=tags, size=[47, 22, 14, 84, 47, 33]), b=dict(names=lower, returning=True, branches=[1, 1]))


def collector_curve(ax,center,r,thickness,tilt,n):
    t=np.deg2rad(tilt);a=np.array([[np.cos(t),np.sin(t)],[-np.sin(t),np.cos(t)]])
    c=np.array(center)
    v=np.linspace(0,2*np.pi,143)
    ring=np.c_[r*np.cos(v),r*thickness*np.sin(v)] @ a+c
    shape_fill(ax,ring-[1,11],"#8fa1bf",INK,1.031,z=3.521)
    shape_fill(ax,ring,"#cedcef",INK,1.192,z=3.587)
    center=c+[0,-21];focal=c+np.array([0,r*1.079]) @ a
    for k in range(0,len(ring)-1,max(1,int(142/n))):
        q=ring[k]
        u=center*.343+q*.657+[0,-11]
        soft_path(ax,[center,center*.52+u*.48,u,q],INK,.721,z=3.636)
    for k in [0,71]:wire(ax,[ring[k],focal],INK,1.246,0,z=3.716)
    wire(ax,[center,focal],INK,2.473,0,z=3.794)
    shape_fill(ax,axis_poly(ax,*focal,11.9,4,45+tilt),"#e57666",INK,1.177,z=3.89)
    shape_fill(ax,axis_poly(ax,*focal,5.83,4,45+tilt),"#c1c9df",INK,.77,z=3.94)
    return focal


def leader_note(ax,x,y,px,py,text,c=INK,fs=8.056,angle=0,side="right",z=4.61):
    dx=5 if side=="right" else -5
    wire(ax,[(x+dx,y),(x+dx*2.8,y),(px,py)],c,.798,5.171,z=z)
    sheet_note(ax,x,y,text,fs,c,ha=side,rot=angle,z=z+.157)


def draw_collectorPlan(ax,d,i):
    drawing_board(ax,694,391);t=d["tags"]
    floor=np.array([[21,92],[388,117],[472,55],[115,23]])
    shape_fill(ax,floor,"#e4e6e5",INK,1.12)
    for u in np.linspace(0,1,18):
        wire(ax,[floor[0]*(1-u)+floor[1]*u,floor[3]*(1-u)+floor[2]*u],"#5f5f5f",.486,0,z=2.127)
    for u in np.linspace(0,1,11):
        wire(ax,[floor[1]*(1-u)+floor[2]*u,floor[0]*(1-u)+floor[3]*u],"#5f5f5f",.486,0,z=2.132)
    wire(ax,[*list(floor-[0,-69]),floor[0]+[0,69]],INK,1.02,0,z=2.61)
    for j in range(4):
        p=floor[j];q=floor[(j+1)%4]
        for k in range(5 if j%2==0 else 2):
            v=p+(q-p)*k/(5 if j%2==0 else 2)
            wire(ax,[v,v+[0,69]],INK,.932,0,z=2.441+j*.065)
    for j,(x,y,w,c) in enumerate([(56,75,22,"#a0c98a"),(91,80,10,"#619399"),(125,76,19,"#d4af73"),(203,86,56,"#b66853"),
                 (282,99,32,"#818fd2"),(352,102,26,"#d490b4")]):
        prism_house(ax,x,y,w,d["size"][j],c,z=2.57)
        plate_rect(ax,[x-.5*w,y,w,d["size"][j]],fc="none",ec=INK,lw=.875,z=2.73)
    tiny_walker(ax,415,72,39.63,"#464646")
    plate_rect(ax,[231,68,16,145],fc="#b6c7e4",ec=INK,lw=1.154,z=2.88)
    p=collector_curve(ax,[243,244],109,d["thickness"],d["tilt"],d["supports"])
    leader_note(ax,123,322,164,287,t[0],fs=9.517)
    leader_note(ax,254,373,*p,t[1],fs=9.347)
    for j,x in enumerate([47,81,118,165]):leader_note(ax,x,189, [55,89,128,198][j],[106,95,85,129][j],t[2+j],angle=90,fs=8.437)
    for j in range(2):leader_note(ax,418,182-25*j,290+67*j,139,t[6+j],side="left")
    leader_note(ax,455,32,416,98,t[8],side="left")
    for j,c in enumerate(["#adce94","#adcacb","#ee6f70"]):
        x=604-17*j;y=307-12*j
        q=np.array([[x-24,y+36],[x+25,y+26],[x+25,y-36],[x-24,y-26]])
        shape_fill(ax,q,c,INK,1,z=2.77+.143*j)
        shape_fill(ax,q*.448+[x*.552,y*.552],"#a85656",INK,.944,z=2.83+.143*j)
    plate_rect(ax,[564,271,13,19],fc="#49599a",ec=INK,lw=1.267,z=3.427)
    for a,b in [((594,331),(534,380)),((545,278),(492,256)),((595,251),(606,198))]:
        wire(ax,[a,b],INK,6.31,0,z=3.732);wire(ax,[a,b],"#b3afac",4.52,0,z=3.751)
    leader_note(ax,641,355,621,335,t[9],side="left")
    leader_note(ax,595,373,557,365,t[10],side="left")
    leader_note(ax,520,299,568,278,t[11])
    sheet_note(ax,498,380,"b",11.46,b=True)


def draw_returnLoop(ax,d,i):
    drawing_board(ax,694,242);t=d["names"]
    plate_rect(ax,[325,46,166,178],fc="#dfedf7",ec="#7cafbf",lw=.812,pattern="--",z=.422)
    for p in [[(40,130),(201,130),(201,229),(444,229),(444,198)],[(201,130),(261,130)],
              [(351,179),(409,179),(409,75),(592,75)],[(411,159),(531,159),(531,192),(638,192)]]:
        wire(ax,p,INK,.774,6.146,z=1.157)
    shape_fill(ax,[(10,110),(10,153),(42,172),(74,153),(74,110)],PAPER,INK,.736)
    plate_rect(ax,[101,119,26,26],fc=PAPER,r=-1)
    plate_rect(ax,[153,111,35,47],fc=PAPER,r=6)
    for x,k in [(41,0),(113,1),(168,2),(269,3),(411,4),(541,10)]:sheet_note(ax,x,95 if k<3 else 65 if k not in (4,10) else 51,t[k],8.254)
    soft_path(ax,[(288,195),(259,188),(259,91),(288,87)],INK,2.554)
    for y in (106,140,174):wire(ax,[(279,y),(317,141)],"#6195cf",.946,6.44)
    for x in [345,392,438]:plate_rect(ax,[x,126,14,53],fc="#e7f2f8",ec=INK,lw=.774)
    for j,y in enumerate((93,118)):
        plate_rect(ax,[383,y,56,20],t[j+5],PAPER,INK,7.85,lw=.72)
    plate_rect(ax,[514,63,48,23],fc=PAPER)
    for x in np.arange(519,560,6):wire(ax,[(x,63),(x,86)],INK,.671,0)
    for j in (0,1):
        y=193-118*j
        plate_rect(ax,[592,y-19,21,38],fc=PAPER,ec=INK,r=7)
        wire(ax,[(613,y),(685,y)],INK,.977,7.451 if d["branches"][j] else 0)
        sheet_note(ax,650,y-15,t[8+j],8.42)
    for x,y,s in [(226,229,"T"),(242,229,"P"),(468,157,"V"),(505,101,"T"),(568,91,"P")]:
        plate_rect(ax,[x-7.5,y-7.5,15,15],s,PAPER,INK,6.841,r=-1)
    if d["returning"]:
        wire(ax,[(602,56),(602,5),(51,5),(51,109)],INK,.846,7.141)
        sheet_note(ax,345,15,t[7],9.112)


DRAW = {
    'collectorPlan': draw_collectorPlan,
    'returnLoop': draw_returnLoop,
}
EXAMPLE = sample_collectorPlan
make_example = page_sample
render = page_render


if __name__ == "__main__":
    main()
