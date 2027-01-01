"""N03 · 局部放大与双支路汇合
独立示例 · A 风格接近。使用模拟数据，仅用于看画法。
Reference: https://www.nature.com/articles/s41467-025-60570-2/figures/1

python N03.py --data data.json --out figures --format svg pdf png
python N03.py --write-example copy.json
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
ID = 'N03'
SEED = 3
PALETTE = ['#ECF4FA', '#EEF6E8', '#FBBC04', '#C80202']
SIZE = (11.64, 4.98)
PANELS = [
    ('a', 'dualTrack', (0.016, 0.042, 0.978, 0.933)),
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


def dotted_ring(ax,x,y,r,n,tone,dot=2,ec=INK,lw=.22,z=3,turn=0):
    v=axis_poly(ax,x,y,r,int(n),turn)
    t=np.linspace(0,2*np.pi,14)
    from matplotlib.collections import PolyCollection
    poly=PolyCollection(v[:,None,:]+dot*np.c_[np.cos(t),np.sin(t)][None,:,:],facecolors=tone,
                     edgecolors=ec,linewidths=lw,zorder=z)
    ax.add_collection(poly)
    return v


def sample_dualTrack(rng):
    return dict(a=dict(top=['Unit', 'Bilayer', 'Package', 'Local patch', 'State A', 'State B'], labels=['Focus 1', 'Focus 2', 'Aggregate', 'Stage I', 'Stage II', 'Route A', 'Route B', 'Branch', 'Route C', 'Joint output'], keys=['Package', 'Unit', 'Spent unit', 'Tracer', 'Signal A', 'Signal B'], targets=[[784, 139], [806, 144], [794, 123], [810, 125], [774, 120]], points=np.c_[rng.uniform(222, 303, 14), rng.uniform(105, 181, 14)], cargo=rng.uniform(0, 1, (42, 3)), markers=[4, 6]))


def small_rod(ax,x,y,r,c,side=1,z=2):
    for j in (-1,0,1):
        p=x+side*r
        soft_path(ax,[(p,y),(p+side*4,y+j*5),(p+side*10,y-j*2),(p+side*13,y+j*5)],c,.526,z=z)
    light_orb(ax,x,y,r,c,ry=r*.339,z=z+.1)


def packet_icon(ax,x,y,r,cargo,z=2):
    plate_rect(ax,[x-r,y-r,2*r,2*r],fc="#fff8f0",ec="#949584",r=-1,lw=.523,z=z)
    dotted_ring(ax,x,y,r*.932,max(13,int(1.4*r)),"#b1c99e",r*.067,lw=.27,z=z+.05)
    for j,(u,v,k) in enumerate(cargo):
        a=2*np.pi*v
        light_orb(ax,x+np.cos(a)*r*.76*u**.5,y+np.sin(a)*r*.76*u**.5,.112*r,
            ["#df1114","#30bc6b","#0799b8"][int(k*3)%3],z=z+.28,steps=3)


def draw_dualTrack(ax,d,i):
    drawing_board(ax,1000,409)
    for box,fc,ls in [([1,267,372,122],color(1),"-"),([379,267,457,122],"#f5f3f5","--"),
                      ([1,1,835,244],color(0),"-"),([845,1,154,388],PAPER,"--")]:
        plate_rect(ax,box,fc=fc,ec="#27354c",lw=.858,z=.3,pattern=ls)
    for j,y in enumerate([400,255]):sheet_note(ax,0,y,"ab"[j],13.28,b=True,ha="left")
    green="#9ccf7a";mauve="#b97878"
    for k in range(3):small_rod(ax,45+k%2*20,370-13*k,16,green,1-2*(k%2))
    sheet_note(ax,55,326,d["top"][0],10.69,ital=True)
    for k in range(8):
        x=177+k*7
        wire(ax,[[x,372],[x+2,365],[x-2,359],[x,347]],green,1.11,0,z=1)
        for y in [372,347]:light_orb(ax,x,y,3.36,green)
    sheet_note(ax,201,326,d["top"][1],10.44)
    for y in (358,295):wire(ax,[[102,y],[151,y]],INK,.884,11.63)
    for x in (49,199):
        wire(ax,[[x-26,295],[x-15,290],[x,298],[x+15,290],[x+26,295]],"#219fb4",1,0)
        for k in [-1,1]:light_orb(ax,x+26*k,295,5.44,"#d01408" if k<0 else "#009c49")
    packet_icon(ax,316,336,42,d["cargo"])
    sheet_note(ax,315,281,d["top"][2],10.69,ital=True)
    for k,c in enumerate([mauve,"#c4c8e7"]):
        x=455+289*k
        ruffle_disc(ax,x,337,39,c,7,.125,1,"#766476")
        light_orb(ax,x,337,16,blend(c),z=2.37)
        sheet_note(ax,x,280,d["top"][4+k],10.42)
        ct=d["markers"][k]
        xs=np.linspace(-.91,.91,ct)
        ax.scatter(x+(-1)**(1-k)*(58-13*xs**2),333+36*xs,marker=["^","D"][k],s=31,
                   c=["#fdea0b","#eb16e3"][k],ec=INK,lw=.463,zorder=4)
    packet_icon(ax,492,336,20,d["cargo"][::2],3)
    wire(ax,[[531,338],[690,338]],INK,.971,11)
    for x in [592,627]:light_orb(ax,x,349,5.71,"#0a9d3f")
    sheet_note(ax,610,313,d["top"][3],10.53)
    for x in (380,834):wire(ax,[[x,267],[529+(x-380)*.15,228]],INK,.64,0,"--",1.1)
    shape_fill(ax,[(130,218),(153,175),(179,199),(165,145),(189,82),(150,103),(132,59),(125,119),(69,89),
                   (108,145),(83,195),(112,176)],"#f5e4d9","#786159",.668)
    soft_path(ax,[(130,78),(142,27),(98,34),(82,29)],"#ba9680",2.31)
    for j,y in enumerate([128,178]):
        plate_rect(ax,[108,y-10,36,19],fc="none",ec="#ea615a",r=-1,pattern="--")
        sheet_note(ax,12,y,d["labels"][j],10.27,ha="left")
        wire(ax,[[70,y],[114,y]],INK,.78,0)
    ruffle_disc(ax,259,146,68,"#ffe7b3",7,.125,.925,"#f6b346")
    sheet_note(ax,253,229,d["labels"][2],10.16)
    for j,(x,y) in enumerate(d["points"]):
        if j%4==0:small_rod(ax,x,y,16,green)
        elif j%4==1:packet_icon(ax,x,y,9,d["cargo"][::5])
        else:light_orb(ax,x,y,3.46,"#487dae")
    xy=[[369,211],[531,211],[369,60],[531,60],[531,136],[650,136],[690,60]]
    for j,((x,y),tone) in enumerate(zip(xy,[mauve,mauve,"#957eb8","#957eb8","#f3a293","#c6c5b2","#69ba89"])):
        if j<4:
            ruffle_disc(ax,x,y,19.58,tone,14 if j>=2 else 8,.188 if j>=2 else .094,.937,"#705e7f")
            light_orb(ax,x,y,8.73,blend(tone,PAPER,.26))
        else:light_orb(ax,x,y,19.58,tone)
        sheet_note(ax,x if j!=4 else x-50,y-32 if j!=4 else y,d["labels"][3+j],9.43)
    for j,(p,q) in enumerate([((286,181),(346,211)),((396,211),(502,211)),((289,93),(345,60)),
              ((398,60),(501,60)),((563,60),(662,60)),((531,85),(531,115)),((558,136),(624,136))]):
        wire(ax,[p,q],INK,.907,11.8,bend=[-.215,0,.243,0,0,0,0][j])
        a,b=np.mean([p,q],axis=0)
        sheet_note(ax,a+(12 if j==5 else 0),b+[17,11,-16,11,11,0,11][j],str([1,2,4,5,6,7,8][j])+"#",9.33)
    for t in d["targets"]:small_rod(ax,*t,10.4,"#b3adba",1 if t[0]>790 else -1)
    tx,ty=np.mean(d["targets"],axis=0)
    for v,j in [(211,1),(60,-1)]:
        start=557 if j>0 else 716
        soft_path(ax,[(start,v),(tx-18,v),(tx,v+3),(tx,ty+j*37)],INK,1)
        wire(ax,[[tx,ty+j*39],[tx,ty+j*23]],INK,.767,10.57)
    wire(ax,[[677,136],[tx-42,136]],INK,.953,11.61)
    for j,s in enumerate(d["keys"]):
        y=351-j*61
        if j==0:packet_icon(ax,867,y,13,d["cargo"][::2])
        elif j<3:small_rod(ax,875,y,12,green if j==1 else "#b3adba",-1)
        elif j==3:light_orb(ax,867,y,6.4,"#487dae")
        else:ax.scatter(867,y,s=69,c=["#fdea0b","#eb16e3"][j-4],marker="^" if j==4 else "D",ec=INK,lw=.75)
        sheet_note(ax,902,y,s,10.43,ha="left",ital=j in [0,1])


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
    'dualTrack': draw_dualTrack,
}
EXAMPLE = sample_dualTrack
make_example = page_sample
render = page_render


if __name__ == "__main__":
    main()
