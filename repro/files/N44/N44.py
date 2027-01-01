"""N44 · 材料发现的闭环算法与证据组图
独立示例 · A 风格接近。使用模拟数据，仅用于看画法。
Reference: https://www.nature.com/articles/s41586-023-06735-9/figures/1

python N44.py --data data.json --out figures --format svg pdf png
python N44.py --write-example copy.json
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
ID = 'N44'
SEED = 44
PALETTE = ['#482364', '#6061AC', '#B5C6E0', '#68BD45']
SIZE = (10.826, 10.737)
PANELS = [
    ('a', 'dualPipeline', (0.011, 0.683, 0.981, 0.31)),
    ('b', 'candidateCounts', (0.095, 0.424, 0.368, 0.221)),
    ('c', 'crystalArray', (0.522, 0.354, 0.469, 0.319)),
    ('d', 'arrayPrecision', (0.078, 0.07, 0.382, 0.213)),
    ('e', 'evaluationError', (0.567, 0.07, 0.42, 0.213)),
]
MARKS = [[0.009, 0.992], [0.007, 0.664], [0.492, 0.666], [0.007, 0.325], [0.497, 0.325]]
DESIGN = {'font': 9.26, 'letter': 12.8}


def color(i):
    return PALETTE[i % len(PALETTE)]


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


def motif_example(rng,k,n=10):
    points=[];edges=[];groups=[];radii=[]
    for j in range(n):
        p=[2.467*(j%3),2.114*((j//3)%3),rng.uniform(-.646,.646)+2.*(j//9)]
        if k%2:p[0]+=1.183*((j//3)%2)
        start=len(points);points.append(p);groups.append(0);radii.append([5.87,3.132,5.55,6.52,6.105,3.52][k])
        for t in np.deg2rad(np.linspace(0,360,[4,3,3,4,4,3][k],endpoint=False)+32*k):
            edges.append([start,len(points)])
            points.append(np.array(p)+[1.08*np.cos(t),1.06*np.sin(t),.75*np.sin(t+1.2*k)])
            groups.append(1+int(rng.random()>.85));radii.append([2.13,2.8,3.72,3.14,2.64,2.29][k])
        if j>0 and j%3:edges.append([start,start-2])
    return dict(points=points,edges=edges,r=radii,group=groups,az=rng.uniform(-31,36),tilt=rng.uniform(26,67),
               colors=[["#7b349d","#42c845","#9bc942"],["#9a71bb","#f4e500","#70bd3e"],["#733858","#915890","#308446"],
                       ["#72378d","#a2cd39","#d82027"],["#b70f81","#ec1211","#afad4d"],["#93889f","#7471c0","#95a15a"]][k])


def sample_crystal(rng):
    x = np.arange(2018, 2023, 0.2)
    a = np.r_[np.linspace(21000, 31930, 13), np.zeros(12)]
    b = np.r_[np.zeros(13), np.full(5, 31540), 47370, 112490, 294210, 352124, 352806, 373890, 381410]
    return dict(a=dict(names=['Structural pipeline', 'Compositional pipeline', 'Candidates', 'Graph', 'Stability', 'Repeat for active learning'], modules=['GNN', 'DFT', 'Structure\ndatabase', 'Energy models', 'Stable structures', 'Interaction potentials'], slots=[2, 3, 2, 1], expression='A₂B₃'), b=dict(x=x, earlier=a, novel=b, labels=['External database', 'New method'], xlabel='Year', ylabel='Number of candidates'), c=dict(cells=[motif_example(rng, j, 9) for j in range(6)], labels=names(6, 'Cell ')), d=dict(y=[[0.109, 0.012], [0.82, 0.49]], groups=['3', '6'], names=['Reference', 'New method'], xlabel='Precision of prediction', ylabel='Unique elements'), e=dict(lines=[dict(x=[571, 1430, 7770, 62200], y=[357, 304, 156, 95]), dict(x=[35839, 66880, 367300, 3512300, 8942000], y=[74, 63, 44, 32, 29])], names=['Reference', 'New method'], xlabel='Training set size', ylabel='External MAE (meV per atom)'))


def example_group(ax,x,y,k):
    for j,t in enumerate(axis_poly(ax,x,y,14.31,6,29)):
        light_orb(ax,*t,7.897,["#7985a2","#aaaeb5","#e9b068","#7d9c78"][k if j%4==1 else 0],z=2.36)
    light_orb(ax,x,y,9.11,"#808087",z=2.48)


def draw_dualPipeline(ax,d,i):
    drawing_board(ax,656,198)
    c=color(2);m=d["modules"];s=d["names"]
    for k,y in enumerate([159,59]):
        plate_rect(ax,[94,y-26,234,53],fc=PAPER,ec="#648bef",r=8,lw=.783,z=.432)
        sheet_note(ax,212,y+35,s[k],11.032)
        wire(ax,[[68,110],[68,y],[94,y]],INK,.767,7.877)
        wire(ax,[[328,y],[358,y],[358,128 if not k else 87]],INK,.851,7.696)
        x=236 if not k else 178
        v=[[x-12,y+12],[x+12,y+12],[x,y-11]]
        for j in [0,1]:wire(ax,[v[j],v[1-j] if k==j else v[2]],INK,.849,0)
        wire(ax,[v[1],v[2]],INK,.817,0)
        for j,p in enumerate(v):light_orb(ax,*p,6.4,["#e1a25c","#5a978b","#9fa0b2"][j])
        sheet_note(ax,x,y-21,s[3],8.444)
        sheet_note(ax,x+40,y+13,m[0],9.98)
        wire(ax,[[x+18,y],[x+41,y]],INK,.851,7.966)
        sheet_note(ax,x+64,y,s[4],8.697)
    for k,(x,y) in enumerate([(119,163),(181,164),(305,58)]):example_group(ax,x,y,d["slots"][k])
    for x in [141,204]:wire(ax,[[x,160],[x+16,160]],INK,.862,6.497)
    sheet_note(ax,181,138,s[2],8.585)
    sheet_note(ax,119,59,d["expression"],9.351)
    wire(ax,[[141,59],[157,59]],INK,.841,6.544)
    wire(ax,[[265,59],[281,59]],INK,.838,6.424)
    plate_rect(ax,[58,99,20,20],fc=PAPER,ec=INK,r=-1)
    plate_rect(ax,[339,88,38,40],m[1],PAPER,"#6797fa",9.526,r=4)
    plate_rect(ax,[398,84,64,44],m[2],PAPER,"#6797fa",9.174,r=5)
    for j in range(3):plate_rect(ax,[398,117+j*3,64,12],fc=PAPER,ec="#6797fa",lw=.573,r=-1)
    wire(ax,[[377,108],[396,108]],INK,.816,7.11)
    for j in range(3):
        y=136-29*j
        plate_rect(ax,[490,y-13,150,26],m[j+3],PAPER,INK,10.43,r=4)
        wire(ax,[[462,108],[474,108],[474,y],[490,y]],INK,.866,6.676)
    wire(ax,[[558,149],[558,173],[294,173]],INK,.776,6.621,"--")
    wire(ax,[[430,84],[430,19],[46,19],[46,109],[58,109]],INK,.859,6.782,"--")
    sheet_note(ax,230,7,d["names"][5],9.672)


def draw_candidateCounts(ax,d,i):
    from matplotlib.ticker import StrMethodFormatter
    x=vector(d["x"],minimum=2)
    if min(np.diff(x))<=0:raise ValueError("时间按递增顺序输入")
    a=vector(d["earlier"]);b=vector(d["novel"])
    for j,v in enumerate([a,b]):
        ax.bar(x,v,.959*min(np.diff(x)),bottom=a if j else None,color=color(1-j),edgecolor=PAPER,lw=.216,label=d["labels"][j])
    ax.set_xlim(x[0]-.55*np.diff(x)[0],x[-1]+.56*np.diff(x)[-1])
    ax.yaxis.set_major_formatter(StrMethodFormatter("{x:,.0f}"))
    ax.xaxis.set_major_locator(MaxNLocator(5,integer=True))
    ax.legend(loc="upper left",fontsize=9.41,handlelength=1.41,labelspacing=.244)
    axis_names(ax,d,9.938)


def draw_crystalArray(ax,d,i):
    drawing_board(ax,314,209)
    for j,cell in enumerate(d["cells"]):
        x=53+104*(j%3);y=166-105*(j//3)
        pts,depth=point_projection(cell["points"],[x,y],[83,68],cell["az"],cell["tilt"])
        glass_rods(ax,pts,cell["edges"],"#857587",1.003,2)
        for k in np.argsort(depth)[::-1]:
            light_orb(ax,*pts[k],cell["r"][k],cell["colors"][cell["group"][k]],z=2.25+.018*k,steps=4)
        sheet_note(ax,x,y-47,d["labels"][j],9.85)


def draw_arrayPrecision(ax,d,i):
    from matplotlib.ticker import PercentFormatter
    n=len(d["groups"]);y=np.arange(n)
    for j,v in enumerate(d["y"]):
        ax.barh(y+(j-.5)*.318,v,height=.316,color=color(1-j),label=d["names"][j])
    ax.invert_yaxis()
    ax.set_yticks(y,d["groups"])
    ax.set_ylim(n-.53,-.48)
    ax.set_xticks([.1,.3,.5,.7,.9]);ax.set_xlim(0,1.022)
    ax.xaxis.set_major_formatter(PercentFormatter(1,decimals=0))
    ax.legend(fontsize=8.76,loc="upper right",handlelength=1.477,labelspacing=.183,borderaxespad=.206)
    axis_names(ax,d,9.431)


def draw_evaluationError(ax,d,i):
    from matplotlib.ticker import LogLocator,ScalarFormatter,NullLocator
    for j,u in enumerate(d["lines"]):
        x,y=paired(u)
        if min(x)<=0 or min(y)<=0:raise ValueError("双对数坐标需正数")
        ax.scatter(x,y,c=color(1-j),s=47.38,ec=PAPER,lw=.461,label=d["names"][j])
    ax.set_xscale("log");ax.set_yscale("log",base=2)
    ax.yaxis.set_major_locator(LogLocator(base=2))
    ax.yaxis.set_major_formatter(ScalarFormatter())
    ax.yaxis.set_minor_locator(NullLocator())
    ax.xaxis.set_major_locator(LogLocator(base=10,numticks=6));ax.xaxis.set_minor_locator(NullLocator())
    ax.legend(fontsize=8.966,loc="upper right",handlelength=1,labelspacing=.26)
    axis_names(ax,d,9.633)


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


def axis_names(ax,d,fs=8.3):
    if d.get('xlabel'):ax.set_xlabel(d['xlabel'],fontsize=fs,labelpad=2.7)
    if d.get('ylabel'):ax.set_ylabel(d['ylabel'],fontsize=fs,labelpad=2.7)
    if d.get('title'):ax.set_title(d['title'],fontsize=d.get('title_size',fs),pad=d.get('pad',4),weight=d.get('weight','normal'))
    if 'xlim' in d:ax.set_xlim(*d['xlim'])
    if 'ylim' in d:ax.set_ylim(*d['ylim'])


def mesh_lines(points,edges):
    xy=np.asarray(points,float);e=np.asarray(edges)
    if xy.ndim!=2 or xy.shape[1]!=2 or e.ndim!=2 or e.shape[1]!=2 or e.dtype.kind not in "iu" or e.min()<0 or e.max()>=len(xy):
        raise ValueError("边表需按点位行号从 0 开始，以整数索引配对")
    return xy[e]


DRAW = {
    'arrayPrecision': draw_arrayPrecision,
    'candidateCounts': draw_candidateCounts,
    'crystalArray': draw_crystalArray,
    'dualPipeline': draw_dualPipeline,
    'evaluationError': draw_evaluationError,
}
EXAMPLE = sample_crystal
make_example = page_sample
render = page_render


if __name__ == "__main__":
    main()
