"""N364 · 车网互动中的出行与充电决策
独立示例 · B 部分接近。使用模拟数据，仅用于看画法。
Reference: https://www.nature.com/articles/s41467-025-65073-8/figures/2

python N364.py --data data.json --out figures --format svg pdf png
python N364.py --write-example copy.json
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
ID = 'N364'
SEED = 364
PALETTE = ['#F3D78B', '#DAE3F3', '#FFC000', '#EC8242']
SIZE = (14.174, 7.234)
PANELS = [
    ('a', 'mobilityTree', (0.008, 0.04, 0.984, 0.954)),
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



def sample_mobilityTree(rng):
    a = dict(labels=['Destination', 'Temporal choice', 'Spatial choice', 'Action', 'Stay', 'Move', 'Status?', 'Home', 'Other', 'Leave', 'Where to go?', 'Visit other', 'Go home', 'Explore', 'Return', 'Gravity model', 'Preference', 'New place', 'Previous place', 'Mobility', 'Time step', 'Action?', 'Energy\nconsumption', 'Destination?', 'Charge action?', 'Current\nSOC', 'Charge\npreference', 'Expected\nenergy', 'Charging\ncost', 'Participate\nin V2G?', 'Willingness', 'Compensation', 'Utility', 'Objective\nReduce peak\nload', 'Charge only', 'While charging', 'While parked', 'V2G value', 'Load balance', 'Total cost', 'Battery wear', 'Satisfaction'], actions=['C', 'Q', 'P', 'M'], places=['H', 'W', 'O', '?'], names=['Home', 'Work', 'Other', 'Next decision', 'Charge', 'Quick', 'Park', 'Move'], timeline=[[0, 0, 1, 2, 1, 1, 0, 2, 3], [0, 0, 3, 1, 2, 3, 2, 3, 0]], chance=[0.57, 0.35, 0.64], status=['On', 'Off'], toggles=[[0, 1, 2], [0, 1], [2]])
    return dict(a=a)


def draw_mobilityTree(ax,d,i):
    drawing_board(ax,750,370);t=d["labels"];green="#bbce4c";amber="#ffc000";sand="#f5df91";red="#df1618"
    lc=["#e7b627","#5140e8","#3686cb","#a8a286"];ac=["#61beac","#edbe48","#eb9043","#8b4bcc"]
    def line(*v):wire(ax,v,INK,.98,0,z=1.115)
    def box(x,y,w,k,c=amber,h=16,fs=9.72,ls="-"):
        plate_rect(ax,[x-w/2,y-h/2,w,h],t[k] if type(k)==int else k,c,INK,fs,1.031,r=min(h/2,11),pattern=ls)
    def diamond(x,y,w,k):
        shape_fill(ax,[(x-w/2,y),(x,y+18),(x+w/2,y),(x,y-18)],"#fff3cf",INK,1.11)
        sheet_note(ax,x,y,t[k],10.272)
    def tab(x,y,j,f):
        plate_rect(ax,[x-7,y-7,14,14],(d["actions"] if j else d["places"])[int(f)],(ac if j else lc)[int(f)],INK,9.813,.696,tc=PAPER if f==1-j else INK)
    for j,x in enumerate([3,414]):
        plate_rect(ax,[x,323,332,44],r=13,lw=1.102)
        sheet_note(ax,x+9,354,t[3*j],10.408,ha="left")
        for k in range(4):
            a=x+87+k*58
            tab(a,354,j,k);sheet_note(ax,a+10,354,d["names"][4*j+k],8.031,ha="left")
    for j,x in enumerate((69,216)):
        box(x,335,31,["TC","SC"][j])
        sheet_note(ax,x+21,335,t[j+1],9.753,ha="left")
    sheet_note(ax,577,334,t[4]+"    /    "+t[5],9.464)
    diamond(128,288,93,6)
    line((128,270),(128,260),(66,260),(66,245));line((128,260),(189,260),(189,245))
    for j,x in enumerate((66,189)):
        sheet_note(ax,x,271,t[7+j],9.672)
        box(x,245,32,"TC")
        for k,u in enumerate([x-31,x+31]):
            line((x,237),(x,218),(u,218),(u,193))
            sheet_note(ax,u,227,t[9 if not k else 4],9.142)
            p=d["chance"][j]
            sheet_note(ax,u,207,f"{(p if not k else 1-p):.2f}",8.716,bbox=dict(fc=PAPER,ec="none",pad=.4))
            if k:light_orb(ax,u,193,4.547,red)
    box(35,192,28,"SC");box(158,190,73,10)
    line((158,182),(158,164),(183,164),(183,135));line((158,164),(133,164),(133,135))
    for x,k in [(117,11),(186,12)]:sheet_note(ax,x,173,t[k],8.823)
    box(133,134,31,"SC")
    light_orb(ax,183,135,4.577,red)
    line((35,184),(35,134),(133,134));line((68,134),(68,113),(19,113),(19,24))
    line((68,113),(135,113),(135,24))
    for j,x in enumerate([19,135]):
        sheet_note(ax,161 if j else 34,121,t[13+j],8.79)
        v=d["chance"][2];sheet_note(ax,x+26,96,f"p = {(v if not j else 1-v):.2f}",9.153)
        box(46+107*j,74,82,15+j,green,26)
        light_orb(ax,x,23,5,red)
        sheet_note(ax,x+10,23,t[17+j],9.806,ha="left")
    for j,row in enumerate(d["timeline"]):
        y=311-32*j
        for k,f in enumerate(row):tab(281+14*k,y,j,f)
        sheet_note(ax,268,y,t[19+j],9.928,ha="right")
    diamond(546,298,87,21)
    line((274+14*len(d["timeline"][1]),279),(493,279),(493,298),(503,298))
    line((546,280),(546,262),(479,262),(479,243))
    line((546,262),(618,262),(618,243))
    for x,w,k in [(333,83,22),(479,88,23),(618,106,24)]:
        box(x,241,w,k,green if k==22 else amber,30 if k==22 else 17)
    line((333,272),(333,241),(479,241))
    line((469,222),(712,222));line((618,233),(618,222))
    for j,x in enumerate([469,551,635,712]):
        box(x,198,70,25+j,sand,30,9.254,"--")
        line((x,222),(x,170),(601,170))
    diamond(339,148,128,29)
    for x,k in [(485,30),(579,31)]:box(x,149,89,k,amber,31,9.154)
    line((333,226),(333,166));line((402,148),(655,148));line((601,170),(601,148))
    sheet_note(ax,692,166,t[32],9.571,bbox=dict(fc=PAPER,ec="none",pad=1))
    for j in range(3):tab(672+j*17,149,1,j)
    plate_rect(ax,[282,67,75,43],t[33],color(1),INK,8.264)
    for j,x in enumerate([421,552,683]):
        plate_rect(ax,[x-61,66,120,51],fc=color(1))
        sheet_note(ax,x,106,t[34+j],9.353,b=True)
        line((339,130),(339,123),(x,123),(x,117));line((x,66),(x,58),(302,58))
        for k in range(2):
            sheet_note(ax,x-53,90-16*k,d["status"][k],8.853,ha="left")
            for l,u in enumerate(d["toggles"][j] if not k else [2]):tab(x-13+l*15,90-16*k,1,u)
    box(302,44,73,37,amber,20)
    for j,x in enumerate([371,477,583,689]):
        line((302,58),(302,44),(x,44),(x,25));box(x,16,101,38+j,sand,27,9.055,"--")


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
    'mobilityTree': draw_mobilityTree,
}
EXAMPLE = sample_mobilityTree
make_example = page_sample
render = page_render


if __name__ == "__main__":
    main()
