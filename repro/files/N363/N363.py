"""N363 · 级联停电的多源图层与模型
独立示例 · B 部分接近。使用模拟数据，仅用于看画法。
Reference: https://www.nature.com/articles/s41467-025-57565-4/figures/1

python N363.py --data data.json --out figures --format svg pdf png
python N363.py --write-example copy.json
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
ID = 'N363'
SEED = 363
PALETTE = ['#F6CFCA', '#BCE8FF', '#0A1B28', '#49BCBC']
SIZE = (13.622, 10.34)
PANELS = [
    ('a', 'resilience', (0.008, 0.038, 0.47, 0.954)),
    ('b', 'rasterDeck', (0.489, 0.04, 0.504, 0.952)),
]
MARKS = [[], []]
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


def sample_mapStack(rng):
    a = dict(stages=['Climate extremes', 'Grid vulnerability', 'Grid resilience', 'Time-resolved interruption map'], boxes=[['Weather\nobservations', 'Terrain and land\nattributes', 'Spatial weather model'], ['Renewable\nsupply', 'Network\nloading', 'Consumer\ndemand'], ['System\nflexibility', 'Operational\nreserve', 'Recovery\ncriteria']], notes=[['Generation\nloss', 'Hourly\nvariation', 'Load\nredistribution'], ['Storage capacity\nPower balancing\nWind exposure', 'Network balance\nGeneration costs\nFuel demand', 'Forecast error\nAvailability\nDemand response']])
    y, x = np.mgrid[-1:1:27j, -1:1:44j]
    v = np.exp(-3.9 * (x ** 2 + 0.7 * y ** 2))
    w = np.sin(x * 3.4) * np.cos(y * 4.2)
    mask = 1.15 * x * x + 0.8 * y * y + 0.226 * w + 0.105 * rng.normal(size=v.shape) < 0.775
    b = dict(labels=['Hazard', 'Combined\nlayer', 'Transmission\nlayer', 'Distribution\nlayer', 'Distributed\ngeneration', 'Outage', 'Time snapshots'], tags=['14:00', '17:50', '18:00'], grids=[v + 0.431 * w + 0.2 * rng.normal(size=x.shape), w + 0.44 * v, 0.421 * w + 0.54 * rng.normal(size=x.shape), np.cos(3 * x) * 0.6 + 0.4 * np.sin(3 * y)], area=mask, frames=[np.roll(v, j, axis=1) for j in [9, 2, 0]], outcomes=[(rng.random(v.shape) < p) * rng.uniform(0.45, 1, v.shape) * mask for p in [0.14, 0.54, 0.91]], routes=[rng.uniform([0.23, 0.18], [0.75, 0.81], (6, 2)) for j in range(4)])
    return dict(a=a, b=b)


def draw_resilience(ax,d,i):
    drawing_board(ax,349,476);s=d["stages"]
    for j in reversed(range(3)):
        plate_rect(ax,[j*9,121-13*j,309,351],fc=blend("#f6f3ef","#cbc5c0",.199*j),ec="none",z=.348-j*.047)
    for j,y in enumerate([368,254,131]):
        c=["#c8e6f9","#fff2b9","#f9d1cd"][j];edge=["#15aec2","#e9ac15","#e44544"][j]
        plate_rect(ax,[9,y,291,102],fc=c,ec="none",z=.869)
        sheet_note(ax,153,y+91,s[j],10.672,b=True)
        for k,label in enumerate(d["boxes"][j]):
            if j:
                x=18+k*92.76
                plate_rect(ax,[x,y+39,86,37],label,PAPER,edge,9.927)
                sheet_note(ax,x+43,y+18,d["notes"][j-1][k],8.331)
            else:
                if k<2:
                    x=29+134*k;plate_rect(ax,[x,y+42,117,33],label,PAPER,edge,10.525)
                    wire(ax,[(x+59,y+42),(x+59,y+28)],edge,.977,6.587)
                else:plate_rect(ax,[28,y+7,252,21],label,PAPER,edge,10.74)
        if j<2:
            wire(ax,[(66+j*82,y),(66+j*82,y-13-j*8)],edge,.944,6.737)
            if j:
                for k in range(2):
                    v=y+95-41*k;wire(ax,[(300,v),(326,v-42)],INK,.812,6.881,bend=-.521)
                    sheet_note(ax,317,v-2,"t"+(" + 1" if k else ""),8.675)
        wire(ax,[(332,y+101),(342,y+101),(342,y)],"#96918b",1.112,0)
        wire(ax,[(342,y+53),(348,y+53)],"#96918b",1.114,6.831)
    wire(ax,[(155,94),(155,68)],"#aaa59e",1.476,8.321)
    plate_rect(ax,[2,23,310,36],s[3],"#f5f2ef","#aea79d",11.452,bold=True)


def shear_grid(ax,box,data,cmap,z=2,area=None,background=PAPER,border=INK):
    """把规则栅格投影到平行四边形。输入数组第一行在图面北侧。返回通用投影函数。"""
    from matplotlib.collections import PolyCollection
    x,y,w,h=box
    def project(v):return (np.array(v) @ np.array([[.675*w,.574*h],[-.325*w,.426*h]]))+[x+.325*w,y]
    q=np.asarray(data,float);nr,nc=q.shape
    if area is not None and q.shape!=np.shape(area):raise ValueError("范围掩膜与网格形状需相同")
    p=project([[0,0],[1,0],[1,1],[0,1]])
    shape_fill(ax,p,background,border,.621,z=z)
    cells=np.indices(q.shape)[::-1].reshape(2,-1).T
    v=(cells[:,None,:]+np.array([[0,0],[1.014,0],[1.014,1.02],[0,1.02]]))/[nc,nr]
    show=(np.asarray(area,dtype=bool)[::-1].ravel() if area is not None else np.ones(q.size,bool))
    ax.add_collection(PolyCollection(project(v[show]),facecolors=cmap(q[::-1].ravel()[show]),ec="none",lw=0,zorder=z+.041))
    shape_fill(ax,p,"none",border,.569,z=z+.182)
    return project


def draw_rasterDeck(ax,d,i):
    drawing_board(ax,369,479);l=d["labels"]
    maps=[["#124e58","#7bb073","#a64916"],["#c6e6f1","#fbf8db","#f4d3c5"],["#292d22","#778051","#e4cfab"],["#2f8a65","#f5e86b","#fc7057"]]
    for j in reversed(range(4)):
        values=np.asarray(d["grids"][j],float);q=(values-values.min())/max(np.ptp(values),1.e-12);y=309-56*j
        c=colors.LinearSegmentedColormap.from_list("layer",maps[j])
        z=2.3-j*.297
        p=shear_grid(ax,[37,y,266,88],q,c,z,area=d["area"] if not j else None,background="#081e2d")
        if j in (1,3):
            for group in d["routes"]:wire(ax,p(group),"#c45769",.317,0,z=z+.151,alpha=.819)
        sheet_note(ax,324,y+37,l[j+1],8.674,rot=25)
        if j:
            for u in [.0,1.]:
                r=p([u,u]);wire(ax,[r,r+[0,56]],INK,.721,0,":",.236)
    for j in range(3):
        x=[7,137,237][j];w=113
        for k,key in enumerate(["frames","outcomes"]):
            full=np.asarray(d[key]);q=(full[j]-full.min())/max(np.ptp(full),1.e-8)
            cm=colors.LinearSegmentedColormap.from_list("tile",[PAPER,"#387ca8","#032984"] if k else ["#a8c5fc",PAPER,"#f25a33"])
            y=414 if not k else 47
            shear_grid(ax,[x,y,w,47],q,cm,z=3.258+.218*j,area=d["area"] if k else None,border="#666776")
            sheet_note(ax,x+51,y-10,d["tags"][j],10.095,b=True)
        for p,q in [(392,373),(130,99)]:wire(ax,[(x+55,p),(x+55,q)],"#9d9d9d",1.273,8.682,z=.29)
    for y,j in [(427,0),(58,5)]:sheet_note(ax,342,y,l[j],9.443,rot=26)
    sheet_note(ax,276,11,l[6],10.083)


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
    'rasterDeck': draw_rasterDeck,
    'resilience': draw_resilience,
}
EXAMPLE = sample_mapStack
make_example = page_sample
render = page_render


if __name__ == "__main__":
    main()
