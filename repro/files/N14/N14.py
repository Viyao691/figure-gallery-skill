"""N14 · 两套对照下的分布与统计
独立示例 · A 风格接近。使用模拟数据，仅用于看画法。
Reference: https://www.nature.com/articles/s41586-025-09539-1/figures/4

python N14.py --data data.json --out figures --format svg pdf png
python N14.py --write-example copy.json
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
ID = 'N14'
SEED = 14
PALETTE = ['#93bbe1', '#e7a9bc', '#676565', '#89769e']
SIZE = (9.14, 12.38)
PANELS = [
    ('a', 'groupTests', (0.068, 0.064, 0.891, 0.891)),
]
MARKS = [[]]
DESIGN = {}


def blend(a, b=PAPER, t=.5):
    return (1 - t) * np.array(colors.to_rgb(a)) + t * np.array(colors.to_rgb(b))


def names(n, stem=""):
    return [stem + (chr(65 + i) if i < 26 else str(i + 1)) for i in range(n)]


def small(ax):
    return ax.get_position().width * ax.figure.get_figwidth() < 2.35


def schematic(ax):
    ax.set(xlim=(0, 1), ylim=(0, 1))
    ax.set_axis_off()


def arrow(ax, start, end, c=INK, lw=.85, bend=0, **kwargs):
    ax.add_patch(patches.FancyArrowPatch(start, end, arrowstyle="-|>", mutation_scale=6,
                 connectionstyle=f"arc3,rad={bend}", color=c, lw=lw, **kwargs))


def density(values, xs):
    y = np.asarray(values, float)
    spread = np.std(y)
    h = max(spread * len(y) ** (-.2), np.ptp(xs) / 100, 1e-9)
    counts, edges = np.histogram(y, bins=min(len(y), 250), density=False)
    centres = (edges[:-1] + edges[1:]) / 2
    return np.exp(-.5 * ((xs[:, None] - centres) / h) ** 2) @ counts / (len(y) * h * np.sqrt(2*np.pi))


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



def bimodal_points(rng,n,offset=0):
    group=rng.choice(3,n,p=[.64,.205,.155])
    h=rng.normal(-.35+offset,.467,n)
    v=.413*h+rng.normal(-.14,.266,n)
    h+=np.choose(group,[.62,-.74,.75])
    v+=np.choose(group,[-.42,1.079,1.46])
    return np.c_[h,v]


def hotspot_points(q,xy,cut=(0,0),fs=5.88,fixed=None,rect=None,single=None,counts=True):
    """点按所在网格频数从低到高绘制。四区比例基于全部点，不按绘制范围截断。"""
    pos=np.asarray(xy,float)
    if pos.ndim!=2 or pos.shape[1]!=2 or not len(pos):raise ValueError("点云需为非空两列数组")
    u,v=pos.T
    h,xb,yb=np.histogram2d(u,v,bins=36)
    ix=np.searchsorted(xb[1:-1],u);iy=np.searchsorted(yb[1:-1],v)
    score=np.log1p(h[ix,iy])
    order=np.argsort(score)
    if single is None:
        q.scatter(u[order],v[order],s=1.29,lw=0,c=score[order],cmap="jet",alpha=.679)
    else:q.scatter(u,v,s=1.16,lw=0,c=single,alpha=.502)
    if fixed is None:fixed=[*tight_limits(u),*tight_limits(v)]
    q.set(xlim=fixed[:2],ylim=fixed[2:])
    if cut is not None:
        x,y=cut
        q.axhline(y,color=INK,lw=.738);q.axvline(x,color=INK,lw=.738)
        mask=(u>=x).astype(int)+2*(v>=y)
        if counts:
            for j,num in enumerate(np.bincount(mask,minlength=4)):
                q.text(.053+.897*(j%2),.048+.884*(j//2),f"{100*num/len(v):.1f}",transform=q.transAxes,
                   ha="left" if not j%2 else "right",va="bottom" if j<2 else "top",fontsize=fs,
                   bbox=dict(fc=PAPER,alpha=.793,ec="none",pad=.366))
    if rect is not None:
        a,b,w,h=rect
        q.add_patch(patches.Rectangle((a,b),w,h,fc="none",lw=.925,ec=INK))
        pct=np.mean((u>=a)&(u<a+w)&(v>=b)&(v<b+h))
        if counts:q.text(.954,.93,f"{pct:.1%}",ha="right",transform=q.transAxes,fontsize=fs,
                      va="center",bbox=dict(fc=PAPER,ec="none",pad=.557,alpha=.86))


def observation_bar(q,values,tones,labels=None,fs=6.04,raw=True,show_delta=True):
    """柱高为样本均值，竖线表示均值的标准误；显示差表示两组均值之差。"""
    groups=[vector(r) for r in values]
    means=np.array([r.mean() for r in groups])
    err=np.array([r.std(ddof=1)/np.sqrt(len(r)) if len(r)>1 else 0 for r in groups])
    for j,y in enumerate(groups):
        c=tones[j%len(tones)]
        q.bar(j,means[j],yerr=err[j],width=.629,fc=blend(c,PAPER,.293),ec=c,lw=.719,
              error_kw=dict(ecolor=INK,elinewidth=.724,capsize=2.07,capthick=.688))
        if raw:
            shift=((np.arange(len(y))*.61803399)%1-.5)*.456
            q.scatter(j+shift,y,s=11.26 if len(y)<19 else 3.84,lw=.37,ec=blend(c,INK,.225),fc=c,zorder=4)
    q.set_xlim(-.624,len(groups)-.372)
    a,b=tight_limits(np.concatenate(groups) if raw else np.r_[means-err,means+err],.053)
    a=min(0,a);b=max(b,0);h=b-a
    q.set_ylim(a-.021*h,b+(.298 if show_delta else .065)*h)
    if show_delta and len(means)>1:
        level=b+.059*h
        q.plot([0,0,len(groups)-1,len(groups)-1],[b,level,level,b],lw=.65,c=INK)
        q.text((len(groups)-1)/2,b+.085*h,f"Δ {means[-1]-means[0]:+.2g}",fontsize=fs,ha="center")
    if labels:
        q.set_xticks(range(len(labels)),labels,rotation=37 if len(labels)>2 or len(max(labels,key=len))>4 else 0,ha="right" if len(labels)>2 or len(max(labels,key=len))>4 else "center",
                     fontsize=fs)
    else:q.set_xticks([])


def density_tiers(q,signals,tones,keys=None,fs=6.13):
    flat=np.concatenate(signals)
    xx=np.linspace(*tight_limits(flat,.077),165)
    for j,v in enumerate(signals):
        u=density(v,xx);u=u/max(1e-13,u.max())
        c=tones[j%len(tones)]
        level=len(signals)-1-j
        q.fill_between(xx,level,level+1.14*u,ec=blend(c,INK,.267),fc=c,lw=.551,alpha=.791)
        q.axhline(level,c=INK,lw=.522)
    q.set_yticks(range(len(signals)),list(reversed(keys)),fontsize=fs) if keys else q.set_yticks([])
    q.set_xlim(min(xx),max(xx));q.set_ylim(-.013,len(signals)+.177)


def sample_groupTests(rng):
    studies = []
    for j, n in enumerate([2, 4, 2, 2, 2, 2, 2, 2, 2, 2, 2, 2, 2, 2, 2, 2]):
        group = names(n, 'Set ')
        mu = rng.uniform(1.1, 5, n)
        signals = [rng.normal(v + rng.normal(0, 0.083 * v, (6, 1)), 0.46, (6, 67)).ravel() for v in mu]
        samples = [rng.normal(v, 0.102 * v, 6) for v in mu]
        cloud = []
        if j in (2, 3, 8, 15):
            cloud = [bimodal_points(rng, 1057, 0.8 - k * 0.572) for k in range(2)]
        study = dict(names=group)
        if cloud:
            study.update(points=cloud, batches=7, threshold=[0.1, 0.17])
        elif j in (1, 9, 13, 14):
            study.update(samples=samples)
        else:
            study.update(signals=signals, batches=6)
        studies.append(study)
    x = np.linspace(0, 16, 9)
    return dict(a=dict(studies=studies, values=rng.normal(0, 1, (9, 21)), labels=names(9, 'Feature '), x=x, runs=rng.normal(0, 0.6, (3, 7, len(x))) + np.array([0.76, 1.47, 2.91])[:, None, None] * (x / 10) ** 2.25))


def compare_unit(ax,rect,data,kind,tones,fs=5.92,labels=True):
    x,y,w,h=rect
    vals=data.get("samples")
    if kind=="density":
        if vals is None:vals=[[np.mean(t) for t in np.split(np.asarray(y),data["batches"])] for y in data["signals"]]
        q=subpanel(ax,[x,y,w*.428,h],fs,True,2)
        density_tiers(q,data["signals"],tones,data["names"],fs)
        bx=.744
    elif kind=="cloud":
        mask=data.get("threshold",[.1,.17])
        if vals is None:
            vals=[[100*np.mean((x[:,0]>=mask[0])&(x[:,1]>=mask[1])) for x in np.array_split(np.asarray(y),data["batches"])] for y in data["points"]]
        for k,v in enumerate(data["points"]):
            q=subpanel(ax,[x+w*.337*k,y,w*.298,h],fs,True,2)
            hotspot_points(q,v,mask,fs*.87)
            q.set_title(data["names"][k],fontsize=fs+.55,pad=1.24)
            q.tick_params(labelleft=not k)
        bx=.79
    else:bx=0
    p=subpanel(ax,[x+w*bx,y,w*(1-bx),h],fs,False,3)
    observation_bar(p,vals,tones,data["names"] if labels else None,fs,True)


def draw_groupTests(ax,d,i):
    schematic(ax)
    ss=d["studies"];p=PALETTE[:2];v=PALETTE[2:]
    h=ax.inset_axes([.214,.877,.169,.127])
    m=h.pcolormesh(d["values"],cmap=group_palette(),lw=0,vmin=-2,vmax=2)
    h.set_yticks(np.arange(9)+.5,d["labels"]);h.set_xticks([]);h.tick_params(labelsize=6.47,length=0,pad=1.27)
    h.spines[:].set_visible(False)
    inset_bar(h,m,[1.066,.041,.043,.341],5.63,"vertical",[-2,0,2])
    compare_unit(ax,[.528,.899,.226,.096],ss[0],"density",p)
    compare_unit(ax,[.847,.899,.163,.096],ss[1],"bar",[v[0],p[0],v[1],p[1]])
    for j in range(2):compare_unit(ax,[.007+.543*j,.723,.458,.118],ss[2+j],"cloud",p)
    for j in range(3):
        compare_unit(ax,[.066+j*.349,.565,.25,.097],ss[4+j],"density",p)
        if j:
            compare_unit(ax,[.066+j*.349,.413,.25,.096],ss[6+j],"density" if j==1 else "cloud",v)
    for j in range(2):
        for k in range(5):
            a=.033+.041*(k%3);b=.477-.056*j+.017*(k//3)
            ax.scatter(a,b,s=32,fc=v[j],ec=INK,lw=.483)
        arrow(ax,(.126,b),(.171,b-.005),lw=.832)
        ax.scatter(.207,b-.005,fc=v[j],s=346,lw=.655,ec=INK)
    compare_unit(ax,[.287,.413,.065,.096],ss[9],"bar",v)
    for j in range(3):
        compare_unit(ax,[.045+.364*j,.249,.24,.106],ss[10+j],"density",v)
    q=subpanel(ax,[.011,.033,.164,.136],6.28,False,3)
    for j,row in enumerate(d["runs"]):
        y=np.asarray(row);mean=y.mean(0);se=y.std(0,ddof=1)/len(y)**.5
        q.errorbar(d["x"],mean,yerr=se,c=[v[0],v[1],INK][j],ms=3.18,fmt=["o-","s-","^-"][j],lw=.902,capsize=1.31)
    q.set_xlabel("Time",fontsize=6.83);q.set_ylabel("Score",fontsize=6.94)
    for j in range(2):compare_unit(ax,[.261+.141*j,.032,.071,.116],ss[13+j],"bar",v)
    compare_unit(ax,[.565,.032,.393,.123],ss[15],"cloud",v)
    panel_letters(ax,[(-.004,1.024),(.461,1.024),(.798,1.024),(-.056,.87),(.487,.87),(-.047,.696),(.298,.696),
                     (.674,.696),(-.052,.54),(.676,.54),(-.041,.379),(.334,.379),(.693,.379),(-.056,.19),(.206,.19),(.51,.19)])


def group_palette():
    return colors.LinearSegmentedColormap.from_list("score",["#2172b5","#83bfe9","#fefefe","#f1b7ca","#cd4676"])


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


def vector(values,label='数据',minimum=1):
    arr=np.asarray(values,float)
    if arr.ndim!=1 or len(arr)<minimum or not np.isfinite(arr).all():
        raise ValueError(label+" 应是一维有限数值，长度至少为 "+str(minimum))
    return arr


def tight_limits(a,pad=.05):
    lo,hi=np.min(a),np.max(a)
    gap=(hi-lo)*pad if hi>lo else max(abs(lo)*pad,1e-3)
    return float(lo-gap),float(hi+gap)


def inset_bar(ax,artist,box,fs=6,orient="horizontal",ticks=None):
    sub=ax.inset_axes(box)
    cb=ax.figure.colorbar(artist,cax=sub,orientation=orient,ticks=ticks)
    sub.tick_params(labelsize=fs,length=2,pad=1.7,width=.52)
    cb.outline.set_linewidth(.48)
    if cb.solids is not None:cb.solids.set_rasterized(False)
    return cb


def subpanel(ax,box,fs=6.8,frame=False,ticks=4):
    a=ax.inset_axes(box)
    if not frame:a.spines[["top","right"]].set_visible(False)
    a.xaxis.set_major_locator(MaxNLocator(ticks))
    a.yaxis.set_major_locator(MaxNLocator(ticks))
    a.tick_params(length=1.95,width=.55,pad=1.53,labelsize=fs)
    a.spines[:].set_linewidth(.621)
    return a


DRAW = {
    'groupTests': draw_groupTests,
}
EXAMPLE = sample_groupTests
make_example = page_sample
render = page_render


if __name__ == "__main__":
    main()
