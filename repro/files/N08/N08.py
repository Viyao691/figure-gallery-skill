"""N08 · 系统边界与情景矩阵
独立示例 · A 风格接近。使用模拟数据，仅用于看画法。
Reference: https://www.nature.com/articles/s43247-024-01743-7/figures/1

python N08.py --data data.json --out figures --format svg pdf png
python N08.py --write-example copy.json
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
ID = 'N08'
SEED = 8
PALETTE = ['#E2F5DB', '#F3FCA6', '#B7CAE7', '#FF1E0B', '#5378C9']
SIZE = (10.94, 9.74)
PANELS = [
    ('a', 'systemLink', (0.009, 0.427, 0.982, 0.546)),
    ('b', 'scenarios', (0.011, 0.027, 0.976, 0.378)),
]
MARKS = [[0.008, 0.996], [0.008, 0.416]]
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



def book_label(ax,x,y,s,fs=8.73,ha="center",c=INK,b=False,z=4):
    return sheet_note(ax,x,y,s,fs,c,b,ha,family=["Times New Roman","DejaVu Serif"] if sys.platform=="win32" else ["DejaVu Serif"],z=z)


def sample_systemBoard(rng):
    steps = ['Extraction', 'Concentrate', 'Smelting', 'Raw metal', 'Refining', 'Refined', 'Process', 'Products', 'Factory', 'In use', 'Use', 'Waste', 'Sorting', 'Recovered']
    return dict(a=dict(title='System framework', steps=steps, kind=[0, 1, 0, 1, 0, 1, 0, 1, 0, 1, 0, 1, 0, 1], loss=[1, 2, 4, 6, 8, 10, 11, 12], highs=['Material', 'Production', 'Grid', 'Energy'], side=['S1', 'S2'], flows=[0, 2, 4, 12], recycle=5, boundary='System boundary', types=['Mix', 'Sheet', 'Other', 'Units', 'Exchange', 'Storage', 'Other'], legend=['Energy intensity', 'Emissions', 'Closed loop', 'Substitution', 'Ownership', 'Low carbon', 'Recycling rate', 'Local demand', 'Export']), b=dict(title='Combination scenarios', x='Material transition', y='Technology transition', codes=rng.integers(0, 3, (3, 3, 9)), levels=['High', 'Medium', 'Low'], kinds=['Process', 'Production', 'Storage', 'Loss'], arrows=['Mass flow', 'Trade flow', 'Energy', 'Direct', 'Indirect', 'Local'], descriptors=['Technology', 'Industry', 'Demand', 'Supply', 'Export'], title2='Legend', scenarios='Combination', indicator='Indicator'))


def code_disc(ax,x,y,label,r=5.1,fc=PAPER,fs=7.39):
    plate_rect(ax,[x-r,y-r,2*r,2*r],str(label),fc,INK,fs,.52,-1,bold=True,z=4)


def draw_systemLink(ax,d,i):
    drawing_board(ax,627,313)
    book_label(ax,14,306,d["title"],11.14,"left",b=True)
    wid=[21,36,23,36,25,34,30,32,29,32,26,30,27,31]
    x=np.r_[0,np.cumsum(wid)[:-1]]+np.arange(14)*14.54+np.array(wid)*.5+8
    h=np.array([24]*len(x));h[7]=73;h[9]=87
    k=0
    if len(x)!=len(d["steps"]):raise ValueError("主流程须给出 14 个对应工位")
    for j,(u,w,v) in enumerate(zip(x,wid,h)):
        c=color(0) if d["kind"][j] else blend(color(1))
        n=3 if j==7 else 4 if j==9 else 1
        q=v/n
        for m in range(n):
            s=d["types"][k] if n>1 else d["steps"][j];k+=int(n>1)
            a,b=u-.5*w,165+v*.5-q*(m+1)
            plate_rect(ax,[a,b,w,q],fc=c,ec=INK,lw=.66)
            book_label(ax,u,b+q*.5,s+"\n"+("M" if d["kind"][j] else "P")+str(j+1)+(chr(m+97) if n>1 else ""),6.254 if len(s)<9 else 5.561,b=True)
        if j:wire(ax,[[x[j-1]+wid[j-1]/2,165],[u-w/2,165]],INK,.79,6.666)
    plate_rect(ax,[3,62,621,183],fc="none",ec=INK,lw=.622,pattern=(0,(2,3)))
    book_label(ax,617,257,d["boundary"],8.395,"right",b=True)
    for j,u in enumerate([37,120,264,338]):
        plate_rect(ax,[u-22,275,44,21],fc=blend(color(1)) if j in [1,2] else color(0),ec=INK,lw=.683)
        book_label(ax,u,285,d["highs"][j],7.156,b=True)
    for j,(a,b) in enumerate([(97,60),(286,316)]):
        wire(ax,[[a,286],[b,286]],color(3) if j else INK,.906,6.725)
        code_disc(ax,.5*(a+b),294,j+1)
    wire(ax,[[37,275],[37,229],[x[0],229],[x[0],178]],INK,.746,6.412,z=1.533)
    for k,j in enumerate(d["flows"]):
        u=x[j]+4.9
        high=246+6.57*k
        soft_path(ax,[(338,274),(338,high),(u,high+5.31),(u,225)],color(3),.785,z=1.215)
        wire(ax,[[u,225.16],[u,165+h[j]*.5+1]],color(3),.828,7.493,z=1.218)
        wire(ax,[[u-6,165+h[j]*.5],[u-6,165+h[j]*.5+20]],color(4),.891,7.08)
    for u,j in zip([122,264],[0,1]):wire(ax,[[u,296],[u,312]],color(4),.899,6.78)
    v=x[d["recycle"]]
    wire(ax,[[x[-1],177],[x[-1],234],[v,234],[v,165+h[d["recycle"]]/2]],INK,.73,6.115,z=1.5)
    for k,j in enumerate(d["loss"]):
        u=x[j]
        wire(ax,[[u,165-h[j]/2],[u,101]],INK,.745,6.762)
        plate_rect(ax,[u-10,73,20,28],fc="#f3f3f3",ec=INK,lw=.614)
        book_label(ax,u,87,"L"+str(k+1)+"\nLoss",6.075,b=True)
        if k==0:
            plate_rect(ax,[u-12,103,24,15],fc=color(2),ec=INK,lw=.63,z=3.17)
            book_label(ax,u,110,d["side"][0],7.061,b=True)
        if k==5:
            plate_rect(ax,[u-12,103,24,15],fc=color(2),ec=INK,lw=.63,z=3.17)
            book_label(ax,u,110,d["side"][1],7.061,b=True)
    for j,s in enumerate(d["legend"]):
        u=28+(j%5)*122
        y=43-j//5*26
        plate_rect(ax,[u,y-10,95,20],fc=["#d8e4ef","#d8e4ef","#f0e6d6","#f0e6d6","#c1f4e0","#c1f4e0","#e9e6de",PAPER,PAPER][j],ec=INK,lw=.584)
        code_disc(ax,u-8,y,j+1)
        for k,c in enumerate(["#eb1712","#fcf65c","#3470c2"]):light_orb(ax,u+2,y+(k-1)*5.87,2.986,c)
        book_label(ax,u+50,y,s,7.649,b=True)
    for j,(u,y) in enumerate([(x[-1]-8,226),(7,287),(x[8]+26,224),(x[d["loss"][5]]+20,111),(x[12]+14,180),(x[0]+24,117),(x[9],223)]):
        code_disc(ax,u,y,j+3)


def draw_scenarios(ax,d,i):
    drawing_board(ax,625,212)
    book_label(ax,12,205,d["title"],11.15,"left",b=True)
    book_label(ax,304,204,d["title2"],11.62,"left",b=True)
    blue=color(2);tones=["#fa2f27","#fff485","#497ac6"]
    wire(ax,[[64,179],[267,179]],blue,1.233,9.498)
    book_label(ax,158,189,d["x"],8.962)
    sheet_note(ax,12,83,d["y"],8.712,rot=90,family="DejaVu Serif")
    wire(ax,[[22,162],[22,9]],blue,1.64,9.861)
    for k,label in enumerate([d["levels"][0],d["levels"][-1]]):book_label(ax,[43,279][k],180,label,8.724)
    for j,row in enumerate(d["codes"]):
        for k,codes in enumerate(row):
            x,y=32+79*k,111-54*j
            plate_rect(ax,[x,y,79,54],fc=PAPER,ec=INK,lw=.753)
            book_label(ax,x+13,y+28,"S"+str(j*3+k+1),9.64,b=True)
            for t,c in enumerate(codes):code_disc(ax,x+34+11.85*(t%3),y+38.5-11.845*(t//3),t+1,5.837,tones[c],8.287)
    for j,s in enumerate(d["kinds"]):
        x=323+j*58
        plate_rect(ax,[x,168,47,21],fc=[blend(color(1)),color(0),blue,"#f1f1f1"][j],ec=INK,lw=.658)
        book_label(ax,x+23.5,178,s,7.702,b=True)
    for j,s in enumerate(d["arrows"]):
        x=356+j%3*73;y=155-j//3*26
        book_label(ax,x,y,s,7.729,b=True)
        wire(ax,[[x-25,y-9],[x+25,y-9]],color(4) if j>=3 else color(3) if j==2 else INK,.884,7.993,"--" if j>=3 else "-")
    for j,s in enumerate(d["levels"]):
        light_orb(ax,561,179-32*j,5.762,tones[j])
        book_label(ax,574,179-32*j,s,7.991,"left",b=True)
    book_label(ax,360,92,"1 – 9   "+d["indicator"],8.822,b=True)
    book_label(ax,516,92,"S1 – S9   "+d["scenarios"],8.822,b=True)
    for j,(x,y,w) in enumerate([(335,36,94),(335,10,94),(475,36,56),(550,36,57),(475,10,56)]):
        plate_rect(ax,[x,y,w,23],fc=["#d8e4ef","#f0e6d6","#c1f4e0","#e9e6de",PAPER][j],ec=INK,lw=.727)
        book_label(ax,x+w/2,y+12,d["descriptors"][j],8.57,b=True)
        for k,num in enumerate([[1,2],[3,4],[5,6],[7,8],[9]][j]):code_disc(ax,x-6,y+7+11*k,num)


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
    'scenarios': draw_scenarios,
    'systemLink': draw_systemLink,
}
EXAMPLE = sample_systemBoard
make_example = page_sample
render = page_render


if __name__ == "__main__":
    main()
