"""N24 · 同构骨架与表面变化
独立示例 · B 部分接近。使用模拟数据，仅用于看画法。
Reference: https://onlinelibrary.wiley.com/doi/pdfdirect/10.1002/smll.202303974#page=3

python N24.py --data data.json --out figures --format svg pdf png
python N24.py --write-example copy.json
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
ID = 'N24'
SEED = 24
PALETTE = ['#C9E9E8', '#47BCE7', '#476889', '#D6966A']
SIZE = (11.25, 6.71)
PANELS = [
    ('a', 'porous', (0.009, 0.039, 0.981, 0.951)),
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


def glass_rods(ax,points,edges,tones,thickness,z,gleam=True):
    from matplotlib.collections import LineCollection
    xy=mesh_lines(points,edges)
    if isinstance(tones,str):tones=[tones]*len(xy)
    thick=np.broadcast_to(thickness,len(xy))
    for j in range(3 if gleam else 1):
        cols=[blend(c,INK,.233) if not j else c if j==1 else blend(c,PAPER,.657) for c in tones]
        a=xy+np.array([-.114,.21])*j
        ax.add_collection(LineCollection(a,colors=cols,linewidths=thick*[1,.819,.319][j],zorder=z+.0231*j,capstyle="round"))


def point_projection(points,center,span,az,tilt):
    a,b=np.deg2rad([az,tilt])
    u=np.asarray(points,float)
    if u.ndim!=2 or u.shape[1]!=3 or not np.isfinite(u).all():raise ValueError("点坐标须为 n 行三列")
    x,y,z=(u-u.mean(axis=0)).T
    v=x*np.cos(a)+y*np.sin(a);d0=-x*np.sin(a)+y*np.cos(a)
    h=z*np.cos(b)+d0*np.sin(b);depth=d0*np.cos(b)-z*np.sin(b)
    xy=np.c_[v,h]
    return (xy-(xy.min(axis=0)+xy.max(axis=0))*.5)*(np.array(span)/np.maximum(np.ptp(xy,axis=0),1e-10))+center,depth


def sample_porous(rng):
    vertices = {}
    edges = set()
    for i in range(5):
        for j in range(4):
            center = [1.5 * i, np.sqrt(3) * (j + 0.5 * (i % 2))]
            ring = axis_poly(None, *center, 1, 6, 0)
            ids = [vertices.setdefault(tuple(p.round(6)), len(vertices)) for p in ring]
            for a, b in zip(ids, ids[1:] + ids[:1]):
                edges.add(tuple(sorted([a, b])))
    points = np.c_[np.array(list(vertices)) + rng.normal(0, 0.129, (len(vertices), 2)), rng.normal(0, 0.37, len(vertices))]
    layers = 2
    allpts = np.concatenate([points + [0.41 * k, -0.315 * k, 1.596 * k] for k in range(layers)])
    links = []
    for k in range(layers):
        links.extend(np.asarray(sorted(edges)) + k * len(points))
        if k:
            links.extend([[len(points) * (k - 1) + j, len(points) * k + j] for j in range(0, len(points), 3)])
    n = 22
    x, y = np.meshgrid(np.arange(n), np.arange(11))
    heights = 0.389 + rng.random(x.shape) ** 0.73
    return dict(a=dict(mesh=dict(points=allpts, edges=links, az=11, tilt=75), profiles=[heights, heights * rng.uniform(0.528, 1.18, x.shape)], labels=['Porous support', 'Initial state', 'Textured layer', 'Surface II'], agents=['A⁺', 'B⁺', 'X', 'Y', 'Input fragments', 'Local sites'], steps=['Assembly', 'Restructuring', 'Local view'], pattern=rng.uniform(0.4, 0.93, (9, 2)), weights=rng.uniform(0.81, 1.39, len(links))))


def porous_frame(ax,x,y,d,shade,c):
    p=d["mesh"]
    v,z=point_projection(p["points"],[x,y],[151,139],p["az"],p["tilt"])
    pairs=np.array(p["edges"])
    val=z[pairs].mean(axis=1);a=(val-val.min())/max(np.ptp(val),1.e-9)
    idx=np.argsort(a)[::-1]
    edges=pairs[idx];tones=[blend(c,PAPER,.03+.517*a[t]) for t in idx]
    glass_rods(ax,v,edges,tones,np.asarray(d["weights"])[idx]*shade,2.331)
    for j in np.argsort(z)[::-1][::2]:
        light_orb(ax,*v[j],shade*.83,blend(c,PAPER,.165),z=2.51,steps=3)


def surface_pillars(ax,x,y,depth,c,angular=False):
    a=np.asarray(depth,float)
    if a.ndim!=2 or min(a.shape)<2 or a.min()<0:raise ValueError("截面为非负高度网格")
    rows,cols=a.shape
    def grid(i,j):return np.array([x,y])+np.array([155,-68])*j/(cols-1)+np.array([79,47])*i/(rows-1)
    shape_fill(ax,[grid(0,0),grid(0,cols-1),grid(rows-1,cols-1),grid(rows-1,0)],blend(c,PAPER,.336),PAPER,1.151,z=1.934)
    e=np.array([7.4,-3.6])
    for k,(i,j) in enumerate(sorted(np.ndindex(rows,cols),key=lambda p:-grid(*p)[1])):
        u=grid(i,j)+[1.627*np.cos(j+i*.444),2.785*np.sin(j*1.681+i*.624)];h=a[i,j]*33
        v=u+[np.cos(j*.75+i*.318)*h*.265 if not angular else -5+np.sin(i+j*.758)*5,h]
        tone=blend(c,INK if (i+j)%3 else PAPER,.099+.091*np.sin(j+i))
        z=2.077+.004*k
        shape_fill(ax,[u-e*.6,v-e*.8,v+e*.6,u+e*.587],tone,z=z)
        shape_fill(ax,[u+e*.38,v+e*.44,v+e*.75,u+e*.97],blend(tone,INK,.281),z=z+.0009)
        shape_fill(ax,[u-.36*e,v-.445*e,v+.005*e,u-.127*e],blend(tone,PAPER,.448),z=z+.002)
        if not angular:plate_rect(ax,[v[0]-5,v[1]-2,10,6],fc=blend(c,PAPER,.172),ec="none",r=-1,z=z+.003)
    wire(ax,[grid(rows-1,0),grid(0,0),grid(0,cols-1)],PAPER,1.236,0,alpha=.76,z=3.34)


def draw_porous(ax,d,i):
    drawing_board(ax,751,432)
    cm=colors.LinearSegmentedColormap.from_list("gradient",[color(1),color(0),"#e2f2e9",color(0)])
    for k in range(139):plate_rect(ax,[k*751/139,0,5.79,432],fc=cm(k/139),ec="none",z=.106)
    for j,x in enumerate([378,658]):
        c=[color(2),color(3)][j]
        shape_fill(ax,[(x,294),(x-142,140),(x+65,119)],blend(c,PAPER,.615),ec=blend(c,PAPER,.674),z=.465,alpha=.512)
        porous_frame(ax,x,345,d,6.16,c)
        surface_pillars(ax,x-157,111,d["profiles"][j],color(1) if not j else color(3),bool(j))
        sheet_note(ax,x-44,24,d["labels"][j+2],12.31,blend(c,INK,.37),True)
    porous_frame(ax,90,250,d,2.554,"#8bb4c7")
    sheet_note(ax,92,158,d["labels"][0],12.396,color(2),True)
    for (x,y),(u,v),a,c,j in [((176,259),(294,309),21,"#7798b1",0),((468,341),(570,341),0,"#ba7845",1)]:
        wire(ax,[[x,y],[u,v]],blend(c,PAPER,.062),3.897,10.297)
        sheet_note(ax,(x+u)/2-6,y+40 if j==0 else y+26,d["steps"][j],11.73,blend(c,INK,.31),True,rot=a)
    sheet_note(ax,518,307,d["labels"][1],11.976,"#237598",True)
    v=[[61,385],[105,385],[123,414],[117,354]]
    glass_rods(ax,v,[[0,1],[1,2],[1,3]],"#542a61",2.78,2.71)
    for j,(x,y) in enumerate(v):light_orb(ax,x,y,6.394,"#dba4ec")
    for j,x in enumerate([29,156]):sheet_note(ax,x,396-30*j,d["agents"][j],12.131,"#493558",True)
    for j,y in enumerate([347,135]):sheet_note(ax,82,y,"+",19.25,"#887ea1",True)
    for j,(x,y) in enumerate(d["pattern"]):
        a=21+j%3*53+x*9;b=45+j//3*28+y*7
        sites=np.array([[a,b],[a+x*16,b+y*12],[a+24,b-3]])
        glass_rods(ax,sites,[[0,1],[1,2]],"#775b55",2.563,3.213)
        for k,p in enumerate(sites):light_orb(ax,*p,4.12,"#ab2d36" if k!=1 else color(2),z=3.613)
    sheet_note(ax,91,18,d["agents"][4],11.3,color(2),True)
    for j in range(2):
        p=np.array([[478+60*j,216],[491+60*j,211],[504+60*j,231]])
        glass_rods(ax,p,[[0,1],[1,2]],"#bf3130",3.34,3.418)
        for u in p:light_orb(ax,*u,5.67,"#df3637",z=3.671)
        sheet_note(ax,492+62*j,249,d["agents"][2+j],10.842,color(2))
    wire(ax,[[570,179],[683,173]],"#0c829d",2.526,13.72,z=4.273,bend=.386)
    sheet_note(ax,638,212,d["agents"][5],12.985,"#157194",True)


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


def mesh_lines(points,edges):
    xy=np.asarray(points,float);e=np.asarray(edges)
    if xy.ndim!=2 or xy.shape[1]!=2 or e.ndim!=2 or e.shape[1]!=2 or e.dtype.kind not in "iu" or e.min()<0 or e.max()>=len(xy):
        raise ValueError("边表需按点位行号从 0 开始，以整数索引配对")
    return xy[e]


DRAW = {
    'porous': draw_porous,
}
EXAMPLE = sample_porous
make_example = page_sample
render = page_render


if __name__ == "__main__":
    main()
