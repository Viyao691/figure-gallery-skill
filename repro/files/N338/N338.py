"""N338 · 植物获取氮的多条路径
独立示例 · A 风格接近。使用模拟数据，仅用于看画法。
Reference: https://www.nature.com/articles/s41467-026-75889-7/figures/2

python N338.py --data data.json --out figures --format svg pdf png
python N338.py --write-example copy.json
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
ID = 'N338'
SEED = 338
PALETTE = ['#532C16', '#EFE5D9', '#83AA3E', '#85573A']
SIZE = (11.388, 8.18)
PANELS = [
    ('a', 'rootCycle', (0.01, 0.038, 0.979, 0.948)),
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


def sample_rootCycle(rng):
    return dict(a=dict(flux=[559, 125, 279], unit='Tg y⁻¹', labels=['Uptake', 'Fixation', 'Resorption', 'High availability', 'Low availability', 'Transfer from leaves\nto stems and roots', 'Atmospheric input\nthrough nodules', 'Soil supply', 'N₂', 'Root nodule', 'Root', 'NH₄⁺'], crown=[[245, 343, 55], [342, 401, 97], [431, 327, 55], [293, 278, 35], [374, 364, 65]], depth=0.99, leaves=6, seed=int(rng.integers(10000))))


def leaf_veins(ax,x,y,w,tilt,tone,z=3):
    t=np.deg2rad(tilt)
    v=np.array([np.cos(t),np.sin(t)])
    k=np.array([-v[1],v[0]])
    p=np.array([x,y])
    for s in [-1,1]:
        soft_path(ax,[p,p+w*(.28*v+s*.287*k),p+w*(.661*v+s*.116*k),p+w*v],blend(tone,INK,.41),.466,z=z,fc=blend(tone,PAPER,.24*(s>0)))
    wire(ax,[p,p+.924*w*v],"#756344",.536,0,z=z+.22)


def bent_flow(ax,a,b,c,mag,tone):
    """二次曲线的带形箭头，两侧边界沿法向随通量改变。"""
    t=np.linspace(.0,.877,50)[:,None]
    p=(1-t)**2*a+2*(1-t)*t*b+t*t*c
    v=np.gradient(p,axis=0)
    n=v[:,::-1]*[1,-1]/np.linalg.norm(v,axis=1,keepdims=True)
    g=(.466+mag)*t**1.156
    v=np.vstack([p-g*n,p[-1]-1.984*g[-1]*n[-1],c,p[-1]+1.984*g[-1]*n[-1],(p+g*n)[::-1]])
    shape_fill(ax,v+[2,-3],"#282521",z=3.01,alpha=.233)
    shape_fill(ax,v,tone,z=3.037)


def draw_rootCycle(ax,d,i):
    drawing_board(ax,700,500);lab=d["labels"];flux=np.array(d["flux"])
    if len(flux)!=3 or min(flux)<0 or sum(flux)<=0:raise ValueError("请提供三项非负通量，合计应大于零")
    rng=np.random.default_rng(d["seed"])
    tones=["#057acc","#c31325","#066535"];bark="#542e12"
    for j,c in enumerate(["#e1eaf0","#f0e5d6"]):
        tinted_poly(ax,[(350*j,197),(350*j+350,197),(350*j+350,500),(350*j,500)],c if not j else PAPER,PAPER if not j else c,True)
        tinted_poly(ax,[(350*j,20),(350*j+350,20),(350*j+350,25),(350*j,25)],tones[0] if not j else PAPER,PAPER if not j else bark,True)
    tinted_poly(ax,[(0,28),(700,28),(700,200),(0,200)],"#4b260f","#96613c")
    for x,y in rng.uniform([1,49],[696,188],(225,2)):
        plate_rect(ax,[x,y,rng.uniform(1,5),rng.uniform(.5,3)],fc=rng.choice(["#5f3117","#79401e","#482713"]),ec="none",r=-1,z=1.136)
    for x in np.arange(6,694,2):
        wire(ax,[(x,198),(x+rng.uniform(-5,5),rng.uniform(204,217))],rng.choice(["#275a23","#6c9c36","#408546"]),rng.uniform(.5,1.3),0,z=1.6)
    for x in np.arange(3,694,8):
        light_orb(ax,x,197,rng.uniform(5,12),"#744219",ry=rng.uniform(3,7),edge="none",z=1.751)
    toned=[(333,194),(354,195),(370,195),(363,248),(387,313),(360,279),(339,299),(343,244)]
    tinted_poly(ax,toned,"#331905","#75411e",True,edge=bark,z=1.97)
    for dx in [-119,-78,-32,0,37,82,134]:
        p=np.array([[350,195],[348,277],[354+dx*.42,255],[350+dx,337+41*(abs(dx)<40)]])
        soft_path(ax,p,"#40200d",10.62-abs(dx)*.041,z=2.03)
        soft_path(ax,p+[1,0],"#7a5129",2.11,z=2.04)
    for a,b,r in sorted(d["crown"],key=lambda v:v[2]):
        for k in range(26):
            q,t=rng.uniform([0,.0],[np.pi*2,.748])
            x=a+r*t*np.cos(q);y=b+.771*r*t*np.sin(q)
            c=blend("#20612d","#a8bd30",np.clip((y-288)/161+.1*rng.normal(),.04,.98))
            t=np.linspace(0,2*np.pi,85)
            p=np.c_[np.cos(t),.803*np.sin(t)]*(r*.414*(1+.089*np.sin(11*t+q)))[:,None]
            shape_fill(ax,p+[x,y],c,blend(c,INK,.143),.232,z=2.13+.008*k)
            shape_fill(ax,p*.765+[x-3,y+1.28],blend(c,"#b4c346",.175),z=2.133+.008*k)
    def root_fork(x,y,dx,dy,n,light):
        t=np.array([x,y]);v=np.array([dx,dy]);q=t+v
        path=[t,t+[dx*.36,dy*.026],t+[dx*.46,dy*.876],q]
        soft_path(ax,path,"#efdebc" if light else "#311804",.225+.193*n*n,z=2.67)
        if n>0:
            root_fork(*q,dx*.537+rng.normal()*5,dy*.583,n-1,light)
            root_fork(*q,dx*.171-12*np.sign(dy)*rng.normal(),dy*.32,n-1,light)
    for j,dx in enumerate(np.linspace(-91,91,15)):
        root_fork(350+rng.normal()*11,198,dx,-(76-abs(dx)*.447)*d["depth"],3,2<j<12)
    for x,y in rng.uniform([250,117],[463,177],(19,2)):light_orb(ax,x,y,4.2,"#f59930",5,edge="#973500")
    for x,y in [(146,234),(490,273),(568,396)]:
        for u,v in [(0,0),(12,4),(-9,-17),(-16,-19),(18,-12)] if x!=568 else [(0,0),(13,-4)]:
            light_orb(ax,x+u,y+v,6.252,"#477687")
    for j,ps in enumerate([[(141,81),(240,26),(307,118)],[(496,240),(504,132),(417,148)],[(453,435),(546,447),(489,362)]]):
        for k in (0,1):
            pts=np.asarray(ps)*[1-2*k,1]+[692*k,0]
            if j==1 and k:pts[:,1]-=22
            if j==2 and k:pts[:,0]+=10
            bent_flow(ax,*pts,2+flux[j]/sum(flux)*14,tones[j])
    for j,(x,y) in enumerate([(350,59),(350,176),(350,381)]):
        sheet_note(ax,x,y,f'{flux[j]:g} {d["unit"]} · {100*flux[j]/sum(flux):.0f}%',12.571,tones[j],True,
                 bbox=dict(fc=PAPER,ec="none",pad=1.36,alpha=.814))
    plate_rect(ax,[24,259,126,126],fc="none",r=-1,lw=2.71)
    soft_path(ax,[(106,279),(89,306),(97,316),(77,337)],bark,4.013)
    for j in range(d["leaves"]):
        leaf_veins(ax,91,304+6*j,35,48 if j%2 else 144,"#63953b" if j!=2 else "#ba8627")
    wire(ax,[(149,343),(209,369)],INK,.963,0,"--")
    plate_rect(ax,[515,82,148,148],r=-1,lw=3.075,fc="#ecedef")
    plate_rect(ax,[537,122,106,69],r=-1,ec="none",fc="#9f9fa0")
    for x,y in rng.uniform([557,128],[617,167],(22,2)):light_orb(ax,x,y,2.13,"#423735",z=3.03)
    for x,y,k in [(603,201,8),(579,151,11),(547,184,10)]:plate_rect(ax,[x-16,y-9,32,18],lab[k],"#fce6b9","none",8.822,r=-1,z=3.18)
    for p,q in [((609,193),(597,165)),((562,150),(541,169))]:
        wire(ax,[p,q],"#16141b",2.76,10.721,bend=-.368)
    wire(ax,[(519,137),(457,124)],INK,1.016,0,"--")
    for j in range(3):
        y=473-j*23
        wire(ax,[(546,y),(592,y)],tones[j],3.615,12.373)
        sheet_note(ax,599,y,lab[j],11.388,ha="left")
    for y,k in [(393,8),(364,9)]:
        if k==9:light_orb(ax,576,y,10,"#f59930",6)
        sheet_note(ax,599,y,lab[k],10.531,ha="left")
    for j,(x,y) in enumerate([(16,128),(530,324),(16,461)]):
        sheet_note(ax,x,y,lab[j],15.612,tones[j] if j else "#44b5ff",True,ha="left")
        sheet_note(ax,x,y-13,lab[7-j],11.816,tones[j] if j else "#44b5ff",True,ha="left",va="top")
    sheet_note(ax,3,9,lab[3],10.785,ha="left")
    sheet_note(ax,697,9,lab[4],10.785,ha="right")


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
    'rootCycle': draw_rootCycle,
}
EXAMPLE = sample_rootCycle
make_example = page_sample
render = page_render


if __name__ == "__main__":
    main()
