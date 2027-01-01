"""N48 · 双回归散点与路径系数组图
独立示例 · A 风格接近。使用模拟数据，仅用于看画法。
Reference: https://www.nature.com/articles/s41467-024-51355-0/figures/4

python N48.py --data data.json --out figures --format svg pdf png
python N48.py --write-example copy.json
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
ID = 'N48'
SEED = 48
PALETTE = ['#F8CBAD', '#BDD7EE', '#F8766D', '#4464FF']
SIZE = (9.653, 9.59)
PANELS = [
    ('a', 'coolingFit', (0.084, 0.651, 0.409, 0.338)),
    ('b', 'coolingFit', (0.518, 0.651, 0.461, 0.338)),
    ('c', 'regressionNetwork', (0.031, 0.036, 0.961, 0.537)),
]
MARKS = [[0.096, 0.983], [0.528, 0.983], [0.097, 0.593]]
DESIGN = {'font': 10.31, 'letter': 14.573}


def color(i):
    return PALETTE[i % len(PALETTE)]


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


def mean_fit(x,y,critical,degree=1):
    """多项式最小二乘，返回同方差假设下拟合均值的标准误差带。临界值由调用方给出。"""
    if len(x)<degree+2 or np.unique(x).size<=degree or not np.isfinite(critical) or critical<0:
        raise ValueError('数据不足以拟合或区间临界值无效')
    t=np.linspace(x.min(),x.max(),140)
    X=np.vander(x,degree+1)
    Y=np.vander(t,degree+1)
    coef,_,rank,_=np.linalg.lstsq(X,y,rcond=None)
    if rank<degree+1:raise ValueError('拟合自变量秩不足')
    pred=Y@coef
    sigma=np.linalg.norm(y-X@coef)/np.sqrt(len(y)-degree-1)
    length=critical*sigma*np.linalg.norm(Y @ np.linalg.pinv(X),axis=1)
    return t,pred,length


def sample_cooling(rng):
    n = 468
    q = rng.normal(0, 1, (5, n))
    q[2] = 0.38 * q[1] + 0.91 * q[2]
    g = (q[0] < 0.14).astype(int)
    x = 0.076 - 0.007 * q[1] + 0.011 * q[2] + rng.normal(0, 0.019, n) + 0.022 * g * rng.exponential(0.92, n)
    z = np.clip(0.36 + 0.064 * q[0] + 0.101 * q[1] - 0.054 * q[2] - 0.036 * q[3] + 0.044 * q[4] + rng.normal(0, 0.093, n), 0.074, 0.753)
    y = 1.9 + 28 * (x - 0.064) + 7.33 * (z - 0.221) - 0.23 * g - 0.064 * q[1] + 0.088 * q[3] + rng.normal(0, 0.553, n)
    return dict(a=dict(values=np.vstack([q, x, z, y]), groups=g, names=['GDP per\ncapita', 'Rainfall', 'Temperature', 'Topography', 'City size', 'Cooling efficiency', 'Green area', 'Cooling capacity'], legend=['Region A', 'Region B'], xlabel=['Cooling efficiency', 'Green area'], ylabel='Cooling capacity (°C)', threshold=0.52, cut_label='Reference level', critical=1.96), b=dict(surface_from='a'), c=dict(surface_from='a'))


def cooling_table(d):
    a=np.asarray(d["values"],float)
    if a.ndim!=2 or a.shape[0]!=8 or a.shape[1]<8 or not np.isfinite(a).all() or np.any(a.std(axis=1)<1.e-10):
        raise ValueError("需要八个非恒定变量，列为相同顺序的至少八条完整观测")
    return a


def draw_coolingFit(ax,d,i):
    a=cooling_table(d);x,y=a[5+i],a[7]
    g=np.asarray(d["groups"])
    if g.shape!=x.shape or g.min()<0 or g.max()>=len(d["legend"]):raise ValueError("每条观测都需有效的分组编号")
    t,v,e=mean_fit(x,y,d["critical"])
    m,b=np.polyfit(x,y,1);r=np.corrcoef(x,y)[0,1]**2
    ax.spines[:].set_visible(True)
    for j,label in enumerate(d["legend"]):
        ax.scatter(x[g==j],y[g==j],s=11.272,c=["#02bbf4","#ff796d"][j%2],lw=.095,ec=PAPER,label=label,zorder=3.243)
    ax.fill_between(t,v-e,v+e,fc="#777777",alpha=.395,lw=0,zorder=3.455)
    ax.plot(t,v,color=INK,lw=1.643,zorder=3.692)
    sign="+" if m>=0 else "−"
    ax.text(.105,.968,f"y = {b:.2f} {sign} {abs(m):.2f} x\nR² = {r:.2f}    n = {len(x)}",
            va="top",fontsize=9.618,style="italic",transform=ax.transAxes)
    if not i:ax.legend(loc="upper right",fontsize=9.283,labelspacing=.342,handlelength=1.19,markerscale=1.412,borderaxespad=.253)
    else:
        ax.tick_params(labelleft=False)
        if d.get("threshold") is not None:
            v=d["threshold"]
            ax.axvline(v,color=color(2),lw=.834,ls="--")
            ax.annotate(d["cut_label"],(v,.752),xycoords=("data","axes fraction"),xytext=(-5,0),textcoords="offset points",
                        ha="right",va="center",fontsize=8.742,bbox=dict(facecolor=PAPER,alpha=.711,pad=.5,ec="none"))
    ax.set_xlabel(d["xlabel"][i],fontsize=11.212,labelpad=2.819)
    if not i:ax.set_ylabel(d["ylabel"],fontsize=10.989)
    each=[mean_fit(a[j],y,d["critical"]) for j in [5,6]]
    lo=min(y.min(),min(min(f-e) for x,f,e in each));hi=max(y.max(),max(max(f+e) for x,f,e in each))
    ax.set_ylim(lo-(hi-lo)*.044,hi+(hi-lo)*.32)
    ax.xaxis.set_major_locator(MaxNLocator(4));ax.yaxis.set_major_locator(MaxNLocator(5))


def draw_regressionNetwork(ax,d,i):
    drawing_board(ax,627,361)
    a=cooling_table(d)
    vals=(a-a.mean(axis=1)[:,None])/a.std(axis=1)[:,None]
    scores={};coeff={}
    for j,preds in [(5,[1,2,3]),(6,[0,1,2,3,4]),(7,[5,6,0,1,3])]:
        x=vals[preds].T
        b,_,rank,_=np.linalg.lstsq(x,vals[j],rcond=None)
        if rank!=len(preds):raise ValueError("解释变量共线，调整模型后再画路径系数")
        coeff.update({(k,j):v for k,v in zip(preds,b)})
        scores[j]=1-np.var(vals[j]-x @ b)
    coeff[(1,2)]=np.corrcoef(vals[1],vals[2])[0,1]
    boxes=[[70,302,76,40],[177,302,103,40],[330,302,103,40],[449,302,100,40],[565,302,76,40],
           [182,152,156,50],[444,152,156,50],[315,48,192,51]]
    for j,(x,y,w,h) in enumerate(boxes):
        label=d["names"][j]+(f"\nR² = {scores[j]:.2f}" if j>=5 else "")
        plate_rect(ax,[x-w/2,y-h/2,w,h],label,["#cdcdcd",color(0),color(0),color(0),"#cdcdcd","#e3f1d9","#e3f1d9",color(1)][j],
                   INK,11.621,1.297,bold=True,z=2.743)
    paths=[(1,2,[(229,302),(278,302)],(254,312)),(0,6,[(77,281),(380,177)],(190,246)),
           (1,6,[(177,281),(424,177)],(290,234)),(1,5,[(151,281),(151,177)],(151,218)),
           (2,5,[(304,281),(182,177)],(218,206)),(2,6,[(354,281),(467,177)],(414,225)),
           (3,5,[(416,281),(245,177)],(351,241)),(3,6,[(476,281),(476,177)],(476,248)),
           (4,6,[(552,281),(496,177)],(518,216)),(5,7,[(182,126),(278,74)],(229,102)),
           (6,7,[(444,126),(353,74)],(399,102)),(0,7,[(52,281),(52,56),(219,56)],(52,154)),
           (1,7,[(177,322),(177,344),(17,344),(17,35),(219,35)],(17,219)),
           (3,7,[(449,322),(449,344),(608,344),(608,47),(411,47)],(608,213))]
    for j,k,pts,pos in paths:
        t=coeff[j,k];c=color(3) if t>=0 else "#ef3724"
        width=.91+min(1,abs(t))*4.11
        if (j,k)==(1,2):
            for side in pts:wire(ax,[[253,302],side],c,width,10.71)
        else:
            u,v=np.asarray(pts[-2:],float)
            tdir=(v-u)/np.linalg.norm(v-u);rot=np.array([tdir[1],-tdir[0]])
            wire(ax,[*pts[:-1],v-(width*1.6+3)*tdir],c,width,0,ls="--" if abs(t)<.075 else "-",z=2.184)
            tip=v-(width*2.41+4)*tdir
            shape_fill(ax,[v,tip+rot*(2+width*.798),tip+tdir*width*.429,tip-rot*(2+width*.798)],c,z=2.375)
        sheet_note(ax,*pos,f"{t:.2f}",11.071,b=True,z=4.294,bbox=dict(fc=PAPER,ec="none",pad=.788))
    sheet_note(ax,315,7,f"Standardized slopes   ·   ↔ correlation   |   dashed if |β| < 0.075    |    n = {a.shape[1]}",9.711,b=True)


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
    if source:=d.get("surface_from"):
        d.update(spec[source])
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
    'coolingFit': draw_coolingFit,
    'regressionNetwork': draw_regressionNetwork,
}
EXAMPLE = sample_cooling
make_example = page_sample
render = page_render


if __name__ == "__main__":
    main()
