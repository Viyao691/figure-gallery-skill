"""N93 · 多材料器件的分层结构与变形证据
独立示例 · B 部分接近。使用模拟数据，仅用于看画法。
Reference: https://www.nature.com/articles/s41467-024-48903-z/figures/2

python N93.py --data data.json --out figures --format svg pdf png
python N93.py --write-example copy.json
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
ID = 'N93'
SEED = 93
PALETTE = ['#0002FD', '#DBF3FB', '#5A6579', '#984807']
SIZE = (10.383, 11.885)
PANELS = [
    ('a', 'layerRobots', (0.012, 0.79, 0.981, 0.203)),
    ('b', 'devicePhotos', (0.006, 0.566, 0.986, 0.219)),
    ('c', 'bendResponse', (0.007, 0.047, 0.986, 0.504)),
]
MARKS = [[], [], []]
DESIGN = {}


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


def board_axis(ax,box,fs=6.75,frame=False,ticks=4):
    left,bottom,width,height=box
    u,v=ax.get_xlim();x,y=ax.get_ylim()
    b=subpanel(ax,[(left-u)/(v-u),(bottom-x)/(y-x),width/(v-u),height/(y-x)],fs,frame,ticks)
    b.set_zorder(5);return b


def mock_texture(ax,box,seed,palette=None,z=1.423,mode="grain",detail=57):
    """与任何原始影像无关的合成纹理。正式模式在调用此函数前必须读取素材。"""
    rng=np.random.default_rng(seed)
    x,y,w,h=box;nx=detail;ny=max(9,round(detail*h/w))
    a,b=np.meshgrid(np.linspace(0,1,nx),np.linspace(0,1,ny))
    v=rng.normal(0,.396,(ny,nx))
    if mode=="grain":v+=.23*np.cos(29*a+12*b)
    if mode=="stripe":v+=.423*np.cos(72*b+np.sin(34*a))
    if mode=="frame":v+=.527*np.cos(6.421*b+7.24*np.sin(a*2.115))+.37*np.sin(9*a+4*b)
    if mode=="spot":
        v*=.235
        for _ in range(36):
            u,r=rng.random(2)
            v+=rng.uniform(.21,1.34)*np.exp(-((a-u)**2+(b-r)**2)*rng.uniform(100,1200))
        v-=.665
    if mode=="cut":
        v*=.28
        for u,r,dx,dy,tone in [(.5,.5,.394,.466,.736),(.5,.5,.37,.427,-.382),(.29,.44,.086,.231,.292),(.688,.433,.087,.22,.258),
                                   (.55,.67,.18,.077,-.295),(.5,.64,.029,.26,.417)]:
            v+=np.where(((a-u)/dx)**2+((b-r)/dy)**2<1,tone,0)
        v-=.961
    cmap=colors.LinearSegmentedColormap.from_list("sample",palette or ["#0d0e12","#8b8b8c","#f7f7f7"])
    ax.pcolormesh(np.linspace(x,x+w,nx+1),np.linspace(y,y+h,ny+1),v,vmin=-.986,vmax=.987,cmap=cmap,zorder=z)


def film_chip(ax,x,y,w,h,c,z=2,pattern=False):
    u=.221*w;b=.43*h
    p=np.array([[x,y+b],[x+.636*w,y],[x+w,y+.517*h],[x+u,y+h]])
    shape_fill(ax,p-[0,3],blend(c,INK,.241),INK,.484,z)
    shape_fill(ax,p,c,blend(c,INK,.194),.527,z+.061)
    if pattern:
        for j in np.linspace(.13,.87,6):
            wire(ax,[p[0]*(1-j)+p[1]*j,p[3]*(1-j)+p[2]*j],blend(c,INK,.276),.689,0,z=z+.088)
    return p


def sample_actuationPlate(rng):
    a = dict(materials=[['#a5a392', '#dc6f49', '#b91d31', '#d9b8bd'], ['#8bafc4', '#6c94ae', '#c0c5c0', '#e6c24a']], headings=['Layered substrate', 'Layered device', 'Assembly'], labels=['Support', 'Signal layer', 'Film', 'Cover'], angle=14)
    b = dict(assets=media_slots(['Array', 'Patterned film', 'Folded device'], 'contain'), tags=['Input', 'Drive', 'Response'])
    t = np.linspace(0, 1, 73)
    c = dict(assets=media_slots(['Top I', 'Top II', 'Top III', 'Top IV', 'Side I', 'Side II', 'Test piece']), angles=[0.12, 0.88, 1.78, 1.41, 0.267, 0.851], x=t * 100, curve=[110 / (1 + np.exp(-k * (t - 0.43 - j * 0.062))) + rng.normal(0, 2.18, len(t)) for j, k in enumerate([9, 19, 24])], xlabel='Temperature (°C)', ylabel='Angle (°)', tones=['#929aa0', '#447ea7', '#e8b347'])
    return dict(a=a, b=b, c=c)


def draw_layerRobots(ax,d,i):
    drawing_board(ax,510,117)
    for k,items in enumerate(d["materials"]):
        x=2+185*k
        panel_stamp(ax,x,116,"AB"[k],9.68)
        sheet_note(ax,x+81,111,d["headings"][k],8.19)
        for j,tone in enumerate(items):
            a=(x+7 if not k else x+67)+j*4.48;y=6+j*17
            film_chip(ax,a,y,88,43,tone,1.037+j*.28,j%2)
            u=x+112 if not k else x+4
            sheet_note(ax,u,y+23,d["labels"][j],6.743,ha="left")
            wire(ax,[(u-3 if not k else u+49,y+23),(a+69 if not k else a+18,y+22)],INK,.468,3.96,z=3.121)
    panel_stamp(ax,357,116,"C",9.57)
    sheet_note(ax,430,110,d["headings"][2],8.329)
    for t in np.deg2rad(np.arange(6)*60+d["angle"]):
        c=np.array([431,54]);v=np.array([np.cos(t),np.sin(t)])
        wire(ax,[c,c+v*43],"#b0b3b3",11.35,0,z=1.21)
        for h,s in enumerate(["#dd3552","#303d74"]):
            p=c+(h-.5)*6*v[::-1]*[1,-1]
            wire(ax,[p,p+v*33],s,.957,0,z=1.23)
        plate_rect(ax,[*(c+v*42-7),14,14],fc="#dde1e3",ec="#42444b",r=3,z=2.432)
    light_orb(ax,*c,13,"#969baa")


def radial_device(ax,x,y,r,amount,shade=False,z=2.582):
    for j,t in enumerate(np.arange(6)*np.pi/3+amount*.37):
        u=np.array([np.cos(t),np.sin(t)]);v=u[::-1]*[1,-1]
        p=np.array([x,y])
        for k in range(7):
            a=k/7;b=(k+1)/7
            pt=lambda f:p+u*r*f*(1-.39*amount*f)+v*r*.271*amount*f**2
            tone=colors.hsv_to_rgb([.67-.57*min(1,amount*a*.68),.942,.956]) if shade else blend("#b67615",PAPER,.471*a)
            shape_fill(ax,[pt(a)+v*r*.12,pt(b)+v*r*.12,pt(b)-v*r*.12,pt(a)-v*r*.12],tone,tone,.447,z)
    light_orb(ax,x,y,r*.197,"#2222de" if shade else "#c8a145",z=z+.136)


def draw_devicePhotos(ax,d,i):
    drawing_board(ax,513,127)
    for j,s in enumerate(d["tags"]):
        x=2+57*j
        plate_rect(ax,[x,11,54,108],fc="#fafafa",ec="#a3a3a3",lw=.591)
        sheet_note(ax,x+27,101,s,7.982)
        if j<2:wire(ax,[(x+27,91),(x+27,35)],"#6b7075",1.246,6.381)
        tier_net(ax,x+10,45,35,31,[2,3,2],"#73668a",2.04)
    for j in range(3):
        x=179+111*j;box=[x,5,108,114]
        if not artwork(ax,d,j,box):
            mock_texture(ax,box,431+j,["#aba191","#d5d3cb","#f3f1e9"] if j!=2 else ["#b38237","#ddad68","#c36120"],z=.716,detail=32)
            radial_device(ax,x+54,58,47,.25+j*.51)
        panel_stamp(ax,x+4,114,"EFG"[j],8.817,back="#ffffffb8")
    panel_stamp(ax,2,123,"D",9.227)


def draw_bendResponse(ax,d,i):
    drawing_board(ax,519,299)
    panel_stamp(ax,3,296,"H",9.667)
    for j in range(5):
        soft_path(ax,[(16,217),(37,217),(53,217+j*5),(77,219+j*14)],blend("#cca03d",INK,.081*j),2.772)
    wire(ax,[(66,221),(80,271)],"#be2733",1.071,6.8,bend=.237)
    q=board_axis(ax,[31,130,77,72],5.842,True,3)
    for v,tone in zip(d["curve"],d["tones"]):q.plot(d["x"],v,c=tone,lw=1.16)
    q.set_xlabel(d["xlabel"],fontsize=6.55,labelpad=.477);q.set_ylabel(d["ylabel"],fontsize=6.32,labelpad=.962)
    for j,angle in enumerate(d["angles"]):
        x=124+196*(j//2) if j<4 else 3;y=(211 if j%2==0 else 126) if j<4 else (55 if j==4 else 4)
        w=95;h=81 if j<4 else 49
        if not artwork(ax,d,j,[x,y,w,h]):
            tinted_poly(ax,[[x,y],[x+w,y],[x+w,y+h],[x,y+h]],"#19191c","#424449")
            radial_device(ax,x+.5*w,y+.5*h,.447*min(w,h),angle)
        plate_rect(ax,[x+97,y,w,h],fc=PAPER,ec=INK,lw=.472,z=.713)
        radial_device(ax,x+145,y+.5*h,.485*min(w,h),angle,True)
        if j%2==0:panel_stamp(ax,x+3,y+h-3,"IJK"[j//2],9.548,back="#ffffffd6")
    for k in range(2):
        x=214+153*k;panel_stamp(ax,x-4,100,"LM"[k],9.634)
        for j,c in enumerate(["#8495b1","#e6e6e0","#f1c3b4"]):
            film_chip(ax,x+5+j*12,12+j*19,78,36,c,z=1.72+j*.241,pattern=True)
    if not artwork(ax,d,6,[467,5,50,88]):
        mock_texture(ax,[467,5,50,88],6409,["#757570","#d0d0c5","#ffffff"],mode="stripe",detail=32)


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


def tier_net(ax,x,y,w,h,layers,c=INK,r=3,full=True):
    for j,n in enumerate(layers):
        if n<1 or len(layers)<2:raise ValueError("给出至少两列，节点数为正数")
        xx=x+w*j/(len(layers)-1)
        t=np.linspace(-1,1,n) if n>1 else np.array([0.])
        ys=y+.5*h+.5*h*n/max(layers)*t
        if j:
            for a in last:
                for k,b in enumerate(ys):
                    if full or abs(a-b)<.517*h:wire(ax,[[left,a],[xx,b]],c,.388,0,z=2.21)
        for u in ys:plate_rect(ax,[xx-r,u-r,2*r,2*r],fc=PAPER,ec=c,lw=.722,r=-1,z=2.46)
        last=ys;left=xx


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


def panel_stamp(ax,x,y,s,fs=10,c=INK,back=None,va="top",z=6):
    args=dict(bbox=dict(fc=back,ec="none",pad=1.83)) if back else {}
    sheet_note(ax,x,y,s,fs,c,True,ha="left",va=va,z=z,**args)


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
    'bendResponse': draw_bendResponse,
    'devicePhotos': draw_devicePhotos,
    'layerRobots': draw_layerRobots,
}
EXAMPLE = sample_actuationPlate
make_example = page_sample
render = page_render


if __name__ == "__main__":
    main()
