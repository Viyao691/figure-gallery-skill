"""S37 · 城市通行屏障的空间测量
独立示例 · A 风格接近。使用模拟数据，仅用于看画法。
Reference: https://pmc.ncbi.nlm.nih.gov/articles/PMC13850554/figure/F1/

python S37.py --data data.json --out figures --format svg pdf png
python S37.py --write-example copy.json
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
from matplotlib.lines import Line2D
from matplotlib.ticker import MaxNLocator

INK, GRID, PAPER = "#243344", "#d6dee4", "#ffffff"
STYLE = {"font.family": ["DejaVu Sans", "Microsoft YaHei"] if sys.platform == "win32" else ["DejaVu Sans"],
         "font.size": 7.5, "axes.linewidth": .65, "axes.edgecolor": INK,
         "text.color": INK, "axes.labelcolor": INK, "xtick.color": INK, "ytick.color": INK,
         "xtick.major.width": .55, "ytick.major.width": .55,
         "xtick.major.size": 2.4, "ytick.major.size": 2.4,
         "svg.fonttype": "none", "pdf.fonttype": 42, "ps.fonttype": 42,
         "lines.solid_capstyle": "round", "legend.frameon": False}


INK = "#1c2024"
GRID = "#dee1e3"
STYLE.update({"font.family": ["Arial", "DejaVu Sans", "Microsoft YaHei"] if sys.platform=="win32" else ["DejaVu Sans"], "text.color":INK,"axes.labelcolor":INK,"xtick.color":INK,"ytick.color":INK,"axes.edgecolor":INK,"axes.linewidth":.74,"hatch.linewidth":.36})
ID = 'S37'
SEED = 1037
PALETTE = ['#C9E7F4', '#D0A279', '#465878', '#7689A9']
SIZE = (10.8, 6.5886)
PANELS = [
    ('a', 'itinerary', (0.008, 0.53, 0.457, 0.456)),
    ('b', 'citydensity', (0.557, 0.537, 0.168, 0.421)),
    ('c', 'citydensity', (0.818, 0.537, 0.173, 0.421)),
    ('d', 'distances', (0.008, 0.044, 0.457, 0.451)),
    ('e', 'citybars', (0.543, 0.143, 0.447, 0.265)),
]
MARKS = [[0.015, 0.024], [0.484, 0.021], [], [0.015, 0.519], [0.484, 0.55]]
PROJECTION = {}
IMAGE_PANELS = []


def color(i):
    return PALETTE[i % len(PALETTE)]


def small(ax):
    return ax.get_position().width * ax.figure.get_figwidth() < 2.35


def schematic(ax):
    ax.set(xlim=(0, 1), ylim=(0, 1))
    ax.set_axis_off()


def arrow(ax, start, end, c=INK, lw=.85, bend=0, **kwargs):
    ax.add_patch(patches.FancyArrowPatch(start, end, arrowstyle="-|>", mutation_scale=6,
                 connectionstyle=f"arc3,rad={bend}", color=c, lw=lw, **kwargs))


def make_example():
    """仅示例模式调用。所有数据均为演示值。"""
    rng = np.random.default_rng(SEED)
    doc = {"_demo": True}
    for i, (key, kind, rect) in enumerate(PANELS):
        doc[key] = HANDLERS[kind][0](kind, rng, i)
    return study_example(doc)


def normalise(value):
    if isinstance(value, np.ndarray):
        return value.tolist()
    if isinstance(value, np.generic):
        return value.item()
    raise TypeError(type(value).__name__)


def render(spec, root=Path(".")):
    """传入各面板的真实数据。缺少数据时报错，避免混入随机值。"""
    if type(spec.get("_demo")) is not bool:
        raise ValueError("请保留 _demo 布尔标记。示例数据用 true，确认替换全部数据后用 false")
    demo = spec["_demo"]
    expected = {key for key, _, _ in PANELS}
    missing = expected - spec.keys()
    if missing:
        raise ValueError("缺少面板 " + ", ".join(sorted(missing)))
    with rc_context(STYLE):
        fig = Figure(figsize=SIZE, facecolor=PAPER)
        main_axes=[]
        for i, (key, kind, rect) in enumerate(PANELS):
            start=_before_panel(fig)
            data = spec[key]
            mode = PROJECTION.get(kind)
            ax = fig.add_axes(rect, projection=mode)
            narrow = small(ax)
            fs = data.get("font", 5.6 if narrow else 7.1)
            if mode is None:
                ax.spines[["top", "right"]].set_visible(False)
                ax.xaxis.set_major_locator(MaxNLocator(4 if narrow else 6))
                ax.yaxis.set_major_locator(MaxNLocator(3 if rect[3]*SIZE[1]<1.6 else 5))
            ax.tick_params(labelsize=fs, pad=1.8)
            ax.set_axisbelow(True)
            if kind in IMAGE_PANELS:
                data = dict(data, _root=root, _demo=demo)
            check_panel(data,kind,key)
            main_axes.append(ax)
            HANDLERS[kind][1](ax, data, kind)
            panel_style(ax,data,kind,i)
            if data.get("title") and kind!="leadbox":
                ax.set_title(data["title"], fontsize=data.get("title_size",fs+1), weight=data.get("weight","medium"), pad=4)
            if data.get("xlabel"):
                ax.set_xlabel(data["xlabel"], fontsize=fs, labelpad=2)
            if data.get("ylabel"):
                ax.set_ylabel(data["ylabel"], fontsize=fs, labelpad=2)
            for name in ("xlim", "ylim"):
                if name in data:
                    ax.set(**{name: data[name]})
            if MARKS is not None:
                if MARKS[i]:
                    x,y = _letter(i,*MARKS[i],top_down=True)
                    tag=data.get("panel_label",key)
                    fig.text(x,1-y,tag.upper() if ID.startswith("S") or ID in ("N58","N59") else tag,
                             fontsize=data.get("letter_size",10),weight="bold",va="top",color="#161616")
            elif len(PANELS) > 1:
                x, y, w, h = rect
                fig.text(max(.006,x - .29/SIZE[0]), min(1-.19/SIZE[1],y + h + .055/SIZE[1]),
                         key.upper() if ID.startswith("S") else key,
                         fontsize=7.8 if narrow else 9, weight="bold", va="bottom")
            _tag_panel(fig,start,key)
        style_legend(fig,main_axes)
        if demo:
            fig.text(.99, .04/SIZE[1], f"{ID}   /   " + "DEMO DATA   ·   STYLE STUDY", ha="right",
                     va="bottom", color="#63768a", fontsize=6.5)
        return fig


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



def sample_cities(kind,rng,i):
    stops=[[.245,.16],[.344,.21],[.499,.29],[.626,.37],[.581,.503],[.735,.605]]
    if kind=="itinerary":
        return dict(stops=stops,route=[[.245,.16],[.344,.21],[.386,.307],[.499,.29],[.626,.37],
                    [.645,.42],[.581,.503],[.613,.612],[.735,.605]],
                    sites=rng.normal([.63,.667],[.083,.087],(25,2)),
                    district_seed=41,labels=["Trajectory","Alternative","Water","Road","Point of interest"])
    if kind=="distances":
        return dict(panel_label="C",labels=["Zone 2","Zone 3","Zone 4","Zone 7"],values=[.23,.48,.69,.59],
                    steps=["Trajectory","Sequence","Embedding","Vector","Cosine\ndistance"])
    if kind=="citydensity":
        x=rng.beta(1.2,2.1,42000) if i==1 else 10**rng.normal(.81,.57,42000)
        a=x if i==1 else np.log10(x)
        y=10**(-2.35-3*a+rng.normal(0,.52,len(x))) if i==1 else 10**(-2.45-.8*a+rng.normal(0,.65,len(x)))
        return dict(x=x,y=y,xlabel=["Cosine distance","Euclidean distance (km)"][i-1],
                    ylabel="Interaction rate" if i==1 else "",tint=i-1,logx=i==2,
                    xlim=[0,1] if i==1 else [.1,100],ylim=[1e-6,.025],font=6.8)
    return dict(panel_label="D",categories=["Seattle","Philadelphia","Boston","San Francisco","Miami","Dallas","Chicago","DC",
                            "New York","Detroit","Los Angeles"],value=rng.uniform(.53,.66,11),
                comparison=rng.uniform(.35,.53,11), inner=rng.uniform(.62,.97,11),
                labels=["Cosine distance","Euclidean distance","All distances","> 5 km"],
                ylabel=r"$R^2$",xlabel="CBSA",ylim=[0,.74],font=7.1)


def plot_cities(ax,d,kind):
    if kind=="itinerary":
        schematic(ax)
        r=np.random.default_rng(d.get("district_seed",41))
        if "districts" in d:
            blocks=d["districts"]
        else:
            xy=np.stack(np.meshgrid(np.linspace(-.05,1.05,20),np.linspace(-.05,1.05,12)),axis=-1)
            xy+=r.uniform(-.026,.026,xy.shape)
            blocks=[xy[[a,a+1,a+1,a],[b,b,b+1,b+1]] for a in range(11) for b in range(19)]
        from matplotlib.collections import PolyCollection
        ax.add_collection(PolyCollection(blocks,facecolors=[str(t) for t in r.uniform(.8,.99,len(blocks))],lw=0))
        water=[[0,.45],[.17,.42],[.33,.57],[.5,.49],[.71,.71],[.8,1],[.88,1],[.8,.69],
               [.74,.48],[.95,.38],[1,.41],[1,.37],[.92,.35],[.63,.45],[.75,.64],
               [.51,.43],[.34,.52],[.2,.41],[0,.42]]
        ax.fill(*np.array(d.get("water",water)).T,fc="#c5e6f6",lw=0)
        for road in d.get("roads",[[[0,.57],[.24,.56],[.34,.52],[.53,.44],[.73,.495],[.9,.435],[1,.46]],
                                   [[.15,.99],[.29,.74],[.34,.45],[.28,.1],[.29,0]],
                                   [[.5,1],[.56,.85],[.745,.685],[.81,0]],
                                   [[1,1],[.74,.59],[.64,.475],[.58,.2],[.4,.15],[.31,0]]]):
            ax.plot(*np.array(road).T,color="#465878",lw=.84)
        ax.add_patch(patches.Rectangle((0,0),1,1,fc="none",ec="#999",lw=.8))
        points=np.asarray(d["sites"])
        hues=["#f0bf4a","#ca424d","#2375a8","#45a192","#dfa476","#541632"]
        ax.scatter(*points.T,s=12,ec="black",lw=.55,c=[hues[j%6] for j in range(len(points))])
        pts=np.array(d["stops"])
        ax.plot(*np.array(d["route"]).T,c="black",lw=1.3)
        ax.plot(*pts.T,c="black",lw=.78,ls=(0,(2,3)))
        for j,pt in enumerate(pts):
            x,y=pt
            ax.scatter(x,y,s=23,fc=hues[(j+3)%6],ec="black",lw=.65,zorder=5)
            ax.text(x-.019,y-.057,f"$t_{j}$",fontsize=7)
            if j:
                arrow(ax,pts[j-1],pt,"black",.82,shrinkB=3)
        ax.add_patch(patches.Ellipse((.644,.633),.218,.36,ec="black",ls="--",lw=.75,fc="none"))
        for x,labels in [(.012,d["labels"]),(.8,["Area group"]+["Q"+str(i+1) for i in range(4)])]:
            ax.add_patch(patches.Rectangle((x,.02),.218 if x<.5 else .19,.287,fc="white",ec="#777",lw=.52,zorder=6))
            for j,s in enumerate(labels):
                y=.27-j*.054
                if x<.5:
                    ax.plot([x+.012,x+.049],[y,y],c=["black","black",color(0),color(2),hues[1]][j],
                            ls="--" if j==1 else "-",lw=[1,1,3,1.3,2.2][j],zorder=7)
                elif j:
                    ax.add_patch(patches.Rectangle((x+.01,y-.02),.035,.04,fc=str(1-j*.06),lw=0,zorder=7))
                ax.text(x+.054,y,s,va="center",fontsize=5.5,zorder=7)
    elif kind=="citydensity":
        x,y=np.asarray(d["x"]),np.asarray(d["y"])
        log=d.get("logx",True)
        if np.any(y<=0) or (log and np.any(x<=0)):
            raise ValueError("对数轴数据须为正")
        a,b=np.log10(x) if log else x,np.log10(y)
        cmap=colors.LinearSegmentedColormap.from_list("pairs",[PAPER, "#171717" if d["tint"] else "#ac7542"])
        limits=[np.log10(d["xlim"]) if log else d["xlim"],np.log10(d["ylim"])]
        counts,xb,yb=np.histogram2d(a,b,bins=[62,76],range=limits)
        art=ax.pcolormesh(10**xb if log else xb,10**yb,counts.T,cmap=cmap,norm=colors.PowerNorm(.57),shading="flat")
        if log:
            ax.set_xscale("log")
        else:
            ax.set_xticks([0,.25,.5,.75,1])
        ax.set_yscale("log")
        fit=np.polyfit(a,b,1)
        xx=np.linspace(*limits[0],80)
        ax.plot(10**xx if log else xx,10**np.polyval(fit,xx),c="#c72b23",ls=(0,(5,4)),lw=1.23)
        ax.text(.036,.046,f"$R^2$ = {np.corrcoef(a,b)[0,1]**2:.2f}",transform=ax.transAxes,fontsize=7)
        cb=ax.figure.colorbar(art,cax=ax.inset_axes([.641,.949,.329,.04]),orientation="horizontal")
        cb.ax.tick_params(labelsize=5.4,length=0,pad=1)
        cb.ax.set_title("# pairs",fontsize=6.5,pad=1)
        cb.solids.set_rasterized(False)
        cb.outline.set_visible(False)
        ax.grid(color="#ededed",lw=.46)
        ax.tick_params(which="both",length=0)
        ax.spines[:].set_visible(False)
    elif kind=="distances":
        schematic(ax)
        ax.add_patch(patches.Rectangle((0,0),1,1,fc="none",ec="#999",lw=.8))
        x=np.linspace(.285,.85,len(d["labels"]))
        y=.637+.225*np.asarray(d["values"])
        arrow(ax,(.18,.915),(.947,.915),"black",.87)
        for j,s in enumerate(d["steps"]):
            ax.text(.1,.762-.16*j,s,ha="center",va="center",fontsize=7.3)
            if j:
                arrow(ax,(.1,.887-.16*j),(.1,.8-.16*j),"black",.67)
        ax.add_patch(patches.FancyBboxPatch((.219,.43),.728,.066,boxstyle="round,pad=.012,rounding_size=.035",
                     fc="#ededed",ec="#777",lw=.63))
        for j,(a,b,label) in enumerate(zip(x,y,d["labels"])):
            ax.add_patch(patches.RegularPolygon((a,b),5,radius=.078,orientation=j*.79,ec="#c7beb5",fc="#f7efe4",lw=.65))
            ax.scatter(a,b,s=41,c=["#edbc57","#c55432","#91694a","#bd3644"][j%4],ec="black",lw=.67,zorder=3)
            if j:
                arrow(ax,(x[j-1],y[j-1]),(a,b),"black",1.27,.21*(-1)**j,shrinkA=3,shrinkB=4)
            ax.text(a,.855,f"$t_{j}$",fontsize=7.5,ha="center")
            ax.text(a,.593,label,ha="center",fontsize=7.2)
            arrow(ax,(a,.56),(a,.33),"#888888",1.25)
            ax.scatter(a,.46,c="#8b8b8b",s=34)
            ax.text(a,.275,f"$w_{j}$",fontsize=8.3,ha="center")
        ax.text(.27,.112,r"$d(i,j)=1-\dfrac{\mathbf{w}_i\cdot\mathbf{w}_j}{\|\mathbf{w}_i\|\|\mathbf{w}_j\|}$",fontsize=8.5,va="center")
        ax.text(.82,.095,r"$\mathbf{w}_i\in\mathbb{R}^n$",fontsize=8,ha="center",bbox=dict(facecolor=PAPER,lw=.6))
    else:
        x=np.arange(len(d["categories"]))
        hues=["#cfa376","#646464"]
        for j,field in enumerate(("value","comparison")):
            y=np.asarray(d[field])
            ax.bar(x,y,width=.54,color=hues[j])
            ax.bar(x+.41,y*np.asarray(d["inner"]),width=.29,fc=PAPER,ec=hues[j],lw=.5,hatch="//////")
        ax.set_xticks(x,d["categories"],rotation=48,ha="right",fontsize=6.1)
        ax.set_yticks(np.arange(0,.71,.1))
        ax.set_xlim(-.56,len(x)-.16)
        ax.grid(axis="y",lw=.4,color="#e0e0e0")
        ax.spines[:].set_visible(False)
        ax.tick_params(length=0)
        handles=[Line2D([],[],marker="o",color=c,ms=6,lw=0) for c in hues]
        handles += [patches.Patch(facecolor=PAPER,edgecolor="#444444",hatch=s,lw=.54) for s in ("","/////")]
        ax.legend(handles,d["labels"],loc="lower center",bbox_to_anchor=(.5,1.0),borderaxespad=0,ncol=4,
                  fontsize=6.4,handlelength=1.58,columnspacing=.76,handletextpad=.36)


def study_example(doc):
    return doc


def check_panel(d, kind, key):
    for s in d.get('series', []):
        if not isinstance(s, dict):
            continue
        if 'low' in s and 'value' in s:
            values = np.array([s['low'], s['value'], s['high']], float)
            if not np.isfinite(values).all() or (np.diff(values, axis=0) < 0).any():
                raise ValueError(key + ' 区间必须覆盖点估计，且端点和估计均须有限')
        if 'y' in s:
            x = s['x'] if 'x' in s else d['x']
            if len(s['y']) != len(x):
                raise ValueError(key + ' 横纵数据长度不一致')
            if kind in ('fit', 'multiFit', 'quadratic') and len(set(x)) < (3 if kind == 'quadratic' else 2):
                raise ValueError(key + ' 拟合需要不同横坐标')
            if 'lower' in s or 'upper' in s:
                lo, hi = (np.asarray(s['lower']), np.asarray(s['upper']))
                if len(lo) != len(x) or len(hi) != len(x) or (not (lo <= hi).all()):
                    raise ValueError(key + ' 包络上下界或长度错误')
        if 'samples' in s and 'categories' in d:
            if len(s['samples']) != len(d['categories']) or not all((len(v) for v in s['samples'])):
                raise ValueError(key + ' 分组和样本数量不匹配或有空组')
    if kind == 'zoom':
        x0, x1, y0, y1 = d['zoom']
        if x0 >= x1 or y0 >= y1 or (not any((x0 <= v <= x1 for v in d['x']))):
            raise ValueError(key + ' 放大窗范围无效')
    if kind in ('matrix', 'table') and np.shape(d['values']) != (len(d['rows']), len(d['columns'])):
        raise ValueError(key + ' 矩阵形状须与行列标记相符')


def panel_style(ax, d, kind, i):
    if kind in ('residual', 'fit', 'cloud', 'transition', 'table', 'clock', 'rankerr', 'variance', 'lag', 'citydensity'):
        ax.tick_params(direction='in', length=2.8)
    if 'guide' in d:
        for item in d['guide']:
            ax.annotate(item['label'], xy=item['xy'], xytext=item['at'], textcoords='axes fraction', fontsize=7, ha='center', va='center', arrowprops=dict(arrowstyle='->', lw=0.78, color=INK))


def style_legend(fig, axes):
    """为同一语义的系列共用底部图例。"""


HANDLERS = {
    'citybars': (sample_cities, plot_cities),
    'citydensity': (sample_cities, plot_cities),
    'distances': (sample_cities, plot_cities),
    'itinerary': (sample_cities, plot_cities),
}


if __name__ == "__main__":
    main()
