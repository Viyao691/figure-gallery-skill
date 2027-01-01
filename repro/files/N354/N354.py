"""N354 · 退役电池的梯次利用与循环
独立示例 · B 部分接近。使用模拟数据，仅用于看画法。
Reference: https://www.nature.com/articles/s41467-024-49868-9/figures/1

python N354.py --data data.json --out figures --format svg pdf png
python N354.py --write-example copy.json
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
ID = 'N354'
SEED = 354
PALETTE = ['#D0E5EE', '#CDBB95', '#3FB487', '#93A1CA']
SIZE = (12.169, 10.762)
PANELS = [
    ('a', 'batteryWheel', (0.006, 0.326, 0.487, 0.661)),
    ('b', 'batteryLedger', (0.006, 0.036, 0.487, 0.283)),
    ('c', 'inService', (0.503, 0.523, 0.49, 0.464)),
    ('d', 'secondUse', (0.503, 0.036, 0.49, 0.482)),
]
MARKS = [[0.012, 0.991], [0.012, 0.32], [0.507, 0.992], [0.507, 0.518]]
DESIGN = {'letter': 12.271}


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


def dark_tip(ax,p,q,c=INK,s=4.6,z=3):
    """随画板缩放的尖箭头。"""
    v=np.array(q,dtype=float)-p;v=v/max(np.linalg.norm(v),1e-10)
    w=np.array([-v[1],v[0]])
    shape_fill(ax,[q,q-s*2.718*v+s*w,q-s*2.117*v,q-s*2.718*v-s*w],c,z=z)
    wire(ax,[p,q-2.376*s*v],c,.686,0,z=z)


def small_vial(ax,x,y,r,c):
    shape_fill(ax,[(x-r,y+r*1.4),(x-r*.78,y-r),(x,y-1.83*r),(x+r*.78,y-r),(x+r,y+r*1.4)],"#e1e6eb","#829ba4",.6)
    shape_fill(ax,[(x-r*.78,y+.36*r),(x-r*.58,y-r),(x,y-1.66*r),(x+r*.58,y-r),(x+r*.78,y+.36*r)],c,z=2.12)
    plate_rect(ax,[x-r*1.12,y+r*1.24,2.24*r,.513*r],fc="#b6bfc7",ec="#8e9096",lw=.536,r=.09*r,z=2.223)
    wire(ax,[[x-.51*r,y+r],[x-.39*r,y-.78*r]],PAPER,1.05,0,alpha=.633)


def board_axis(ax,box,fs=6.75,frame=False,ticks=4):
    left,bottom,width,height=box
    u,v=ax.get_xlim();x,y=ax.get_ylim()
    b=subpanel(ax,[(left-u)/(v-u),(bottom-x)/(y-x),width/(v-u),height/(y-x)],fs,frame,ticks)
    b.set_zorder(5);return b


def sample_cycleBattery(rng):
    t = np.arange(24)
    z = np.linspace(0, 1, 41)
    labels = ['Material\nmining', 'Manufacture', 'Operation', 'Re-use', 'Recycling']
    a = dict(labels=labels, materials=['Fe₃O₄', 'Oxides', 'NiS', 'Ca₃(PO₄)₂'], title='Battery\nCircular\nEconomy', capacity=[0.82, 0.59])
    b = dict(labels=labels, stages=[110, 217, 419, 1690, 1740], units='Carbon intensity (index)')
    c = dict(time=t, supply=np.maximum(0, np.sin((t - 4) * np.pi / 16)) ** 2, load=0.4 - 0.229 * np.cos(t / 2.12), labels=['Power', 'One day (h)', 'Renewables', 'Demand', 'Charging', 'Discharge', 'Operating phase', 'Relative capacity', 'Time (years)'], service=z * 10, capacity=1 - 0.29 * z + 0.071 * z * z)
    d = dict(labels=['Pack', 'Recovery', 'Repack', 'Re-use', 'Capacity', 'Relative capacity', 'Time (years)'], base=0.8, rows=4, cols=3, service=z * 10, capacity=0.8 - 0.08 * z - 0.12 * z * z)
    return dict(a=a, b=b, c=c, d=d)


def recovery_glyph(ax,x,y,r):
    for j in range(3):
        p=np.deg2rad(120*j+31);v=np.array([[np.cos(p),np.sin(p)],[-np.sin(p),np.cos(p)]])
        shape_fill(ax,r*np.array([[-.54,.6],[.32,.6],[.24,.86],[.79,.55],[.45,.094],[.396,.35],[-.62,.35]]) @ v+[x,y],"#38ae86",z=3)


def module_grid(ax,x,y,r,rows,cols):
    if min(rows,cols)<1:raise ValueError("电芯行数和列数均应为正数")
    mat=r*np.array([[1,-.56],[1,.679]])
    for k in range(rows-1,-1,-1):
        for j in range(cols):
            q=np.array([[.055,.044],[.952,.044],[.952,.958],[.055,.958]])+[j,k]
            a=q/[cols,rows] @ mat+[x-r,y]
            for n in (0,1):
                shape_fill(ax,[*a[n:n+2],*(a[n:n+2][::-1]-[0,.185*r])],["#1d5335","#303c2b"][n],INK,.379,z=3.01)
            shape_fill(ax,a,"#83c5a5" if (j+k)%2 else "#56b477","#398750",.681,z=3.061)


def draw_batteryWheel(ax,d,i):
    drawing_board(ax,343,399);l=d["labels"];c="#76b1cf"
    plate_rect(ax,[1,2,341,395],ec="#888888",lw=.6,z=.33)
    plate_rect(ax,[63,332,221,60],ec="#a6dbe1",lw=2.614,r=7)
    mini_asset(ax,105,342,24,"mill","#8f5422",z=2.736)
    for k,m in enumerate(d["materials"]):
        y=383-k*13.892
        wire(ax,[(140,y),(163,y)],c,1.817,7.22)
        sheet_note(ax,169,y,m,8.29,ha="left")
    sheet_note(ax,251,360,"00\n"+l[0],10.367,"#006fb9")
    cx=171;cy=166
    for k,z in enumerate((90,0,-90,-180)):
        c=["#69b2cb","#8d9fc9","#8d7cb0","#943d79"][k]
        ax.add_patch(patches.Wedge((cx,cy),162.09,z-42.76,z+42.76,width=104,ec=c,fc=PAPER,lw=2.48,zorder=1.39))
        h=np.deg2rad(z-41)
        p=np.array([cx,cy])+np.array([np.cos(h),np.sin(h)])*102
        dark_tip(ax,p+[-17*np.sin(h),17*np.cos(h)],p+[9*np.sin(h),-9*np.cos(h)],c,7.339)
    plate_rect(ax,[117,112,108,108],d["title"],"#f2f2f2","#c1baca",12.163,2.67,-1,tc="#075fb3")
    for k,(x,y) in enumerate([(211,302),(286,221),(110,58),(46,223)]):
        sheet_note(ax,x,y,f"0{k+1}\n"+l[k+1],9.917,"#075fb3")
    mini_asset(ax,154,240,32,"works","#eead10",z=2.06)
    mini_asset(ax,197,244,15,"plant","#c46900",z=2.107)
    for x,y,r,k in [(248,196,14,"plant"),(284,168,27,"auto"),(242,160,10,"tower"),(159,17,25,"tower"),(191,9,16,"auto")]:
        mini_asset(ax,x,y,r,k,"#6298b4",z=2.157)
    recovery_glyph(ax,55,144,37)
    for j,(x,y) in enumerate([(282,109),(221,31)]):
        battery_glyph(ax,x,y,d["capacity"][j])
        sheet_note(ax,x,y-11,f'{d["capacity"][j]:.0%}',9.692)
    for u,v in [((257,202),(265,192)),((249,172),(254,182)),((285,167),(276,150))]:
        wire(ax,[u,v],INK,1.052,7.44)


def draw_batteryLedger(ax,d,i):
    drawing_board(ax,342,165);ink="#1c65af";v=np.asarray(d["stages"]);l=d["labels"];top=max(v)
    plate_rect(ax,[1,1,340,163],ec="#8e8587",z=.12)
    for j in range(5):
        x=36+60*j
        plate_rect(ax,[x,4,60,150],fc=blend(["#77c6df","#9b3b73"][j>2],PAPER,.815-.031*(j%3)),ec="none",z=.238)
        sheet_note(ax,x+30,20,l[j]+"\n0"+str(j),8.293,ink)
    wire(ax,[(35,153),(35,42),(336,42)],INK,.78,0)
    sheet_note(ax,8,94,d["units"],8.995,rot=90)
    ceiling=1.19*top
    for n in np.linspace(.0,ceiling,4):
        y=42+107*n/ceiling
        sheet_note(ax,31,y,str(round(n)),7.273,ha="right")
    x=np.arange(5)*60+66;y=42+107*v/ceiling
    wire(ax,np.c_[x,y],ink,1.363,0)
    for k,(a,b) in enumerate(zip(x,y)):
        ax.scatter(a,b,c=ink,s=13,zorder=3.311)
        sheet_note(ax,a,b+8,f"{v[k]:g}",8.446,b=True,bbox=dict(fc=PAPER,ec="none",pad=.413,alpha=.731))
    for k,kind in enumerate(["mill","works","auto","tower","box"]):
        lift=59 if y[k]>111 else 114
        if k!=4:mini_asset(ax,x[k],lift,16,kind,["#b77b36","#f2b025","#66a6bf","#5488b9"][k],z=2.117)
        else:recovery_glyph(ax,x[k],lift+15,21)


def fading_chart(ax,d,box,ink,c1,c2):
    x,y,w,h=box
    a=board_axis(ax,box,7.312,True,4)
    a.plot(d["service"],d["capacity"],color=ink,lw=1.382)
    a.set_xlabel(d["labels"][c2],fontsize=8.905,labelpad=1.21)
    a.set_title(d["labels"][c1],color="#d05a13",fontsize=10.543,pad=2.56)
    a.margins(x=0,y=.06)


def draw_inService(ax,d,i):
    drawing_board(ax,350,270);t=d["labels"];blue="#6899cd"
    plate_rect(ax,[1,1,348,268],ec="#7c7370",z=.392)
    for j,y in enumerate([154,36]):
        a=board_axis(ax,[18,y,126,87],6.62,False,3)
        for k,name in enumerate(["supply","load"]):
            a.fill_between(d["time"],d[name],0,fc=["#74c1d2","#daa365"][k],alpha=.606,ec="#776756",lw=.788,label=t[2+k])
        if j:
            diff=np.array(d["supply"])-d["load"]
            a.fill_between(d["time"],0,diff,fc="#777dae",alpha=.42)
            sheet_note(ax,85,13,t[4]+" / "+t[5],8.592)
        a.set_title(t[0],loc="left",fontsize=8.331,pad=1.13)
        a.margins(x=0,y=.11);a.set_yticks([])
        if not j:
            a.legend(fontsize=6.745,loc="upper right",frameon=True)
            a.set_xlabel(t[1],fontsize=7.56,labelpad=.33)
    wire(ax,[(153,150),(153,117)],blue,1.856,9.324)
    plate_rect(ax,[180,134,162,123],ec="#8f8987",pattern="--",lw=.753)
    sheet_note(ax,259,147,t[6],10.378,"#d05a13")
    for x,y,k in [(214,209,"shed"),(309,217,"auto"),(213,160,"plant"),(309,160,"tower")]:
        mini_asset(ax,x,y,19,k,"#7d9fa9",z=2.48)
        wire(ax,[(x,y+7),(248 if x<250 else 277,201)],"#515757",.933,6.337,z=2.063)
    battery_glyph(ax,262,180,d["capacity"][0])
    wire(ax,[(145,173),(166,173),(166,201),(180,201)],blue,1.627,7.496)
    wire(ax,[(266,134),(266,118)],blue,1.71,7.766)
    fading_chart(ax,d,[184,36,152,68],"#70aa39",7,8)


def draw_secondUse(ax,d,i):
    drawing_board(ax,350,275);t=d["labels"];blue="#6499cd";red="#ce4d00"
    plate_rect(ax,[1,1,348,273],ec="#7c7370",z=.39)
    for x,y,w,h in [(7,124,168,132),(233,154,107,102),(215,21,125,98)]:
        plate_rect(ax,[x,y,w,h],ec="#897e7b",pattern="--")
    for j,(x,y,w) in enumerate([(54,157,39),(284,194,36),(245,47,23)]):
        module_grid(ax,x,y,w,d["rows"],d["cols"])
    recovery_glyph(ax,144,155,29)
    car_profile(ax,52,209,34,"#6895b9")
    mini_asset(ax,304,28,19,"tower","#467394",z=2.446)
    for x,y,s in [(116,239,t[0]),(141,192,t[1]),(201,183,t[2]),(300,135,t[3])]:sheet_note(ax,x,y,s,9.143)
    for x,y,num in [(284,241,d["base"]),(279,107,d["capacity"][-1])]:
        sheet_note(ax,x,y,t[4]+f" {num:.0%}",9.645,red)
    for p,q in [((178,171),(232,171)),((282,154),(282,119)),((215,62),(184,62))]:wire(ax,[p,q],blue,2.181,9.564)
    fading_chart(ax,d,[33,31,142,65],"#dc7143",5,6)


def car_profile(ax,x,y,r,tone,signal=False):
    def line(v,c=INK,w=.603,z=3.251):wire(ax,np.array(v)*r+[x,y],c,w,0,z=z)
    def poly(v,c,z=3):shape_fill(ax,np.array(v)*r+[x,y],c,blend(c,INK,.34),.43,z)
    plate_rect(ax,[x-r,y-.085*r,2.05*r,.154*r],fc="#a0a0aa",ec="none",r=-1,z=2.693)
    poly([[-1,.19],[-.907,.438],[-.739,.512],[-.503,.655],[.173,.65],[.551,.464],[.888,.409],
          [1,.206],[.953,.125],[-.916,.114]],tone)
    poly([[-.72,.467],[-.456,.609],[.142,.606],[.444,.449]],"#354756",3.11)
    line([[-.16,.642],[-.115,.454]],tone,1.49)
    line([[-.936,.349],[.873,.292]],PAPER,.814)
    line([[-.22,.448],[-.213,.166],[.397,.166],[.391,.429]],blend(tone,INK,.233),.527)
    for u in (-.621,.623):
        light_orb(ax,x+u*r,y+.128*r,.18*r,"#17222c",z=3.32,steps=3)
        light_orb(ax,x+u*r,y+.128*r,.113*r,"#8b99a4",z=3.47,steps=3)
    if signal:
        line([[-.238,.652],[-.238,.852]],INK,.853)
        for s in (.143,.273):
            for k in (0,180):
                ax.add_patch(patches.Arc((x-.238*r,y+.852*r),s*r,s*r,theta1=k-43,theta2=k+43,lw=.61,zorder=4))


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


def battery_glyph(ax,x,y,p):
    if not 0<=p<=1:raise ValueError("示例电量或占用比例应在零至一之间")
    plate_rect(ax,[x-3,y+37,6,3],fc=INK,ec="none")
    plate_rect(ax,[x-9,y,18,37],fc="#f6f6fc",ec=INK,lw=.92,r=2.29)
    for j in range(6):
        if j/6<p:
            plate_rect(ax,[x-7.5,y+2+j*5.57,15,5.14*min(1,6*p-j)],fc=blend("#f44825","#eff223",j/5),ec="none",z=2.47)


DRAW = {
    'batteryLedger': draw_batteryLedger,
    'batteryWheel': draw_batteryWheel,
    'inService': draw_inService,
    'secondUse': draw_secondUse,
}
EXAMPLE = sample_cycleBattery
make_example = page_sample
render = page_render


if __name__ == "__main__":
    main()
