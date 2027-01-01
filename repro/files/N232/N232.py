"""N232 · 沉降驱动的气泡与三元图
独立示例 · A 风格接近。使用模拟数据，仅用于看画法。
Reference: https://www.nature.com/articles/s41586-025-09928-6/figures/3

python N232.py --data data.json --out figures --format svg pdf png
python N232.py --write-example copy.json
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
ID = 'N232'
SEED = 232
PALETTE = ['#be201f', '#ffea6b', '#c7e3f3', '#4231a8']
SIZE = (10.85, 4.87)
PANELS = [
    ('a', 'siteRelation', (0.068, 0.134, 0.411, 0.815)),
    ('b', 'triangleMap', (0.546, 0.118, 0.433, 0.832)),
]
MARKS = [[0.009, 0.983], [0.508, 0.983]]
DESIGN = {'font': 7.1}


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



def sample_ternary_study(rng):
    n = 38
    ids = ['C' + str(i + 1).zfill(2) for i in range(n)]
    x = np.clip(rng.normal(0.15, 3.95, n), -8, 8)
    y = -3.3 + 0.38 * x + rng.normal(0, 1.94, n)
    x[:2] = [-4.9, -3.65]
    y[:2] = [-11.3, -9.8]
    bounds = [-15, 10]
    cm = 'Change (%)'
    unit = 'Exposure (%)'
    axes = ['Factor A', 'Factor B', 'Factor C']
    xlabel = 'Change in X (index/yr)'
    ylabel = 'Change in Y (index/yr)'
    changes = rng.uniform(-100, 100, n)
    area = rng.uniform(0.036, 0.47, n) ** 2 * 170
    area[:2] = [96, 61]
    area[5] = 79
    mix = rng.dirichlet([1.21, 1.03, 1.25], n)
    scores = rng.beta(0.76, 1.35, n) * 9
    return dict(a=dict(labels=ids, x=x, y=y, measure=changes, area=area, xlabel=xlabel, ylabel=ylabel, xlim=bounds, ylim=bounds, scale=cm, domain=[-100, 100], area_key=unit, size_ticks=[10, 30, 60, 100], equal_units=True), b=dict(location_ids='a', axes=axes, metric='Rate (index)', domain=[0, 9], sites={uid: dict(mix=row, score=v) for uid, row, v in zip(ids, mix, scores)}))


def site_labels(ax,xy,names,radii,fs,reserved=(),triangle=None,trend=None):
    """在显示坐标中为圆点、色标和图例预留区域。离开点位的标注用引线回指。"""
    from matplotlib.textpath import TextPath
    ax.apply_aspect()
    factor=72/ax.figure.dpi
    pts=ax.transData.transform(xy)*factor
    frame=np.array(ax.bbox.extents)*factor
    avoid=[(x-r-1,y-r-1,x+r+1,y+r+1) for (x,y),r in zip(pts,radii)]
    for box in reserved:
        avoid.append(tuple((ax.transAxes.transform(np.asarray(box).reshape(2,2))*factor).ravel()))
    if trend is not None:
        p,q=ax.transData.transform(trend)*factor
        avoid.extend((x-1,y-.95,x+1,y+.95) for x,y in np.linspace(p,q,165))
    if triangle is not None:
        (x0,y0),(x1,_),(_,y2)=ax.transData.transform(triangle)*factor
        k=2*(y2-y0)/(x1-x0)
    dist=np.linalg.norm(pts[:,None,:]-pts[None,:,:],axis=2)
    order=np.argsort(-(dist<25).sum(axis=1),kind="stable")
    directions=np.stack([np.cos(np.arange(16)*np.pi/8),np.sin(np.arange(16)*np.pi/8)],axis=1)
    for j in order:
        x,y=pts[j];r=radii[j];name=str(names[j])
        w=TextPath((0,0),name,size=fs).get_extents().width*.5+1.15;h=fs*.55+1
        if not np.isfinite(w) or not name.strip():raise ValueError("地点短标需非空")
        dirs=directions*np.where(pts[j]>np.mean(pts,axis=0),1.,-1.)
        touch=np.minimum(w/np.maximum(.001,abs(dirs[:,0])),h/np.maximum(.001,abs(dirs[:,1])))
        far=np.array([0,4,9,15,22,30,39,49,61])
        offsets=((r+touch+2+far[:,None])[:,:,None]*dirs).reshape(-1,2)
        dx,dy=offsets.T
        l=x+dx-w;b=y+dy-h;rr=x+dx+w;t=y+dy+h
        bounds=np.asarray(avoid)
        ovx=np.maximum(0,np.minimum(rr[:,None],bounds[:,2])-np.maximum(l[:,None],bounds[:,0]))
        ovy=np.maximum(0,np.minimum(t[:,None],bounds[:,3])-np.maximum(b[:,None],bounds[:,1]))
        overflow=sum(np.maximum(0,value) for value in (frame[0]+2-l,frame[1]+2-b,rr+2-frame[2],t+2-frame[3]))
        penalty=1000*overflow+35*(ovx*ovy).sum(axis=1)+np.hypot(dx,dy)+.46*np.abs(dy)
        if triangle is not None:
            outside=np.maximum(0,y0+1-b)+np.maximum(0,(t+1-y0)-k*(l-x0))+np.maximum(0,(t+1-y0)-k*(x1-rr))
            penalty+=outside*48
        idx=np.argmin(penalty)
        if overflow[idx]>.1:raise ValueError("标注超出画板，请缩短地点名")
        avoid.append((l[idx],b[idx],rr[idx],t[idx]))
        off=offsets[idx]
        lead=dict(arrowstyle="-",lw=.54,color="#373737",shrinkA=.9,shrinkB=r+.5) if np.linalg.norm(off)>r+w+2.3 else None
        ax.annotate(name,xy[j],xytext=off,textcoords="offset points",ha="center",va="center",
                    fontsize=fs,color=INK,arrowprops=lead,zorder=4)


def draw_siteRelation(ax,d,i):
    x,y=paired(d);labels=d["labels"];n=len(x)
    size=vector(d["area"]);v=vector(d["measure"])
    if n<2 or len(labels)!=n or len(set(labels))!=n or len(size)!=n or len(v)!=n or min(size)<0:
        raise ValueError("位置编号须唯一，气泡面积、色值和成对观测须一一对应")
    limits=np.asarray(d["domain"],float);keys=vector(d["size_ticks"])
    if limits.shape!=(2,) or not np.isfinite(limits).all() or limits[0]>=limits[1] or min(v)<limits[0] or max(v)>limits[1]:
        raise ValueError("色标范围应覆盖每个对象的指标")
    if len(keys)>4 or min(keys)<=0 or np.any(np.diff(keys)<=0):raise ValueError("面积键请用至多四个递增正数")
    scale=float(d.get("area_factor",4.2))
    if not np.isfinite(scale) or scale<=0:raise ValueError("面积系数须为正数")
    axis_names(ax,d,8.9)
    ax.spines[:].set_visible(True)
    ax.tick_params(labelsize=7.6,length=2.5)
    for data,lim in [(x,ax.get_xlim()),(y,ax.get_ylim())]:
        if min(data)<lim[0] or max(data)>lim[1]:raise ValueError("坐标轴范围未覆盖数据")
    if d.get("equal_units"):
        low=max(min(ax.get_xlim()),min(ax.get_ylim()));high=min(max(ax.get_xlim()),max(ax.get_ylim()))
        if high>low:
            ax.plot([low,high],[low,high],lw=7.5,color="#efefef",zorder=0,solid_capstyle="butt")
            ax.annotate("1:1",(low,low),xytext=(7,3),textcoords="offset points",rotation=38,fontsize=6.7)
    order=np.argsort(-size)
    pal=colors.LinearSegmentedColormap.from_list("change",PALETTE,N=12)
    art=ax.scatter(x[order],y[order],s=size[order]*scale,c=v[order],cmap=pal,vmin=limits[0],vmax=limits[1],ec="#151515",lw=.71,zorder=3)
    inset_bar(ax,art,[.519,.911,.409,.034],6.5,ticks=np.linspace(*limits,3))
    ax.text(.724,.956,d["scale"],ha="center",fontsize=7.6,transform=ax.transAxes)
    lines=[f"Paired sites   n = {n}"];trend=None
    if np.ptp(x)>0:
        m,c=np.polyfit(x,y,1)
        pred=m*x+c
        xx=np.array([min(x),max(x)])
        trend=np.column_stack([xx,m*xx+c])
        ax.plot(*trend.T,color=INK,lw=.91,ls=(0,(3,2)),zorder=2)
        lines.extend([f"OLS slope   {m:.2f}",f"MAE   {np.mean(np.abs(y-pred)):.2f}"])
        if np.ptp(y)>0:lines.append(f"R²   {np.corrcoef(x,y)[0,1]**2:.2f}")
    else:lines.append("Constant X")
    ax.text(.031,.954,"\n".join(lines),transform=ax.transAxes,va="top",fontsize=7.9,linespacing=1.27)
    ax.text(.808,.239,d["area_key"],transform=ax.transAxes,ha="center",fontsize=7.7)
    for j,value in enumerate(keys):
        xp=.745 if j%2==0 else .891
        yp=.172-(j//2)*.071
        ax.scatter(xp-.046,yp,s=scale*value,fc="none",ec=INK,lw=.55,clip_on=False,transform=ax.transAxes)
        ax.text(xp,yp,f"{value:g}",fontsize=7.1,va="center",ha="left",transform=ax.transAxes)
    reserved=[(.01,.767,.323,.999),(.483,.846,.963,.999),(.625,.013,.992,.278)]
    site_labels(ax,np.column_stack([x,y]),labels,np.sqrt(size*scale)*.5,7.12,reserved,trend=trend)


def draw_triangleMap(ax,d,i):
    names=d["labels"];sites=d["sites"]
    if len(d["axes"])!=3 or len(set(d["axes"]))!=3:raise ValueError("请分别给三个不同的组成指标命名")
    if not names or len(set(names))!=len(names) or set(sites)!=set(names):raise ValueError("两块面板的地点编号须一一对应")
    p=np.asarray([sites[k]["mix"] for k in names],float)
    value=np.asarray([sites[k]["score"] for k in names],float)
    if p.shape!=(len(names),3) or not np.isfinite(p).all() or np.min(p)<0 or np.min(p.sum(axis=1))<=0:
        raise ValueError("每行须有三项同单位的非负分量且合计大于零")
    lo,hi=map(float,d["domain"])
    if not np.isfinite([lo,hi]).all() or not np.isfinite(value).all() or lo>=hi or min(value)<lo or max(value)>hi:
        raise ValueError("颜色范围未覆盖第二张图的指标")
    corners=np.array([[0,0],[1,0],[.5,np.sqrt(.75)]])
    xy=(p/p.sum(axis=1,keepdims=True)) @ corners
    ax.set_aspect("equal");ax.set_axis_off()
    ax.set_xlim(-.042,1.042);ax.set_ylim(-.054,.904)
    ax.plot(*corners[[0,1,2,0]].T,lw=.88,c=INK)
    for j in range(3):
        for f in np.arange(.2,1,.2):
            uv=corners[j]*f+(1-f)*corners[[(j+1)%3,(j+2)%3]]
            ax.plot(*uv.T,c="#e2e2e2",lw=.35,zorder=0)
            pos=uv[1];shift=np.array([[-.042,.008],[0,-.037],[.042,0]])[j]
            ax.text(*(pos+shift),f"{f:.1f}",ha="center",va="center",fontsize=7.1,color="#424242")
        x,y=corners[j]
        ax.text(x,y+(.037 if j==2 else -.068),d["axes"][j],ha="center",fontsize=8.2)
    pal=colors.LinearSegmentedColormap.from_list("rate",["#fffed6","#fee740","#f57f12","#b41106","#100602"])
    art=ax.scatter(*xy.T,c=value,s=34,cmap=pal,vmin=lo,vmax=hi,ec=INK,lw=.59,zorder=3)
    inset_bar(ax,art,[.906,.626,.039,.31],6.9,"vertical",np.linspace(lo,hi,4))
    ax.text(.876,.783,d["metric"],ha="center",va="center",rotation=90,transform=ax.transAxes,fontsize=7.8)
    ratios=p/p.sum(axis=1,keepdims=True)
    lines=["Mean shares",*[f"{key}   {v:.1%}" for key,v in zip(d["axes"],ratios.mean(axis=0))]]
    ax.text(.022,.954,"\n".join(lines),transform=ax.transAxes,va="top",fontsize=7.7,linespacing=1.27)
    site_labels(ax,xy,names,np.full(len(names),3.0),6.8,[(0,.763,.271,1),(.82,.596,1,1)],triangle=corners)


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
    if source:=d.get("location_ids"):d["labels"]=spec[source]["labels"]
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


def inset_bar(ax,artist,box,fs=6,orient="horizontal",ticks=None):
    sub=ax.inset_axes(box)
    cb=ax.figure.colorbar(artist,cax=sub,orientation=orient,ticks=ticks)
    sub.tick_params(labelsize=fs,length=2,pad=1.7,width=.52)
    cb.outline.set_linewidth(.48)
    if cb.solids is not None:cb.solids.set_rasterized(False)
    return cb


DRAW = {
    'siteRelation': draw_siteRelation,
    'triangleMap': draw_triangleMap,
}
EXAMPLE = sample_ternary_study
make_example = page_sample
render = page_render


if __name__ == "__main__":
    main()
