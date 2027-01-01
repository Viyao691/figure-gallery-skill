"""N304 · 铅暴露的来源与人群影响
独立示例 · B 部分接近。使用模拟数据，仅用于看画法。
Reference: https://www.nature.com/articles/s43247-025-02735-x/figures/1

python N304.py --data data.json --out figures --format svg pdf png
python N304.py --write-example copy.json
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
ID = 'N304'
SEED = 304
PALETTE = ['#C3D8E3', '#4072B8', '#DB7FB4', '#FECB4E']
SIZE = (13.213, 7.146)
PANELS = [
    ('a', 'cityLoops', (0.009, 0.043, 0.982, 0.934)),
]
MARKS = [[]]
DESIGN = {}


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


def factory_group(ax,x,y,r,tone,n=4):
    for j in range(n):
        u=x-r+j*1.83*r/n;w=1.778*r/n;k=[.84,.538,1.281,.47,.87][j%5]*r*.57
        plate_rect(ax,[u,y,w,k],fc=tone,ec=PAPER,lw=.434,z=2.24)
        plate_rect(ax,[u,y+k-.068*w,w,.25*w],fc=tone,ec=PAPER,lw=.31,r=-1,z=2.31)
        if j%2==0:
            for f in np.arange(.1,k/r,.14):wire(ax,[[u+w*.669,y+f*r],[u+w*.937,y+f*r]],PAPER,.459,0)
        if j:
            wire(ax,[[u+w*.21,y+.55*k],[u+w*.21,y+.78*r],[u-.5*w,y+.78*r],[u-.5*w,y+.36*k]],tone,.806,0,z=2.103)
    plate_rect(ax,[x-r-3,y-2,r*2+6,4],fc=tone,ec="none",z=2.68)


def small_vial(ax,x,y,r,c):
    shape_fill(ax,[(x-r,y+r*1.4),(x-r*.78,y-r),(x,y-1.83*r),(x+r*.78,y-r),(x+r,y+r*1.4)],"#e1e6eb","#829ba4",.6)
    shape_fill(ax,[(x-r*.78,y+.36*r),(x-r*.58,y-r),(x,y-1.66*r),(x+r*.58,y-r),(x+r*.78,y+.36*r)],c,z=2.12)
    plate_rect(ax,[x-r*1.12,y+r*1.24,2.24*r,.513*r],fc="#b6bfc7",ec="#8e9096",lw=.536,r=.09*r,z=2.223)
    wire(ax,[[x-.51*r,y+r],[x-.39*r,y-.78*r]],PAPER,1.05,0,alpha=.633)


def solar_bank(ax,x,y,w,h,c,z=3):
    p=np.array([x,y]);a=np.array([w,0]);b=np.array([w*.196,h])
    shape_fill(ax,[p,p+a,p+a+b,p+b],c,INK,.81,z)
    for k in range(1,4):
        wire(ax,[p+k*b/4,p+k*b/4+a],PAPER,.506,0,z=z+.134)
        wire(ax,[p+k*a/4,p+k*a/4+b],PAPER,.506,0,z=z+.134)
    wire(ax,[p+.5*a,p+.5*a-[0,.253*h]],INK,1.612,0,z=z+.172)


def sample_cityLoops(rng):
    x = np.arange(1960, 2021)
    u = (x - x[0]) / np.ptp(x)
    groups = [(1.72 + 2.64 * u ** 2 + 0.34 * np.sin(u * 8) + 0.071 * rng.normal(size=61))[None], np.array([0.434 * u, 2.41 * u ** 1.6 + 0.211 * np.abs(np.sin(21 * u)), 0.82 * np.sin(2.99 * u) ** 2]), np.array([0.425 + 0.31 * u, 0.681 + 0.61 * u + 2.174 * u ** 4]), (2.82 * np.exp(-((u - 0.48) / 0.23) ** 2) * (1 + 0.164 * np.sin(29 * u)))[None]]
    names = ['Coal use', 'Environmental load', 'Battery demand', 'Fuel emissions']
    return dict(a=dict(corners=[dict(year=x, values=q, tag=t) for q, t in zip(groups, names)], labels=['Fuel', 'Manufacture', 'Infrastructure', 'Recovery', 'Products', 'Leak', 'Exposure', 'Environment\nand recycling', 'Residents'], people=[1.2, 0.8, 0.83], flow=[[(345, 278), (403, 230)], [(558, 233), (536, 185)], [(621, 217), (569, 174)], [(317, 142), (402, 180)], [(316, 103), (367, 52)], [(558, 91), (528, 52)]]))


def draw_cityLoops(ax,d,i):
    drawing_board(ax,712,365)
    labels=d["labels"];b="#3972af"
    ruffle_disc(ax,443,215,199,"#adcddf",9,.091,.454,z=.35)
    ruffle_disc(ax,455,172,154,"#a0c18b",8,.127,.314,z=.57)
    ruffle_disc(ax,426,126,176,"#6ca6d2",6,.064,.251,z=.78)
    for x,y,r,c in [(82,165,66,"#e8e8e5"),(222,141,88,"#b3aea5"),(631,194,61,"#c8c4bb")]:
        ruffle_disc(ax,x,y,r,c,7,.118,.824,z=.723)
    for k,kind in enumerate(["washer","wire","van","box","vial","auto","tower","leaf","home"]):
        x=[63,105,66,184,209,254,244,278,222][k];y=[183,146,129,131,146,166,117,124,103][k]
        mini_asset(ax,x,y,12+k%3*2.1,kind,["#db8b14","#4091a4","#ac301f"][k%3])
    mini_asset(ax,233,210,41.75,"plant","#75848b")
    factory_group(ax,274,211,33.01,"#9a5849")
    mini_asset(ax,346,274,19,"tower","#739494")
    solar_bank(ax,392,285,47,31,"#174a86")
    solar_bank(ax,447,285,46,31,"#174a86")
    for j in range(3):
        light_orb(ax,187+j*13,330+9*(j%2),9.51,"#26282a",steps=3)
    mini_asset(ax,625,184,24,"auto","#ce2b2e")
    mini_asset(ax,668,176,15,"vial","#878c8e")
    for j,r in enumerate(d["people"]):
        x=393+35*j;y=43
        plate_rect(ax,[x-9*r,y+52*r,18*r,18*r],fc=b,ec="none",r=-1)
        plate_rect(ax,[x-12*r,y+24*r,24*r,27*r],fc=b,ec="none",r=4)
        for side in [-1,1]:
            plate_rect(ax,[x+(side*5-4)*r,y,8*r,28*r],fc=b,ec="none",r=2)
    ax.add_patch(patches.Arc((444,184),187,76,theta1=258,theta2=518,lw=3.08,ec=PAPER,zorder=2.646))
    wire(ax,[(443,145),(428,145)],PAPER,2.788,10.42)
    for j,p in enumerate(d["flow"]):wire(ax,p,INK if j<4 else b,1.033 if j<4 else 4.141,10.068 if j<4 else 16,z=2.143,bend=.207)
    for p,q in [((186,321),(221,281)),((125,158),(190,212)),((293,275),(324,304)),((200,259),(117,222))]:wire(ax,[p,q],INK,1.267,9.47,bend=-.234)
    for j,(x,y,a) in enumerate([(163,346,0),(284,299,29),(375,333,0),(160,210,47),(238,187,0),(352,225,0),(530,122,0),(447,184,0),(437,21,0)]):
        sheet_note(ax,x,y,labels[j],13.336 if j==7 else 9.833,"#195133" if j==7 else b if j in [6,8] else INK,
                   j==7,rot=a,ital=True)
    for j,(x,y,col) in enumerate([(.069,.748,["#dc7eb8"]),(.748,.744,["#fec838","#20ac79","#c9cacd"]),
                     (.069,.085,["#a2a59e","#108567"]),(.827,.124,["#ffc73f"])]):
        s=d["corners"][j];a=subpanel(ax,[x,y,.132 if j!=3 else .119,.207],6.53,True,3)
        a.stackplot(s["year"],*s["values"],colors=col);a.margins(x=0,y=.016)
        a.set_ylabel(s["tag"],fontsize=7.819,labelpad=.923)
        if j<2:a.xaxis.tick_top()
        if j in (1,3):
            a.yaxis.tick_right();a.yaxis.set_label_position("right")
        yy=s["year"];a.set_xticks([yy[0],yy[len(yy)//2],yy[-1]])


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


def subpanel(ax,box,fs=6.8,frame=False,ticks=4):
    a=ax.inset_axes(box)
    if not frame:a.spines[["top","right"]].set_visible(False)
    a.xaxis.set_major_locator(MaxNLocator(ticks))
    a.yaxis.set_major_locator(MaxNLocator(ticks))
    a.tick_params(length=1.95,width=.55,pad=1.53,labelsize=fs)
    a.spines[:].set_linewidth(.621)
    return a


DRAW = {
    'cityLoops': draw_cityLoops,
}
EXAMPLE = sample_cityLoops
make_example = page_sample
render = page_render


if __name__ == "__main__":
    main()
