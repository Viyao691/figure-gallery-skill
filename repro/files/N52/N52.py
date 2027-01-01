"""N52 · 电池寿命预测的四段模型流程
独立示例 · A 风格接近。使用模拟数据，仅用于看画法。
Reference: https://www.nature.com/articles/s41467-025-66819-0/figures/1

python N52.py --data data.json --out figures --format svg pdf png
python N52.py --write-example copy.json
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
ID = 'N52'
SEED = 52
PALETTE = ['#FF936A', '#B4D7C5', '#FFF2CC', '#0070C0']
SIZE = (9.012, 9.947)
PANELS = [
    ('a', 'batteryFlow', (0.013, 0.035, 0.974, 0.956)),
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


def soft_path(ax,p,c=INK,lw=1,ls="-",z=2,fc="none"):
    n=(len(p)-1)//3
    if not n or len(p)!=3*n+1:raise ValueError("三次曲线每段需两控制点和终点")
    b=patches.PathPatch(Shape(p,[Shape.MOVETO]+[Shape.CURVE4]*3*n),fc=fc,ec=c,lw=lw,ls=ls,zorder=z,capstyle="round")
    ax.add_patch(b)
    return b


def small_vial(ax,x,y,r,c):
    shape_fill(ax,[(x-r,y+r*1.4),(x-r*.78,y-r),(x,y-1.83*r),(x+r*.78,y-r),(x+r,y+r*1.4)],"#e1e6eb","#829ba4",.6)
    shape_fill(ax,[(x-r*.78,y+.36*r),(x-r*.58,y-r),(x,y-1.66*r),(x+r*.58,y-r),(x+r*.78,y+.36*r)],c,z=2.12)
    plate_rect(ax,[x-r*1.12,y+r*1.24,2.24*r,.513*r],fc="#b6bfc7",ec="#8e9096",lw=.536,r=.09*r,z=2.223)
    wire(ax,[[x-.51*r,y+r],[x-.39*r,y-.78*r]],PAPER,1.05,0,alpha=.633)


def tint_array(ax,x,y,w,h,values,c,lf=PAPER,lw=.63,z=2):
    from matplotlib.collections import PolyCollection
    a=np.asarray(values,float)
    if a.ndim!=2 or not np.isfinite(a).all():raise ValueError("需给出完整二维色块")
    rows,cols=a.shape
    fac=np.array([w/cols,h/rows])
    e=np.indices(a.shape)[::-1].reshape(2,-1).T
    xy=(e[:,None,:]+np.array([[0,0],[1,0],[1,1],[0,1]]))*fac+[x,y]
    t=np.clip(a[::-1,:].ravel(),0,1)[:,None]
    if isinstance(c,list):
        cm=colors.LinearSegmentedColormap.from_list("series",c)
        fc=cm(t.ravel())
    else:fc=t*np.asarray(colors.to_rgb(c))+(1-t)*np.asarray(colors.to_rgb(PAPER))
    ax.add_collection(PolyCollection(xy,fc=fc,ec=lf,lw=lw,zorder=z))


def car_pose(ax,x,y,r,bearing,tone,z=3):
    t=np.deg2rad(bearing);a=np.array([[np.cos(t),-np.sin(t)],[np.sin(t),np.cos(t)]])
    def pts(p,dz):return np.array(p)*r @ a.T+[x,y+r*dz]
    def patch(p,dz,c,layer):shape_fill(ax,pts(p,dz),c,blend(c,INK,.42),.407,z+.03*layer)
    for side in [-.356,.356]:
        for u in (-.622,.68):
            p=pts([u,side],0)
            light_orb(ax,*p,r*.173,"#30313b",z=z-.19 if side>0 else z+.264)
            light_orb(ax,*p,r*.082,"#a8c4da",z=z-.078 if side>0 else z+.375)
    for j in np.arange(0,.223,.043):
        patch([(-.957,-.338),(.752,-.34),(.989,-.164),(.957,.192),(.706,.34),(-.842,.34),(-.978,.204)],
              j,blend(tone,INK,.55-2.33*j),j*15)
    patch([(-.641,-.299),(.523,-.301),(.547,.31),(-.64,.315)],.361,"#132237",4)
    patch([(-.442,-.275),(.198,-.265),(.228,.268),(-.429,.26)],.445,tone,5)
    patch([(-.947,-.26),(-.877,-.26),(-.887,.26),(-.924,.26)],.234,"#ed4144",6)
    patch([(.867,-.25),(.929,-.195),(.927,.15),(.87,.209)],.243,"#ffec9a",7)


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


def paired(s):
    x=vector(s['x'],'横坐标')
    y=vector(s['y'],'纵坐标')
    if len(x)!=len(y):
        raise ValueError('横坐标和纵坐标长度不同')
    return x,y


def subpanel(ax,box,fs=6.8,frame=False,ticks=4):
    a=ax.inset_axes(box)
    if not frame:a.spines[["top","right"]].set_visible(False)
    a.xaxis.set_major_locator(MaxNLocator(ticks))
    a.yaxis.set_major_locator(MaxNLocator(ticks))
    a.tick_params(length=1.95,width=.55,pad=1.53,labelsize=fs)
    a.spines[:].set_linewidth(.621)
    return a


def sample_batteryFlow(rng):
    seq = np.arange(75)
    measured = 0.983 - 0.077 * (seq / 75) - 0.387 * (seq / 75) ** 6 + rng.normal(0, 0.003, 75)
    estimated = 0.986 - 0.071 * (seq / 75) - 0.409 * (seq / 75) ** 5
    return dict(a=dict(signal=['Voltage', 'Current', 'Temperature', 'Health'], symbols=['V', 'I', 'T', 'L'], features=rng.uniform(0.4, 1, (4, 5)), condition=[0.967, 0.308], states=['Healthy', 'Unhealthy', 'Degradation'], tokens=rng.integers(0, 185, (2, 7)), window=rng.integers(1, 55, (6, 6)), depth=[12, 2, 1], model='Seq-2', family='SMALL', text=['Tokenization', 'Trajectories', 'Tokenizer', 'Vectors', 'Decoder', 'Self-supervised learning', 'Supervised learning', 'Estimator'], learners=['ConvLSTM', 'LSTM', 'CNN', 'MLP'], x=seq * 14, y=measured, predicted=estimated, xlabel='Cycles', target='Charge–discharge\ntrajectory', path=['Current capacity', 'Variation', 'Full-cycle prediction'], highlight=[54, 73], labels=['Knee', 'End']))


def neural_seal(ax,x,y,r):
    pts=np.array([[x-r*.648,y-.28*r],[x-r*.514,y+.363*r],[x,y+.763*r],[x,y-.747*r],[x+.623*r,y],[x,y]])
    for a,b in [(0,3),(0,5),(1,2),(1,3),(2,4),(3,4),(3,5),(5,2),(5,4)]:wire(ax,[pts[a],pts[b]],INK,1.14,0,z=2.481)
    for j,p in enumerate(pts):light_orb(ax,*p,r*.229,["#4d9aba","#da937b","#9dd9ca","#8ed8bb","#e87a7b","#37a6c2"][j],edge=INK,z=2.66)


def feature_chips(ax,x,y,w,h,values,tones,size=7.7,tc=INK,bold=True):
    step=w/len(values)
    for k,v in enumerate(values):
        plate_rect(ax,[x+k*step,y,step,h],str(v),tones[k%len(tones)],PAPER,size,.719,tc=tc,bold=bold)


def battery_glyph(ax,x,y,p):
    if not 0<=p<=1:raise ValueError("示例电量或占用比例应在零至一之间")
    plate_rect(ax,[x-3,y+37,6,3],fc=INK,ec="none")
    plate_rect(ax,[x-9,y,18,37],fc="#f6f6fc",ec=INK,lw=.92,r=2.29)
    for j in range(6):
        if j/6<p:
            plate_rect(ax,[x-7.5,y+2+j*5.57,15,5.14*min(1,6*p-j)],fc=blend("#f44825","#eff223",j/5),ec="none",z=2.47)


def draw_batteryFlow(ax,d,i):
    drawing_board(ax,605,664)
    tones=[color(1),"#caddb2",color(0),"#b6c4d0"];blue=color(3);s=d["text"]
    for k,(x,y,w,h) in enumerate([(1,521,603,134),(1,403,603,88),(1,200,142,178),(157,200,275,178),(442,200,162,178),(1,17,603,153)]):
        plate_rect(ax,[x,y,w,h],fc=PAPER,ec=INK,lw=1.172,r=10,z=.226)
        sheet_note(ax,x+w*.5,y-8.68,"("+chr(97+k)+")",11.15,family="DejaVu Serif")
    for k,t in enumerate(d["signal"]):
        y=624-27*k-(12 if k==3 else 0)
        sheet_note(ax,11,y+10,t,10.718,b=True,ha="left")
        values=[d["symbols"][k]+n for n in ["₁","₂","…","ₙ₋₁","ₙ"]]
        feature_chips(ax,107,y,257,22,values,[blend(tones[k],PAPER,.613*(1-v)) for v in d["features"][k]],9.851,INK)
    for a,b in [([8,562],[365,562]),([373,528],[373,651])]:wire(ax,[a,b],blue,.94,0,"--")
    for j,y in enumerate([591,531]):
        plate_rect(ax,[385,y,163,51],fc="#fff4cf",ec="#5d6ebe",r=7)
        mini_asset(ax,418 if j==0 else 508,y+7,29,"auto",["#18af92","#e05359"][j])
        sheet_note(ax,499 if not j else 430,y+26,d["states"][j]+"\n"+format(d["condition"][j],".0%"),10.74,family="DejaVu Serif")
        battery_glyph(ax,565,y+7,d["condition"][j])
    wire(ax,[[579,617],[577,556]],INK,1.48,10.115,bend=-.577)
    sheet_note(ax,463,586,d["states"][2],9.817)
    soft_path(ax,[[273,522],[262,503],[165,512],[155,496]],INK,1.14)
    wire(ax,[[156,497],[151,483]],INK,1.118,7.12)
    plate_rect(ax,[4,460,93,24],s[0],"#ffdc68","none",9.759,bold=True)
    plate_rect(ax,[277,456,74,24],s[2],"#5b50a7",INK,9.483,tc=PAPER,r=4)
    sheet_note(ax,155,469,s[1],10.377,b=True);sheet_note(ax,475,469,s[3],10.377,b=True)
    for j,y in enumerate([439,412]):
        sheet_note(ax,16,y+6.71,"X"+str(j+1),8.567)
        feature_chips(ax,34,y,222,13,[t+str(j+1) for t in d["symbols"][:3]]*2,tones[:3],7.445)
        feature_chips(ax,367,y,221,13,d["tokens"][j],tones[:3],7.337)
    for x in [70,182,436,559]:sheet_note(ax,x,432,"⋯",9.3)
    for u in [260,364]:wire(ax,[[313,456],[u,431]],"#663095",1.287,8.245,bend=-.279 if u<300 else .279)
    plate_rect(ax,[8,310,45,56],fc="#e3e3fb",ec="none",r=6)
    neural_seal(ax,31,338,23.251)
    sheet_note(ax,99,351,d["model"],17.112)
    sheet_note(ax,99,321,d["family"],12.37,b=True)
    for j,n in enumerate(d["depth"]):
        y=275-j*26
        plate_rect(ax,[8,y,19,20],str(n),"#e7e6f1",INK,8.562,r=6)
        plate_rect(ax,[32,y,102,20],s[4],"#e7e6f1",INK,9.348,r=8,bold=True)
    wire(ax,[[72,296],[72,311]],INK,3.68,14.596)
    feature_chips(ax,175,356,238,16,d["symbols"][:3]*2,tones[:3],8.957)
    for j,y in enumerate([312,220]):feature_chips(ax,175,y,238,18,d["tokens"][j],tones[:3],8.195)
    plate_rect(ax,[242,335,100,17],s[0],"#ffe274",INK,9.624,r=8)
    neural_seal(ax,295,279,23.318)
    sheet_note(ax,295,253,d["model"],9.379,b=True)
    for p,q,c,rad in [([176,363],[242,344],"#6251c7",.395),([343,344],[414,322],"#6251c7",-.313),
                   ([175,318],[273,282],"#2389bd",.34),([317,282],[412,228],"#4baf35",-.408),
                   ([175,227],[270,272],"#25a533",-.274)]:wire(ax,[p,q],c,1.212,8.312,bend=rad)
    for x,t in [(296,s[5]),(524,s[6])]:sheet_note(ax,x,209,t,10.667,ital=True,family="DejaVu Serif")
    tint_array(ax,487,338,82,37,np.array(d["window"])/55,[color(1),color(2),color(0)],lw=.478)
    sheet_note(ax,524,322,"Loss = MSE(y, ŷ)",10.12,ital=True)
    wire(ax,[[524,315],[524,299]],"#e57e3e",1.413,9.722)
    plate_rect(ax,[485,278,83,20],s[7],blue,INK,10.713,tc=PAPER,bold=True)
    for j,t in enumerate(d["learners"]):plate_rect(ax,[485,262-j*14,83,13.89],t,"#5959ab",PAPER,8.49,r=5,tc=PAPER)
    for a,b,r in [([574,246],[573,321],.486),([481,367],[484,252],.388)]:wire(ax,[a,b],blue,1.144,8.1,bend=r)
    car_pose(ax,98,105,46,27,"#1775b2")
    battery_glyph(ax,33,101,.888)
    plate_rect(ax,[7,29,178,38],d["target"],PAPER,INK,10.625)
    for j,t in enumerate(d["symbols"][:3]):
        feature_chips(ax,214,139-j*23,94,23,[t+"₁",t+"₂"],[tones[j]],9.667)
    wire(ax,[[185,48],[200,48],[200,126],[214,126]],INK,.792,6.83)
    plate_rect(ax,[214,60,94,17],s[7],blue,INK,9.263,tc=PAPER,bold=True)
    wire(ax,[[260,93],[260,77]],INK,.879,6.152)
    neural_seal(ax,357,130,24)
    sheet_note(ax,357,96,d["model"],9.719,b=True)
    tint_array(ax,402,108,36,50,np.asarray(d["window"])/55,[color(1),color(2),color(0)])
    for a,b in [(308,330),(383,402)]:wire(ax,[[a,130],[b,130]],INK,.778,6.42)
    for k,w in enumerate([101,69]):
        x=[215,330][k]
        feature_chips(ax,x,32,w,14,[""]*(k*4+1),["#d8d8d8"])
        sheet_note(ax,x+w*.5,24,d["path"][k],7.236)
    wire(ax,[[433,108],[433,69],[310,69]],INK,.739,6.772)
    q=subpanel(ax,[.771,.105,.211,.136],6.944,True,ticks=3)
    x,y=paired(d);pred=vector(d["predicted"])
    q.plot(x,pred,c=blue,label="Estimate",lw=1.146)
    q.plot(x,y,c="#ef3148",ls="--",lw=1.035,label="Observed")
    q.legend(loc="lower left",fontsize=6.677,handlelength=1.65,labelspacing=.156,borderaxespad=.065)
    for k,t in enumerate(d["highlight"]):
        q.scatter(x[t],y[t],s=121,fc="none",ec=blue,lw=.781,zorder=4)
        q.annotate(d["labels"][k],[x[t],y[t]],xytext=(-10,4 if k else -9),textcoords="offset points",fontsize=7.071,ha="right",color=blue)
    q.set_xlabel(d["xlabel"],fontsize=7.258,labelpad=.8)
    sheet_note(ax,521,26,d["path"][2],8.923)


DRAW = {
    'batteryFlow': draw_batteryFlow,
}
EXAMPLE = sample_batteryFlow
make_example = page_sample
render = page_render


if __name__ == "__main__":
    main()
