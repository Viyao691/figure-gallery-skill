"""N359 · 交互建模的分步操作矩阵
独立示例 · B 部分接近。使用模拟数据，仅用于看画法。
Reference: https://www.nature.com/articles/s41467-026-75175-6/figures/3

python N359.py --data data.json --out figures --format svg pdf png
python N359.py --write-example copy.json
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
ID = 'N359'
SEED = 359
PALETTE = ['#0928B1', '#E3F0FB', '#1B6580', '#4976DA']
SIZE = (10.986, 10.731)
PANELS = [
    ('a', 'workbenchStage', (0.006, 0.751, 0.988, 0.241)),
    ('b', 'workbenchStage', (0.006, 0.486, 0.988, 0.25)),
    ('c', 'workbenchStage', (0.006, 0.209, 0.988, 0.263)),
    ('d', 'workbenchStage', (0.006, 0.033, 0.988, 0.171)),
]
MARKS = [[], [], [], []]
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


def dotted_ring(ax,x,y,r,n,tone,dot=2,ec=INK,lw=.22,z=3,turn=0):
    v=axis_poly(ax,x,y,r,int(n),turn)
    t=np.linspace(0,2*np.pi,14)
    from matplotlib.collections import PolyCollection
    poly=PolyCollection(v[:,None,:]+dot*np.c_[np.cos(t),np.sin(t)][None,:,:],facecolors=tone,
                     edgecolors=ec,linewidths=lw,zorder=z)
    ax.add_collection(poly)
    return v


def sample_shapeWorkbench(rng):
    doc = {}
    for j, key in enumerate('abcd'):
        doc[key] = dict(steps=['Design', 'Assign', 'Decorate', 'Export'], index=j, labels=['Layer manager', 'Layer', 'Add layer', 'Assembly', 'Configuration', 'Cargo and seed\nplacement', 'Add     Delete     Move', 'Output', 'Preview'], layers=2, curves=np.array([np.sort(rng.random(19))[::-1] for a in range(2)]), bands=rng.uniform(0.2, 0.9, (7, 2)), n=19 + j * 3, marks=[[0.25, 0.51], [0.69, 0.72], [0.52, 0.19]], rotation=12, faces=5)
    return doc


def wire_shell(ax,x,y,r,n,c,marks,turn=0,sides=6,open_face=False,fold=False):
    """轴测外壳。各面内的点使用面内两条相邻边的比例定位。"""
    v=axis_poly(ax,x,y,r,int(sides),turn+30);v[:,1]=y+(v[:,1]-y)*(.614 if fold else .923)
    if fold:
        for j in range(7):
            shape_fill(ax,v+[0,-.38*r+.054*r*j],blend(c,INK,.39-j*.051),INK,.49,z=1.766+.051*j)
    from matplotlib.collections import LineCollection
    for k in range(0,len(v),1 if sides%2 else 2):
        if open_face and k==4:continue
        u=v[k];a=v[(k+1)%len(v)]-u;b=np.array([x,y])-u;e=v[(k-1)%len(v)]-u
        if sides%2:
            e=b.copy()
        q=[u,u+a,u+b,u+e]
        ink=blend(c,INK,.072*k)
        shape_fill(ax,q,blend(ink,PAPER,.417 if not fold else .14),ink,.546,2.238)
        def interp(h,l):return u+a*h*(1-l)+e*l*(1-h)+b*h*l
        lines=[]
        for t in np.linspace(.0,1,int(n)):
            lines.append([interp(t,0),interp(t,1)])
            lines.append([interp(0,t),interp(1,t)])
        ax.add_collection(LineCollection(lines,colors=ink,lw=.535 if not fold else .84,zorder=2.363))
        if marks:
            h,l=marks[(k//2)%len(marks)]
            for h0 in np.linspace(h-.13,h+.13,8):
                for l0 in np.linspace(l-.145,l+.145,7):
                    p=interp(h0,l0)
                    plate_rect(ax,[*p,r*.023,r*.022],fc="#33b566",ec="#92e597",lw=.114,z=2.644)


def kiosk_panel(ax,x,y,w,h,d,j):
    l=d["labels"];g="#006279"
    plate_rect(ax,[x,y,w,h],fc=PAPER,ec="#353840",lw=1.107,pattern="--",r=3)
    if not j:
        sheet_note(ax,x+w/2,y+h-10,l[0],10.682,b=True)
        m=d["layers"]
        for k in range(m):
            u=y+24+(h-41)*(k+.5)/m
            plate_rect(ax,[x+6,u-10,w-12,20],fc="#ecf3f7" if k%2 else PAPER,ec="none")
            sheet_note(ax,x+27,u,l[1]+" "+str(k+1),8.034)
            c=["#e1d833","#1235bc","#4b9275"][k%3]
            dotted_ring(ax,x+62,u,6,6,c,2.521,ec="none")
            for h1,c1 in enumerate([c,"#63b9c5","#16b541","#f54739"]):light_orb(ax,x+81+12*h1,u,3.44,c1)
        plate_rect(ax,[x+38,y+5,62,15],"+ "+l[2],g,"none",8.13,r=5,tc=PAPER)
    elif j==1:
        sheet_note(ax,x+w/2,y+h-11,l[3],9.331,b=True)
        for k,a in enumerate(d["curves"]):
            xx=x+10+k*62
            plate_rect(ax,[xx,y+41,52,47],fc="#e6f8fd",ec="#737887")
            wire(ax,np.c_[np.linspace(xx,xx+52,len(a)),y+41+44*np.asarray(a)],"#188fb3",1.313,0)
        plate_rect(ax,[x+26,y+9,w-52,18],l[4],g,"none",8.724,r=4,tc=PAPER)
    elif j==2:
        sheet_note(ax,x+w/2,y+h-21,l[5],10.44,b=True)
        plate_rect(ax,[x+5,y+h-57,w-10,15],l[6],"#e3ebef",g,8.733,r=5.042)
        for u in range(11):
            for v in range(3):
                plate_rect(ax,[x+16+u*6.012,y+54+v*5.62,5,5],fc="#ef6a5e",ec="#991014",lw=.199,r=-1)
        for k in range(2):plate_rect(ax,[x+87+23*k,y+52,18,20],str(k+1),["#5f5daa","#11df71"][k],"#303241",7.908,r=1.516,tc=PAPER)
        for k,s in enumerate(l[6].split()):plate_rect(ax,[x+6+43*k,y+9,39,16],s,g,"none",7.363,r=2,tc=PAPER)
    else:
        for k,(a,b) in enumerate(d["bands"]):
            u=y+9+(h-16)*k/6
            wire(ax,[(x+13,u),(x+w-12,u)],"#b6b7ac",2.94,0)
            wire(ax,[(x+14,u),(x+14+96*a,u)],"#131518",2.521,0)
            wire(ax,[(x+24+89*b,u),(x+35+89*b,u)],"#0daf2a",2.522,0)


def draw_workbenchStage(ax,d,i):
    j=d["index"];h=[133,133,146,93][j]
    drawing_board(ax,553,h)
    sheet_note(ax,8,h/2,d["steps"][j],14.17,b=True,rot=90)
    wire(ax,[(27,h),(27,0)],"#d9d9d9",3.548,9.221 if j==3 else 0,z=.64)
    plate_rect(ax,[17,h/2-10,20,20],str(j+1),"#e6e6e6","none",11.731,r=-1,bold=True)
    kiosk_panel(ax,42,4,136,h-8,d,j)
    ink=["#d6c958","#587859","#052a9e","#072d98"][j]
    for k,x in enumerate([198,380]):
        if k and j==3:
            wire_shell(ax,x+88,h*.584,49,d["n"],ink,d["marks"],d["rotation"],d["faces"],fold=True)
            continue
        plate_rect(ax,[x,9,170,h-18],fc="#f5f8fb" if j!=3 else "#767878",ec="#bdc0c6")
        if j!=3:
            plate_rect(ax,[x+2,12,28,h-24],fc=PAPER,ec="#cecece")
            for n in range(14):
                u=12+(h-26)*(n+1)/15
                wire(ax,[(x+6,u),(x+11+13*(n%4)/4,u)],["#cecbcb","#256986","#ea6050"][n%3],1.715,0)
            for a in range(7):light_orb(ax,x+37+a*6,13,1.671,"#004883")
        wire_shell(ax,x+(63 if k else 101),h/2,35 if k or j==3 else 50,d["n"],ink,d["marks"] if j>1 else [],
                  open_face=j==0)
        if k:wire_shell(ax,x+133,h*.556,35,d["n"],"#154998",d["marks"] if j==2 else [],d["rotation"],d["faces"],fold=True)
    at=[211,282,214,281][j]
    for k in (-1,1):wire(ax,[(178,h*.5+k*(h*.5-4)),(at-12,h/2+k*14)],INK,.754,0,":",3.031)
    plate_rect(ax,[at-12,h/2-14,27,28],fc=PAPER,ec=INK,lw=.642,z=3.25,pattern="--")
    for q in range(5):wire(ax,[(at-8,h/2-9+q*4.265),(at+9,h/2-9+q*4.265)],["#6f7f80","#14a367"][q%2],1.484,0,z=3.362)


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
    'workbenchStage': draw_workbenchStage,
}
EXAMPLE = sample_shapeWorkbench
make_example = page_sample
render = page_render


if __name__ == "__main__":
    main()
