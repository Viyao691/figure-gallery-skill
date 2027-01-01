"""N02 · 反应循环与候选构型
独立示例 · A 风格接近。使用模拟数据，仅用于看画法。
Reference: https://www.nature.com/articles/s41467-025-66495-0/figures/1

python N02.py --data data.json --out figures --format svg pdf png
python N02.py --write-example copy.json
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
ID = 'N02'
SEED = 2
PALETTE = ['#E5298D', '#ACDAFD', '#D9C7E3', '#F6FFC9']
SIZE = (11.96, 5.19)
PANELS = [
    ('a', 'orbitNotes', (0.007, 0.036, 0.986, 0.958)),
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


def dark_tip(ax,p,q,c=INK,s=4.6,z=3):
    """随画板缩放的尖箭头。"""
    v=np.array(q,dtype=float)-p;v=v/max(np.linalg.norm(v),1e-10)
    w=np.array([-v[1],v[0]])
    shape_fill(ax,[q,q-s*2.718*v+s*w,q-s*2.117*v,q-s*2.718*v-s*w],c,z=z)
    wire(ax,[p,q-2.376*s*v],c,.686,0,z=z)


def sample_orbitNotes(rng):
    return dict(a=dict(turns=[35, 28, 94, 22, 37, 144], sites=['A', 'B', 'C', 'D', 'E', 'F'], node='Ar', centers=[1, 2, 1, 1, 2], top=['Model I', 'Model II'], base=['Bridge', 'Terminal', 'Stacked', 'Paired interface'], main='Products · two pathways', products=['P₁', 'P₂', 'P₃', 'P₄'], row_counts=[4, 4, 4, 3], tags=['e⁻', 'H⁺', 'OH', 'R'], right=['Coupled sites', 'Paired route', 'Return stage']))


def radial_site(ax,x,y,r,s,count=1,tag="",turn=90):
    blue="#388da9"
    if count==2:
        for sign in [-1,1]:
            radial_site(ax,x+sign*r*.723,y,r*.736,s,1,"",90-sign*19)
            light_orb(ax,x+sign*r*.172,y-sign*r*.084,.177*r,color(0),z=5)
        return
    for j,p in enumerate(axis_poly(ax,x,y,r*.727,3,turn)):
        wire(ax,[[x,y],p],blue,.66,0,z=2.18)
        shape_fill(ax,axis_poly(ax,*p,r*.336,6,turn),PAPER,blue,.568,2.35)
        light_orb(ax,*p,r*.246,"#b7e5fe",edge="#b2e3f9",z=2.46,steps=3)
        sheet_note(ax,*p,s,r*.18,blue)
    sheet_note(ax,x,y+1.1,tag or "•",r*.202,blue)


def surface_unit(ax,x,y,n,config):
    for j in (2,1,0):
        for k in range(n):
            u=x+(k-(n-1)*.5)*20+(j-1)*6
            light_orb(ax,u,y+j*12,12.1,"#aadafc",10.65,edge="#6fb9e4",z=1.7-j*.15)
    sx=x+(16 if config==1 else -7)
    for j in [-1,1]:
        p=[sx+j*15,y+42+(11*j if config==1 else 0)]
        shape_fill(ax,[[x+j*(19 if config==2 else 7),y+9],[p[0]-5,p[1]],[p[0]+5,p[1]]],"#28229b",z=2.1)
        light_orb(ax,*p,9.42,"#ebbeda",z=3)
    wire(ax,[[sx-6,y+42-(5 if config==1 else 0)],[sx+6,y+42+(5 if config==1 else 0)]],color(0),.853,0,ls="--")
    light_orb(ax,x,y+12,8.11,"#ffa652",z=2.45)
    sheet_note(ax,x,y+12,"X",7.31)


def draw_orbitNotes(ax,d,i):
    drawing_board(ax,1000,420)
    for j,(a,x,y,w,h,c) in enumerate([("a",1,293,467,126,"#59cbeb"),("b",524,158,475,261,"#eaac4f"),
                        ("d",1,1,462,287,"#c27adb"),("e",529,1,470,151,"#ed60b2")]):
        plate_rect(ax,[x,y,w,h],fc=blend(c,PAPER,.895),ec=c,lw=.721,r=8,z=0,pattern=(0,(3,4)))
        sheet_note(ax,x+(14 if x<10 else 187),y+h-14,a,12,b=True,ha="left")
    p=(501,210)
    plate_rect(ax,[288,-3,426,426],fc=PAPER,ec="none",r=-1,z=.3)
    widths=vector(d["turns"],minimum=6)
    if any(widths<=0) or len(d["sites"])!=len(widths):raise ValueError("环路节点与正权重需一一对应")
    small=np.r_[0,np.cumsum(widths)]*360/sum(widths)
    for k,(u,v,fc) in enumerate([(25,155,"#fbefef"),(156,210,"#fcffe2"),(211,329,"#eefaff"),(330,383,"#ece6f8")]):
        ax.add_patch(patches.Wedge(p,207,u,v,width=89,ec=["#da8dcc","#ec9780","#79d1ea","#c19add"][k],fc=fc,lw=.68,zorder=.57))
    sheet_note(ax,501,405,"c",12,b=True)
    for j,(x,y,ang) in enumerate([(422,351,35),(585,347,90),(342,211,90),(668,211,90)]):
        radial_site(ax,x,y,42.4,d["node"],d["centers"][j],d["tags"][2] if j>=2 else "",ang)
    for j,start in enumerate([0,63,117,180]):
        a=np.deg2rad(start+(-4 if j<2 else 4));u=np.array([np.cos(a),np.sin(a)])
        dark_tip(ax,p+u*85,p+u*117,"#211986",5.8)
    for j,ang in enumerate([90,210,330]):
        a=np.deg2rad(ang);x,y=p+np.array([np.cos(a),np.sin(a)])*(41.8 if j==2 else 49.3)
        radial_site(ax,x,y,29.7,d["node"],d["centers"][4] if j==2 else 1)
    for k,(u,v) in enumerate(zip(small,small[1:])):
        a=np.deg2rad(41-np.linspace(u+2,v-2,49))
        t=np.c_[np.cos(a),np.sin(a)]
        path=p+t*87
        wire(ax,path[:-5],color(0),1.17,0,z=2.98)
        dark_tip(ax,path[-7],path[-1],color(0),3.73)
        sheet_note(ax,*(p+99*t[len(t)//2]),d["sites"][k],8.93)
    dark_tip(ax,[500,124],[482,98],color(0),4.63)
    sheet_note(ax,501,84,d["main"],9.47,"#1c2682",True)
    for j,(x,y) in enumerate([(396,75),(469,44),(539,44),(608,75)]):
        ts=axis_poly(ax,x,y,17,4,22)
        for k,u in enumerate(ts[:2+j%2]):
            wire(ax,[[x,y],u],"#4199a0",3.51,0)
            light_orb(ax,*u,6.52,"#a4e0e1",z=3.1)
        light_orb(ax,x,y,10.5,["#603cbb","#bb79e4","#e95c64","#ea504f"][j],z=3.25)
        sheet_note(ax,x,y-23,d["products"][j],9.46,"#203998")
    for j,c in enumerate(["#e5f547","#c39fce"]):
        x=76+135*j
        ruffle_disc(ax,x,359,43,c,6,.146,.695)
        for k in [-1,1]:
            shape_fill(ax,axis_poly(ax,x+k*15,371-j*12,15,6,90),blend(c),c,.66)
            light_orb(ax,x+k*13,384-j*6,9.29,"#f6ddec",z=4.3)
        wire(ax,[[x-9,379],[x+53,344 if not j else 388]],color(0),1.075,9.18,bend=.363)
        sheet_note(ax,x,309,d["top"][j],10.85)
        sheet_note(ax,x-48,355,d["tags"][0],8.4)
    plate_rect(ax,[126,330,37,17],"Q₁","#fcfcfc","#f5b8d0",8.41,.46,-1)
    plate_rect(ax,[272,342,37,17],"Q₂","#fcfcfc","#f5b8d0",8.41,.46,-1)
    wire(ax,[[263,388],[291,361]],color(0),.95,7.14,bend=-.437)
    for j,(x,y) in enumerate([(80,191),(218,191),(82,67),(225,74)]):
        surface_unit(ax,x,y,d["row_counts"][j],j)
        if j==3:surface_unit(ax,269,37,3,1)
        sheet_note(ax,x,y-(55 if j==3 else 26),d["base"][j],9.51)
    for j,(x,y,k) in enumerate([(728,360,1),(826,362,1),(937,363,2),(950,270,1),(833,203,2)]):
        radial_site(ax,x,y,39.3,d["node"],k,turn=90+j%2*37)
    wire(ax,[[742,368],[783,368]],INK,1,7.58)
    light_orb(ax,760,381,6.73,color(0))
    light_orb(ax,773,381,6.73,color(0))
    sheet_note(ax,852,316,d["right"][0],9.16)
    shape_fill(ax,axis_poly(ax,835,276,29),PAPER,"#081b69",.66,ls="--")
    for x in (781,799,870,888):
        wire(ax,[[x,268],[x,284]],"#141556",1.45,0)
        wire(ax,[[x-8,276],[x+8,276]],"#141556",.88,0)
    sheet_note(ax,932,194,d["right"][1],9.11)
    for j,(x,y) in enumerate([(733,45),(771,45),(740,101),(782,103)]):
        shape_fill(ax,axis_poly(ax,x,y,21,6,31),["#feffbc","#a7d590"][j//2],INK,.658)
        wire(ax,[[x,y+18],[x+6,y+31],[x-1,y+36]],INK,.81,0)
    sheet_note(ax,756,14,d["right"][2],8.92)
    for y in (52,57,62):wire(ax,[[804,y],[825,y]],color(0),.712,0)
    for j,(x,y) in enumerate([(855,55),(900,121),(957,53)]):
        for k in (-1,1):
            light_orb(ax,x+17*k,y,10,color(1))
            sheet_note(ax,x+17*k,y,d["tags"][3],8.31,"#203998")
    for j,(a,b) in enumerate([((847,72),(876,113)),((928,118),(956,75)),((941,36),(877,37))]):
        wire(ax,[a,b],color(0),1.03,7.16,bend=-.318)
    sheet_note(ax,900,74,d["tags"][1],8.84)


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
    'orbitNotes': draw_orbitNotes,
}
EXAMPLE = sample_orbitNotes
make_example = page_sample
render = page_render


if __name__ == "__main__":
    main()
