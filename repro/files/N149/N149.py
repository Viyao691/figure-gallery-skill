"""N149 · 场地导航路径与成功率
独立示例 · B 部分接近。使用模拟数据，仅用于看画法。
Reference: https://www.nature.com/articles/s41586-026-10461-3/figures/4

python N149.py --data data.json --out figures --format svg pdf png
python N149.py --write-example copy.json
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
ID = 'N149'
SEED = 149
PALETTE = ['#989B7C', '#694839', '#2A9D8F', '#E88C30']
SIZE = (10.26, 7.992)
PANELS = [
    ('a', 'navigationShots', (0.01, 0.042, 0.477, 0.932)),
    ('b', 'routeInset', (0.525, 0.579, 0.468, 0.392)),
    ('c', 'missionRates', (0.706, 0.276, 0.269, 0.226)),
    ('d', 'missionKey', (0.52, 0.024, 0.473, 0.143)),
]
MARKS = [[0.008, 0.996], [0.523, 0.997], [0.523, 0.538], []]
DESIGN = {'font': 8.69, 'letter': 12.32}


def color(i):
    return PALETTE[i % len(PALETTE)]


def blend(a, b=PAPER, t=.5):
    return (1 - t) * np.array(colors.to_rgb(a)) + t * np.array(colors.to_rgb(b))


def scale(diverging=False, dark=False):
    stops = [INK, color(1), color(0), "#ffd677", PAPER] if dark else (
        [color(0), "#f6f7f6", color(1)] if diverging else ["#f6f8f9", blend(color(0)), color(0), blend(color(0), INK, .65)])
    return colors.LinearSegmentedColormap.from_list("local", stops)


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



def mini_asset(ax,x,y,r,kind,tone="#286aa4",z=2):
    """位置为底边中点，r 表示可用宽度的一半。"""
    def poly(p,c,a=0,ec="none"):
        shape_fill(ax,np.array(p)*r+[x,y],c,ec,.36,z+a*.04)
    def rect(x0,y0,w,h,c,a=0):
        poly([[x0,y0],[x0+w,y0],[x0+w,y0+h],[x0,y0+h]],c,a)
    def line(p,c,lw=1,a=3):
        wire(ax,np.array(p)*r+[x,y],c,lw,0,z=z+a*.04)
    def disc(a,b,size,c,h=1,j=3):
        plate_rect(ax,[x+(a-size)*r,y+(b-h*size)*r,2*size*r,2*size*r*h],fc=c,ec="none",r=-1,z=z+j*.04)
    dark=blend(tone,INK,.479);light=blend(tone,PAPER,.54);stone="#817d75";glass="#c9eff9";rust="#d26831"
    if kind in ("plant","tower","mill","block","works"):
        if kind in ("plant","mill"):
            for a in [-.71,.22,.56]:
                poly([(a-.11,.23),(a+.13,.23),(a+.07,1.27),(a-.056,1.27)],stone)
                for u in [.94,1.1,1.23]:rect(a-.08,u,.16,.066,rust,1)
                if kind=="plant":
                    for k in range(5):disc(a+.054*k,1.37+k*.067,.098+.014*k,blend("#92b1c5",PAPER,.12*k),.85)
        for j in range(3):
            u=-.967+j*.574;h=([1.01,1.541,1.974] if kind in ("tower","block") else [.46,.621,.85])[j]
            if kind=="works":h=.55-j*.062
            rect(u,0,.587,h,blend(tone,PAPER,.25*(2-j)),2)
            poly([(u+.56,0),(u+.78,.111),(u+.78,h+.101),(u+.56,h)],dark,3)
            poly([(u,h),(u+.56,h),(u+.78,h+.101),(u+.2,h+.101)],light,3)
            for v in np.arange(.13,h-.09,.196):
                for k in range(3):rect(u+.056+.171*k,v,.115,.112,glass,4)
    elif kind in ("van","truck","auto"):
        h=.46 if kind=="auto" else .627
        rect(-.98,.177,1.906,.332,dark)
        if kind=="auto":
            poly([(-.96,.212),(-.96,.534),(-.5,.622),(-.216,.911),(.366,.911),(.606,.611),(.95,.427),(.95,.212)],tone,1)
            poly([(-.428,.617),(-.195,.839),(.299,.839),(.496,.617)],glass,2)
            line([(.054,.859),(.054,.57)],dark,.788)
        else:
            rect(-1,.339,1.294,h,"#f4ad27" if kind=="truck" else light)
            for j in range(11):line([(-.939+j*.112,.377),(-.939+j*.112,.921)],"#fae0a4",.423)
            poly([(.333,.233),(.333,.796),(.718,.796),(.906,.536),(.906,.233)],tone,2)
            poly([(.405,.569),(.405,.742),(.706,.742),(.819,.569)],glass,3)
        rect(.833,.278,.121,.128,"#fffaa0",4)
        for u in ([-.701,-.368,.65] if kind=="truck" else [-.614,.641]):
            disc(u,.184,.176,INK,j=5);disc(u,.184,.083,"#c1c6d2",j=6)
    elif kind in ("shed","hangar","home"):
        rect(-.886,0,1.646,.906,light,0)
        poly([(.76,0),(.963,.184),(.963,1.039),(.76,.886)],dark)
        if kind=="hangar":
            disc(-.036,.633,.89,"#91d8ec",.667)
            for u in np.linspace(-.66,.65,6):line([(u,0),(u,1.12-.53*u*u)],PAPER,.75,4)
        else:
            poly([(-.989,.903),(-.087,1.46),(.841,.903)],tone,2)
            poly([(-.087,1.46),(.254,1.46),(1.007,1.018),(.841,.903)],dark,2)
            rect(-.683,0,.461,.64,dark,3)
            for j in range(2):rect(-.025+.351*j,.298,.251,.299,PAPER,4)
    elif kind=="pump":
        mini_asset(ax,x+.4*r,y,r*.54,"mill","#746659",z-.3)
        rect(-.972,.047,.975,.18,"#a5a19d")
        line([(-.882,.224),(-.618,1.13),(-.259,.224)],rust,1.486)
        line([(-.85,.337),(-.426,.634),(-.669,.909),(-.403,.326)],rust,.782)
        line([(-.144,.756),(-.938,1.388)],"#6b4940",2.439)
        line([(-.939,1.386),(-.981,.242)],stone,.607)
        poly([(-1.04,1.201),(-.942,1.556),(-.733,1.651),(-.826,1.223)],rust,5)
    elif kind=="dump":
        for j in range(6):
            for k in range(6-j):
                u=-.781+j*.145+k*.295
                poly([(u-.24,.011+j*.166),(u+.043,.304+j*.181),(u+.283,.029+j*.176)],
                       blend(tone,"#d79555",.19+.198*((j+2*k)%4)),j)
    elif kind=="leaf":
        line([(0,0),(0,1.5)],dark,1.865)
        for u in range(3):
            for s in [-1,1]:
                v=.219+.418*u
                p=[(0,v),(.48*s,v+.067),(.78*s,v+.383),(.48*s,v+.426),(.143*s,v+.289)]
                poly(p,tone,3)
                line([(0,v),(.652*s,v+.335)],light,.698,4)
    elif kind=="tree":
        rect(-.077,.018,.17,.938,"#855940")
        for a,b in [[.02,1.13],[-.273,.914],[.326,.923]]:light_orb(ax,x+a*r,y+b*r,.498*r,tone,z=z+.06)
    elif kind=="box":
        rect(-.923,.033,1.488,1.069,"#d69a58")
        poly([(.566,.033),(.978,.352),(.978,1.358),(.566,1.12)],"#bc7337")
        for a,c in [(-.648,tone),(-.276,rust),(.137,"#79b24a")]:rect(a,.708,.298,.949,c,2)
        poly([(-.921,1.089),(.574,1.089),(.242,.638),(-1.101,.653)],"#ffce8b",3)
    elif kind=="washer":
        rect(-.787,.02,1.49,1.756,tone)
        rect(-.714,1.386,1.348,.296,light,1)
        disc(-.061,.727,.59,PAPER);disc(-.061,.727,.47,dark,j=4);disc(-.076,.691,.336,glass,.849,5)
    elif kind=="wire":
        soft_path(ax,np.array([[-.937,1.236],[-.53,.479],[.948,-.32],[.739,1.114]])*r+[x,y],INK,2.887,z=z)
        for a in [-.928,.732]:
            rect(a-.091,1.09,.22,.473,rust,4)
    elif kind=="vial":small_vial(ax,x,y+r*.874,.514*r,tone)
    else:raise ValueError("图标名未定义 "+kind)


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


def noise_field(rng,lon,lat,scale):
    a,b=np.deg2rad(np.meshgrid(lon,lat))
    z=np.zeros_like(a)
    for k in range(12):
        z+=np.sin(a*rng.integers(1,11)*scale+rng.uniform(-3,3))*np.cos(b*rng.integers(1,12)*scale+rng.uniform(-3,3))
    return z/(np.std(z)+1.e-12)


def small_vial(ax,x,y,r,c):
    shape_fill(ax,[(x-r,y+r*1.4),(x-r*.78,y-r),(x,y-1.83*r),(x+r*.78,y-r),(x+r,y+r*1.4)],"#e1e6eb","#829ba4",.6)
    shape_fill(ax,[(x-r*.78,y+.36*r),(x-r*.58,y-r),(x,y-1.66*r),(x+r*.58,y-r),(x+r*.78,y+.36*r)],c,z=2.12)
    plate_rect(ax,[x-r*1.12,y+r*1.24,2.24*r,.513*r],fc="#b6bfc7",ec="#8e9096",lw=.536,r=.09*r,z=2.223)
    wire(ax,[[x-.51*r,y+r],[x-.39*r,y-.78*r]],PAPER,1.05,0,alpha=.633)


def scout_quad(ax,x,y,r,bearing=0,z=3.323):
    p=axis_poly(ax,x,y,r,4,turn=bearing+42)
    for a,b in p:
        wire(ax,[(x,y),(a,b)],"#25272b",.17*r,0,z=z)
        plate_rect(ax,[a-.417*r,b-.135*r,.834*r,.27*r],fc="#262930b8",ec=INK,lw=.383,r=-1,z=z+.091)
        light_orb(ax,a,b,r*.113,"#ebae37",z=z+.152,steps=2)
    plate_rect(ax,[x-r*.416,y-r*.296,r*.834,r*.694],fc="#dbb238",ec=INK,r=r*.161,lw=.587,z=z+.36)
    plate_rect(ax,[x-r*.362,y-r*.258,r*.687,r*.181],fc=INK,ec="none",z=z+.371)


def flight_hall(ax,box,night=False):
    x,y,w,h=box
    tinted_poly(ax,[[x,y],[x+w,y],[x+w,y+h],[x,y+h]],"#524941" if night else "#baa996","#1b1819" if night else "#d1c7b9",z=.48)
    shape_fill(ax,[[x,y],[x+w,y],[x+w,y+.387*h],[x+.61*w,y+.61*h],[x,y+.402*h]],"#9da344" if night else "#c1b9aa",z=.731)
    if night:
        shape_fill(ax,[[x,y],[x+.122*w,y],[x+.08*w,y+.426*h],[x,y+.424*h]],"#2987a5",z=.813)
    for j in range(12):
        a=x+j*w/11
        wire(ax,[(a,y+h*.93),(a,y+h*(.419+.151*np.sin(np.pi*j/11)))],"#6b6360" if night else "#a29784",.686,0,z=.91)
        wire(ax,[(a,y+.965*h),(x+.551*w,y+.644*h)],"#ada99f",.521,0,z=.962)
        plate_rect(ax,[a,y+.875*h,w*.019,h*.025],fc="#d7d6cd",ec="none",z=.981)
    for j in range(4):
        a=x+w*(.273+.122*j);b=y+h*(.456+.088*np.sin(.922*j))
        plate_rect(ax,[a,b,.02*w,.281*h],fc="#a9492c" if night else "#d5d4cd",ec="#5a5246",lw=.592,z=1.141)
        shape_fill(ax,[[a,b],[a+.02*w,b],[a+.048*w,b-.038*h]],"#201d2293",z=1.164)


def sample_navigationShots(rng):
    rows = []
    for j, title in enumerate(['Acquiring landmarks', 'Leaving the arena', 'Returning by integration', 'Visual approach']):
        t = np.linspace(0, 1, 181)
        if j == 0:
            x = 0.527 + 0.297 * np.sin(t * 7 * np.pi) * t
            y = 0.578 + 0.241 * np.cos(t * 7 * np.pi) * t
        elif j == 1:
            x = 0.52 + 0.427 * t
            y = 0.856 - 0.274 * np.sqrt(t)
        elif j == 2:
            x = 0.416 + 0.49 * t
            y = 0.534 + 0.355 * t
        else:
            x = 0.588 + 0.346 * t
            y = 0.82 - 0.089 * t - 0.079 * np.sin(t * np.pi)
        rows.append(dict(name=title, xy=np.c_[x, y], color=['#34556b', '#089782', '#fd8915', '#e34122'][j]))
    corners = np.array([[0.17, 0.63], [0.385, 0.85], [0.326, 0.657], [0.264, 0.5], [0.248, 0.334], [0.461, 0.429], [0.412, 0.521], [0.634, 0.505], [0.551, 0.344], [0.355, 0.158], [0.528, 0.071], [0.739, 0.31], [0.59, 0.493], [0.722, 0.68], [0.559, 0.724], [0.462, 0.566], [0.682, 0.351]])
    sample = [4, 4, 5, 4, 6, 5]
    return dict(a=dict(assets=media_slots([s['name'] for s in rows]), steps=rows), b=dict(assets=media_slots(['Overhead field']), outward=corners, home=corners[0], radius=18.4, seed=int(rng.integers(50000)), key=['Base', 'Outbound', 'Return', 'Approach', 'Local area']), c=dict(trials=sample, success=[4, 4, 5, 4, 5, 2], labels=['Small room', 'Two halls', 'Indoor gate', 'Field', 'Field + gate', 'Wind'], groups=['Indoor', 'Outdoor']), d=dict(names=['Room', 'Hall', 'Indoor gate', 'Field', 'Open area', 'Wind']))


def draw_navigationShots(ax,d,i):
    drawing_board(ax,293,444)
    for j,item in enumerate(d["steps"]):
        y=335-111*j;box=[0,y,293,103]
        if not artwork(ax,d,j,box,1.35):
            flight_hall(ax,box)
            for k,(a,b) in enumerate(item["xy"][::23 if j in (0,3) else 49]):
                scout_quad(ax,a*293,y+(1-b)*103,6.63 if not j else 4.593,k*16)
        overlay_traces(ax,box,[item],.841)
        sheet_note(ax,2,y+101,item["name"],8.461,ha="left",va="top",bbox=dict(fc="#ffffffde",ec="none",pad=.658))
        p=np.array(item["xy"])
        q=p* [293,-103]+[0,y+103]
        for k in range(44,len(q),60):wire(ax,[q[k-5],q[k]],item["color"],.79,5.612,z=4.83)


def draw_routeInset(ax,d,i):
    drawing_board(ax,291,187)
    box=[0,0,291,187]
    if not artwork(ax,d,0,box):
        rng=np.random.default_rng(d["seed"])
        z=noise_field(rng,np.linspace(0,120,71),np.linspace(0,68,49),.85)
        ax.pcolormesh(np.linspace(0,291,72),np.linspace(0,187,50),z,cmap=colors.LinearSegmentedColormap.from_list("grass",["#888363","#bbb794","#949c75"]),zorder=.95)
        shape_fill(ax,[(0,38),(0,61),(291,163),(291,146)],"#efe7d4",z=1.63,alpha=.342)
    home=np.array(d["home"])*[291,-187]+[0,187]
    v=np.asarray(d["outward"])*[291,-187]+[0,187]
    cp=home+[12,-3]
    wire(ax,v,"#038681",1.335,0)
    for j in [1,5,9,12]:wire(ax,[v[j],v[j]+.57*(v[j+1]-v[j])],INK,.673,5.969)
    wire(ax,[v[-1],cp],"#ea7516",1.66,0)
    wire(ax,[cp,home],"#c02726",1.645,6.41)
    ax.add_patch(patches.Circle(home,d["radius"],ec="#364850",fc="none",lw=1.175,ls="--",zorder=3.86))
    ax.scatter(*home,s=102,marker="*",c=INK,zorder=4.173)
    plate_rect(ax,[202,3,88,72],fc="#ffffffbd",ec="none",z=4.43)
    for j,(s,tone) in enumerate(zip(d["key"],[INK,"#038681","#ea7516","#c02726","#364850"])):
        y=66-13.39*j
        if j:wire(ax,[(207,y),(228,y)],tone,1.413,0,z=4.6,ls="--" if j==4 else "-")
        else:ax.scatter(219,y,marker="*",s=66,fc=INK,zorder=4.83)
        sheet_note(ax,232,y,s,7.341,ha="left",z=4.745)


def draw_missionRates(ax,d,i):
    n=vector(d["trials"]);w=vector(d["success"])
    if len(n)!=len(w) or np.min(n)<=0 or np.min(w)<0 or (w>n).any():raise ValueError("成功次数应在试验次数内")
    y=np.arange(len(n))
    ax.set_ylim(len(n)-.65,-.418)
    ax.set_xlim(0,108)
    for j,v in enumerate(w/n*100):
        ax.scatter(v,j,s=57.824,ec=INK,lw=.548,fc="#afafaf" if j<3 else "#8c947a")
    ax.set_yticks(y,[s+f"   (n={v:g})" for s,v in zip(d["labels"],n)],fontsize=8.543)
    ax.axhline(2.5,ls="--",color="#656665",lw=.768)
    for j,s in enumerate(d["groups"]):ax.text(3,j*3+1.64,s,fontsize=7.981)
    ax.set_xticks([20,40,60,80,100],["20%","40%","60%","80%","100%"])
    ax.set_xlabel("Success rate",fontsize=9.135);ax.set_ylabel("Environment",fontsize=8.882)


def draw_missionKey(ax,d,i):
    drawing_board(ax,283,65)
    for j,name in enumerate(d["names"]):
        x=13+93*(j%3);y=44-27*(j//3)
        if j==5:
            for k in range(3):soft_path(ax,[(x-8,y+k*3),(x+14,y+k*3),(x+1,y+7+k*3),(x+1,y+4+k*3)],INK,1.157)
        else:
            mini_asset(ax,x,y-7,6.78,["home","block","works","shed","hangar"][j],"#474950")
        sheet_note(ax,x+15,y,name,8.457,ha="left")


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


def asset_slot(name,required=True,fit="contain"):
    """路径和来源记录随 JSON 走。演示图只提供矢量图层示例。"""
    return dict(role=name,image="",source="",required=required,fit=fit)


def local_asset(asset,root):
    """从输入表同目录或其子目录读取位图，不跟随指向外部的链接。"""
    value=asset.get("image","")
    if not isinstance(value,str) or not value.strip():
        raise ValueError("请提供当前项目素材 "+str(asset.get("role","")))
    p=Path(value)
    base=Path(root).resolve()
    if p.is_absolute() or p.drive or ".." in p.parts or ":" in value:
        raise ValueError("请把素材放在输入 JSON 旁，用相对路径引用")
    path=(base/p).resolve()
    if not path.is_relative_to(base) or path.suffix.lower() not in {".png",".jpg",".jpeg",".tif",".tiff",".bmp"}:
        raise ValueError("请使用本地 PNG、JPEG、BMP 或 TIFF 文件")
    arr=imread(path)
    if arr.ndim not in (2,3) or min(arr.shape[:2])<1:raise ValueError("无法读取图片像素 "+value)
    return arr


def place_asset(ax,d,asset,box,mask=None,z=2.6):
    """实拍图等比例显示，可选择保留完整图幅或裁至版心。返回每像素宽度和实际位置。"""
    if not asset.get("image"):
        if asset.get("required",True) and not d.get("_demo"):
            raise ValueError("正式出图需提供本题素材 "+str(asset.get("role","")))
        return None
    if not d.get("_demo") and not str(asset.get("source") or "").strip():
        raise ValueError("请在 source 记录素材的取得方式或来源 "+str(asset.get("role","")))
    arr=local_asset(asset,d.get("_root","."))
    ph,pw=arr.shape[:2];x,y,w,h=box
    if asset.get("fit","contain") not in ("contain","cover"):raise ValueError("fit 请用 contain 或 cover")
    a=(max if asset.get("fit")=="cover" else min)(w/pw,h/ph)
    x0=x+(w-a*pw)/2;y0=y+(h-a*ph)/2
    p=ax.imshow(arr,extent=(x0,x0+pw*a,y0,y0+ph*a),origin="upper",interpolation="none",
                cmap="gray",aspect=ax.get_aspect(),zorder=z)
    if mask is None:mask=patches.Rectangle((x,y),w,h,transform=ax.transData)
    p.set_clip_path(mask)
    if asset.get("scale_pixels") is not None:
        length=float(asset["scale_pixels"])*a
        if not 0<length<=.87*min(w,pw*a) or not asset.get("scale_label"):
            raise ValueError("请核对标尺像素宽度、原图尺寸与实际标注")
        x1=max(x,x0)+.057*min(w,pw*a);y1=max(y,y0)+.067*min(h,ph*a)
        c=asset.get("scale_color",PAPER)
        wire(ax,[(x1,y1),(x1+length,y1)],c,2.162,0,z=z+.044)
        sheet_note(ax,x1,y1+.036*min(h,ph*a),asset["scale_label"],asset.get("scale_font",7.02),c,
                   ha="left",va="bottom",z=z+.075)
    return dict(scale=a,extent=(x0,y0,pw*a,ph*a),pixels=[pw,ph])


def artwork(ax,d,k,box,z=2.6,r=0):
    """必需的影像格。正式出图不绘制示教底图，仅允许载入自有素材。"""
    asset=dict(d["assets"][k],required=True)
    mask=None
    if r:mask=plate_rect(ax,box,fc="none",ec="none",r=r,z=z-.01)
    return place_asset(ax,d,asset,box,mask,z)


def media_slots(names,fit="cover"):
    return [asset_slot(name,True,fit) for name in names]


def overlay_traces(ax,box,paths,line=1.11):
    """左上为原点的 [0,1] 版心坐标。图像更换后，标注点要随之更新。"""
    x,y,w,h=box
    for item in paths:
        p=np.asarray(item["xy"],float)
        if p.ndim!=2 or p.shape[1]!=2 or len(p)<2 or np.min(p)<0 or np.max(p)>1:raise ValueError("路径点需落在版心内")
        q=p*[w,-h]+[x,y+h];c=item.get("color",PAPER)
        wire(ax,q,c,item.get("lw",line),item.get("head",0),ls=item.get("style","-"),z=4.618)
        if item.get("label"):
            sheet_note(ax,*q[0],item["label"],item.get("size",7.21),c,ha=item.get("align","left"),va="bottom",z=5)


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


def vector(values,label='数据',minimum=1):
    arr=np.asarray(values,float)
    if arr.ndim!=1 or len(arr)<minimum or not np.isfinite(arr).all():
        raise ValueError(label+" 应是一维有限数值，长度至少为 "+str(minimum))
    return arr


DRAW = {
    'missionKey': draw_missionKey,
    'missionRates': draw_missionRates,
    'navigationShots': draw_navigationShots,
    'routeInset': draw_routeInset,
}
EXAMPLE = sample_navigationShots
make_example = page_sample
render = page_render


if __name__ == "__main__":
    main()
