"""N81 · 几何求解中的神经与符号协作
独立示例 · B 部分接近。使用模拟数据，仅用于看画法。
Reference: https://www.nature.com/articles/s41586-023-06747-5/figures/1

python N81.py --data data.json --out figures --format svg pdf png
python N81.py --write-example copy.json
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
ID = 'N81'
SEED = 81
PALETTE = ['#1055c8', '#438d31', '#c9daf8', '#333333']
SIZE = (12.47, 5.81)
PANELS = [
    ('a', 'deduction', (0.026, 0.041, 0.951, 0.907)),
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


def arrow(ax, start, end, c=INK, lw=.85, bend=0, **kwargs):
    ax.add_patch(patches.FancyArrowPatch(start, end, arrowstyle="-|>", mutation_scale=6,
                 connectionstyle=f"arc3,rad={bend}", color=c, lw=lw, **kwargs))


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



def sample_deduction(rng):
    return dict(a=dict(vertices=[[0.58, 0.99], [0.035, 0.056], [0.896, 0.043]], isosceles=[1, 0.93], model='Geometry engine', case='A symmetric triangle', premise='Start with a triangle ABC.\nJoin the midpoints of its sides.\nWhere do the medians meet?', explanation='Construct the circle through\nthe three vertices. Draw the\nperpendiculars to the opposite\nsides and find their intersection.\nThen add the midpoints and\nthe circle through them.', stages=['Input', 'Search', 'Add point', 'Complete'], output='Solution'))


def construction_points(ax,vertices,depth=0):
    p=np.asarray(vertices,float)
    def circle(v):
        ctr=np.linalg.solve(2*(v[1:]-v[0]),(v[1:]**2-v[0]**2).sum(1))
        return ctr,np.linalg.norm(ctr-v[0])
    def edge(a,b,c=INK,width=.959):
        ax.plot(*np.array([a,b]).T,c=c,lw=width)
    def ring(o,r,c=INK,lw=.917):
        ax.add_patch(patches.Circle(o,r,ec=c,fc="none",lw=lw))
    def spots(x,letters,tone,centre,size):
        ax.scatter(*np.asarray(x).T,c=tone,s=size,ec=INK,lw=.353,zorder=6)
        for point,label in zip(x,letters):
            u=point-centre
            offset=(6.83 if depth>1 else 9.14)*u/max(1e-4,np.linalg.norm(u))
            ax.annotate(label,point,xytext=offset,textcoords="offset points",color=tone,fontsize=8.05,ha="center",va="center",weight="bold",zorder=8)
    if p.shape!=(3,2) or abs(np.linalg.det(p[1:]-p[0]))<1e-8:raise ValueError("请输入三个不共线的点")
    centre=p.mean(0)
    o,r=circle(p)
    h=3*centre-2*o
    mids=(p.sum(0)-p)/2
    feet=[]
    for j,a in enumerate(p):
        b=p[(j+1)%3];v=p[(j+2)%3]-b
        feet.append(b+v*((a-b) @ v)/(v @ v))
        edge(a,b)
    feet=np.asarray(feet)
    ax.set_aspect("equal","datalim");ax.set_axis_off()
    if depth in (0,1):
        if depth:
            edge(p[0],mids[0],color(0),2.23)
            spots(mids[:1],"D",color(0),centre,67)
        spots(p,"ABC",INK,centre,31)
    else:
        main=color(1) if depth in (2,3) else color(0)
        if depth!=4:ring(o,r)
        for a,b in zip(p,feet):
            edge(a,b,INK,.785)
        nine=(o+h)/2
        ring(nine,r/2,main,1.07 if depth!=4 else 2.2)
        spots(p,"ABC",INK,centre,11 if depth!=4 else 26)
        spots([h],"H",INK,centre,12)
        if depth!=4:
            spots([o],"O",main,p[0],10)
        if depth in (3,5):
            for a,b in zip(p,mids):
                edge(a,b,color(0),1.17)
            spots(mids,"MNP",color(0),centre,16)
            if depth==5:
                for k in (0,1,2):
                    a,b=p[k],p[(k+1)%3]
                    ring((a+b)/2,np.linalg.norm(a-b)/2,INK,.625)
                q=p[1]-.354*(p[2]-p[1])
                edge(q,feet[1],color(0),2.1);edge(q,p[2],color(0),1.12)
                spots([q],"Q",INK,centre,14)
        if depth==4:
            spots(feet,"DEF",color(0),centre,25)
            for a,b in zip(p,feet):
                u=.05*(a-b)/np.linalg.norm(a-b)
                v=np.array([-u[1],u[0]])
                if (centre-b) @ v<0:v*= -1
                ax.plot(*np.array([b+u,b+u+v,b+v]).T,lw=1,c=INK)
    ax.margins(.14)


def draw_deduction(ax,d,i):
    schematic(ax)
    panel_letters(ax,[(-.018,1.048),(.397,1.048),(.409,.557),(.701,1.048),(-.018,.456),(.538,.456)],11)
    s,h=d["isosceles"];base=[[0,h],[-s,0],[s,0]]
    for x,k in [(0,0),(.708,1)]:
        sub=ax.inset_axes([x,.676,.251,.337])
        construction_points(sub,base,k)
    ax.text(.005,1.021,d["case"],fontsize=10.83)
    ax.text(.724,1.021,d["output"],fontsize=10.83)
    ax.text(.006,.625,"AB = AC     ·     Compare the base angles.\nThe midpoint divides BC equally.",va="top",fontsize=9.81)
    ax.text(.42,1.02,d["model"],fontsize=13,color=color(0))
    ax.text(.527,.929,d["stages"][1],ha="center",fontsize=9.6)
    ax.text(.389,.777,d["stages"][2],fontsize=9.43,color=color(0))
    ax.text(.603,.921,d["stages"][3],fontsize=9.31,color=color(1))
    arrow(ax,(.258,.855),(.382,.855),lw=.936)
    ax.plot([.519,.584,.584,.459],[.644,.644,.899,.899],lw=.9,c=INK)
    arrow(ax,(.591,.895),(.688,.895),color(1))
    arrow(ax,(.461,.714),(.461,.903),color(0))
    for t in range(3):
        xx=np.linspace(.414,.511,4);y=.607+t*.061
        ax.scatter(xx,[y]*4,c=INK,s=23,zorder=4)
        if t:
            for a in xx:
                for b in xx:ax.plot([a,b],[y-.061,y],c=INK,lw=.513)
    arrow(ax,(.477,.746),(.692,.633),color(0),.91,.094)
    for j,(x,y,w,k) in enumerate([(.223,-.022,.204,2),(.803,-.023,.216,3)]):
        construction_points(ax.inset_axes([x,y,w,.494]),d["vertices"],k)
    ax.text(.004,.429,"A second construction",fontsize=10.21)
    ax.text(.004,.382,d["premise"]+"\n\n"+d["explanation"],fontsize=8.61,va="top",linespacing=1.222)
    ax.text(.467,.197,d["model"].replace(" ","\n"),fontsize=12.53,ha="center",va="center",color=color(0))
    arrow(ax,(.405,.21),(.432,.21));arrow(ax,(.503,.21),(.542,.21),color(1))
    ax.text(.565,.43,d["output"],fontsize=10.29)
    for x,y,lines in [
         (.701,.621,["D = (B + C)/2","AD shared   ·   AB = AC   ·   BD = CD","∠ABC = ∠BCA"]),
         (.559,.382,["M, N, P    side midpoints","AM ∩ BN = G","2 GM = AG","O    circumcentre","H = A + B + C − 2 O","Midpoint of OH","Nine-point circle   ·   r = R/2"])]:
        for j,line in enumerate(lines):
            tone=color(1) if j==len(lines)-1 else color(0) if j%3==0 else INK
            ax.text(x,y-j*.056,line,fontsize=9.47,color=tone,fontfamily="DejaVu Sans Mono",
                    bbox=dict(fc=blend(tone,PAPER,.85),ec="none",pad=.45) if tone!=INK else None)


def panel_letters(ax,coords,fs=10.16,start=0):
    for j,row in enumerate(coords):
        x,y,*tag=row
        ax.text(x,y,tag[0] if tag else chr((65 if ID.startswith("S") else 97)+j+start),fontsize=fs,weight="bold",va="top")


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
    'deduction': draw_deduction,
}
EXAMPLE = sample_deduction
make_example = page_sample
render = page_render


if __name__ == "__main__":
    main()
