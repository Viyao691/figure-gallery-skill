"""N335 · 微塑料捕集装置的运动循环
独立示例 · A 风格接近。使用模拟数据，仅用于看画法。
Reference: https://www.nature.com/articles/s41467-025-61899-4/figures/1

python N335.py --data data.json --out figures --format svg pdf png
python N335.py --write-example copy.json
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
ID = 'N335'
SEED = 335
PALETTE = ['#75BAE8', '#F1868B', '#F0FF4A', '#D6D8FF']
SIZE = (7.563, 11.94)
PANELS = [
    ('a', 'floatCycle', (0.01, 0.032, 0.978, 0.955)),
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


def dark_tip(ax,p,q,c=INK,s=4.6,z=3):
    """随画板缩放的尖箭头。"""
    v=np.array(q,dtype=float)-p;v=v/max(np.linalg.norm(v),1e-10)
    w=np.array([-v[1],v[0]])
    shape_fill(ax,[q,q-s*2.718*v+s*w,q-s*2.117*v,q-s*2.718*v-s*w],c,z=z)
    wire(ax,[p,q-2.376*s*v],c,.686,0,z=z)


def sample_floatCycle(rng):
    return dict(a=dict(capsules=[[43, 547, 0, 0.58], [119, 599, 29, 0.86], [171, 689, 0, 0.94], [296, 690, 0, 0.916], [342, 602, -18, 0.68], [408, 545, 0, 0.46]], stages=['Uptake', 'Ascending', 'Degradation', 'Descending'], labels=['Particles', 'Swelling', 'Oxygen storage', 'Ascent', 'Oxidation', 'Collapse', 'Release', 'Descent', 'Next cycle', 'UV', 'IR heat'], sample=rng.uniform(-1, 1, (71, 2)), grit=rng.uniform([0, 518], [453, 545], (59, 2)), fill=[0.91, 0.63, 0.74, 0.51, 0.18], bubbles=6))


def fibre_block(ax,x,y,r,turn,d,amount,pink=True,net=True,z=3):
    m=np.deg2rad(turn)
    def p(q):return r*(np.array(q) @ np.array([[np.cos(m),np.sin(m)],[-np.sin(m),np.cos(m)]]))+[x,y]
    inds=np.asarray(d["sample"])
    a=32 if net else 22
    shape_fill(ax,p([(-a,-14),(a,-14),(a,14),(-a,14)]),"#17141d","#111111",1.56,z)
    if net:
        for j in range(-26,31,6):
            wire(ax,p([(j-4,-12),(j,4),(j-2,12)]),"#d8d8de",.52,0,z=z+.1)
        for k in (-7,-2,3,10):wire(ax,p([(-30,k-2),(-10,k+2),(30,k-2)]),"#c1b9d0",.47,0,z=z+.1)
    q=p(inds[:int(amount*len(inds))]*[a*.874,11.3])
    ax.scatter(*q.T,c=["#fb26e5" if pink and k%3==0 else "#c88c47" for k in range(len(q))],
               s=(r*3.31)**2,edgecolors="#fbe3de",lw=.212,zorder=z+.2)


def energy_ray(ax,p,q,c):
    w=np.array(q)-p;u=w/np.linalg.norm(w)
    t=np.linspace(0,.791,96)[:,None]
    wire(ax,np.array(p)+t*w+2.2*np.sin(29*t)*[-u[1],u[0]],c,1.24,0)
    wire(ax,[np.array(p)+.786*w,q],c,1.254,8.61)


def draw_floatCycle(ax,d,i):
    drawing_board(ax,458,721);lab=d["labels"];st=d["stages"]
    tinted_poly(ax,[(0,517),(458,517),(458,696),(0,696)],"#a0def7","#74b2e8")
    t=np.linspace(0,458,128)
    for j in range(5):
        wire(ax,np.c_[t,696-j*2+2.58*np.sin(t/46+j*.6)],["#425ef9","#9ddafa","#405ee5","#2965e1","#84aadf"][j],1.715,0,z=1.24)
    tinted_poly(ax,[(0,507),(458,507)]+list(zip(t[::-1],556+5*np.sin(t[::-1]/37)+1.2*np.sin(t[::-1]/6))),"#f4ff3e","#a7a925")
    ax.scatter(*np.array(d["grit"]).T,c="#ff3fdf",ec=PAPER,s=12,lw=.275,zorder=2.21)
    pts=np.asarray(d["capsules"])
    for j,(x,y,turn,f) in enumerate(pts):
        fibre_block(ax,x,y,.485*f,turn,d,.62,j<3,j<3)
        if j in (1,3):
            for n in range(d["bubbles"]):
                light_orb(ax,x+10*np.cos(n*2.19),y+8+8*(n%3),2.356,"#91aecd",edge="#6285b2")
        if j==len(pts)-1:break
        a=np.array([x,y]);v=pts[j+1,:2]-a;u=v/np.linalg.norm(v);w=np.array([-u[1],u[0]])
        c="#df2843" if j in (2,3) else "#3930de"
        for k in range(12):
            n=a+v*(.755-.464*(k+1)/12)-4*w*np.sin(np.pi*(k+1)/12)
            wire(ax,[n,n+.055*v],blend(c,PAPER,.057*k),8.934,0,z=1.713)
        dark_tip(ax,a+.683*v,a+.821*v,c,7.533)
    for j,(x,y) in enumerate([(40,577),(168,590),(234,657),(294,588)]):
        sheet_note(ax,x,y,(lab[0]+"\n" if j in (0,2) else "")+st[j]+"\n"+chr(97+j),9.262)
    energy_ray(ax,[118,718],pts[2,:2]+[-8,6],"black")
    energy_ray(ax,[353,718],pts[3,:2]+[12,7],"red")
    for x,k in [(100,9),(377,10)]:sheet_note(ax,x,714,lab[k],9.22)
    sheet_note(ax,414,583,lab[8],9.716)
    wire(ax,[(421,557),(451,585)],"#4826ec",5.828,18,bend=.2)
    for j,y in enumerate([384,257,130,3]):
        plate_rect(ax,[22,y,434,117],lw=1.64,z=1.13)
        plate_rect(ax,[0,y,22,117],st[j],"#9494fe" if j<2 else "#ff9090","none",14.613,rotation=90)
        sheet_note(ax,33,y+102,chr(97+j),12.754,b=True)
        y+=48
        if j==0:
            fibre_block(ax,124,y,1.125,0,d,d["fill"][0],False,False)
            for th in np.deg2rad([0,32,61,106,142,180]):
                v=np.array([np.cos(th),np.sin(th)])
                a=[124,y]+v*[54,41]
                ax.scatter(*a,c="#ff22cc",s=20,zorder=3.46)
                wire(ax,[a-4*v,[124,y]+v*[33,22]],"black",.86,5.57)
            wire(ax,[(192,y),(315,y)],"black",2.04,11.19)
            sheet_note(ax,254,y+18,lab[1],10.081)
            fibre_block(ax,383,y,1.243,3,d,d["fill"][1])
            continue
        if j==1:
            light_orb(ax,120,y+8,22,"#f1c277")
            for u,v in np.asarray(d["sample"])[:17]:light_orb(ax,120+16*u,y+8+15*v,2.54,"#35526a")
        else:
            fibre_block(ax,94,y+7,1.05,-4,d,d['fill'][j-1],j==2)
            energy_ray(ax,[70,y+59],[99,y+25],"black" if j==2 else "red")
            sheet_note(ax,55,y+59,lab[9 if j==2 else 10],8.922)
        x=[0,189,149,205][j]
        if j<3:
            for h in (-1,1):wire(ax,[(131,y+8+h*8),(x,y+9+h*39)],"#4a4a4a",1.8,0)
        else:
            wire(ax,[(133,y+12),(193,y+12)],"black",1.554,9.1)
            sheet_note(ax,164,y+26,lab[5],8.761)
        plate_rect(ax,[x,y-31,107,81],fc=["","#d4e6ff","#fcfcfc","#f7bdc3"][j],ec="#5c5765",lw=2.128)
        for k in range(3):
            a=x+24+28*k;v=y+3+(k%2)*22
            light_orb(ax,a,v,20,["","#efc969","#7e922f","#e8bd7a"][j],edge="none")
            if j==1:plate_rect(ax,[a-5,v-17,10,34],"","#2c6396","none",r=-1,rotation=42,z=3.521)
            else:light_orb(ax,a+4,v+7,8,"#c72ed9" if j==2 else "#4397a8",z=3.434)
        sheet_note(ax,x+53,y-40,lab[j*2],8.961)
        wire(ax,[(x+116,y+7),(343,y+7)],"black",1.88,10.112)
        fibre_block(ax,396,y+[-3,-8,10,16][j],.88 if j<3 else .687,[0,26,3,0][j],d,d['fill'][j+1],j==1)
        if j!=2:
            h=1 if j==1 else -1
            shape_fill(ax,np.array([(389,2),(403,2),(403,37),(410,37),(396,52),(382,37),(389,37)])*[1,h]+[0,y+9],"#7df7ed",z=2.95)
            sheet_note(ax,396,y+9+24*h,lab[3 if j==1 else 7],8.342,rot=90)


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
    'floatCycle': draw_floatCycle,
}
EXAMPLE = sample_floatCycle
make_example = page_sample
render = page_render


if __name__ == "__main__":
    main()
