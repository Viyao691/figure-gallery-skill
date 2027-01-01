"""N11 · 热图与气泡矩阵分层
独立示例 · B 部分接近。使用模拟数据，仅用于看画法。
Reference: https://www.nature.com/articles/s41586-025-09539-1/figures/1

python N11.py --data data.json --out figures --format svg pdf png
python N11.py --write-example copy.json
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
ID = 'N11'
SEED = 11
PALETTE = ['#5392c7', '#b9d4ed', '#f4d8e5', '#dc83a7']
SIZE = (10.49, 12.44)
PANELS = [
    ('a', 'matrixStages', (0.053, 0.076, 0.895, 0.881)),
]
MARKS = [[]]
DESIGN = {'font': 7.36}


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



def workshop_icon(ax,kind,tone="#101010"):
    """线描图标。四周留出 5% 供对齐与连接。"""
    schematic(ax)
    ax.set_aspect("equal")
    def person(u,v,r):
        ax.add_patch(patches.Circle((u,v+r*.49),r*.248,fc=tone,lw=0))
        ax.add_patch(patches.FancyBboxPatch((u-r*.418,v-r*.306),r*.836,r*.507,boxstyle="round,pad=0.004,rounding_size=.047",
                                            fc=tone,lw=0))
        ax.add_patch(patches.Ellipse((u,v+r*.502),.312*r,.337*r,fc=PAPER,lw=0))
    if kind=="team":
        for x,y in [(.257,.29),(.748,.29),(.5,.695)]:person(x,y,.379)
        ax.plot([.248,.5,.75,.248],[.29,.707,.29,.29],lw=1.42,c=tone,zorder=0)
    elif kind=="talk":
        for k in range(2):
            a=.084+k*.24;b=.452-k*.184
            ax.add_patch(patches.Polygon([(a,b),(a+.247,b),(a+.36,b-.141),(a+.364,b),(a+.559,b),(a+.559,b+.378),(a,b+.378)],
                         ec=tone,fc=PAPER,lw=1.21))
    elif kind=="model":
        person(.5,.419,.752)
        ax.add_patch(patches.Rectangle((.187,.112),.626,.364,fc=tone,ec=PAPER,lw=1.21))
        ax.plot([.106,.904],[.083]*2,c=tone,lw=2.07)
        ax.text(.5,.281,"< / >",ha="center",va="center",color=PAPER,fontsize=8.73)
    elif kind=="laptop":
        ax.add_patch(patches.Rectangle((.1,.24),.8,.559,ec=tone,fc=PAPER,lw=1.38))
        ax.add_patch(patches.Rectangle((.153,.29),.694,.453,ec=tone,fc=PAPER,lw=.97))
        ax.plot([.031,.969],[.166]*2,c=tone,lw=2.02)
        for w in [.325,.161]:ax.add_patch(patches.Ellipse((.5,.53),w,.315,lw=.998,ec=tone,fc="none"))
        ax.plot([.342,.658],[.53]*2,color=tone,lw=.824)
    elif kind=="search":
        ax.add_patch(patches.Circle((.41,.577),.303,ec=tone,fc=PAPER,lw=2.596))
        ax.plot([.623,.879],[.361,.105],color=tone,lw=2.79)
        ax.plot([.232,.338,.44,.47,.595],[.53,.633,.451,.686,.535],c=tone,lw=1.04)
    elif kind=="optics":
        for a in [.251,.749]:
            ax.add_patch(patches.Polygon([(a-.191,.207),(a-.126,.776),(a+.126,.776),(a+.191,.207)],fc=tone))
            ax.add_patch(patches.Rectangle((a-.094,.785),.188,.117,fc=tone,lw=0))
        ax.plot([.336,.667],[.531]*2,c=tone,lw=2.36)
    else:raise ValueError("未指定研讨图标")


def sample_matrixStages(rng):
    n = 294
    m = 32
    v = rng.normal(0, 0.514, (n, m))
    for j, idx in enumerate(np.array_split(np.arange(n), 8)):
        v[idx] += rng.normal(0, 0.38, (1, m))
        v[idx, :4] += np.sin(j * 1.1 - 1.55) * 1.99
        v[idx, 4:] += np.sin((np.arange(m - 4)[None, :] + j * 3) * 0.342) * 0.66
    raw = v
    edges = np.linspace(0, len(raw), 9, dtype=int)
    points = []
    for j in range(2):
        xy = rng.multivariate_normal([0, 0], [[1, -0.45], [-0.45, 1]], size=1977)
        idx = np.digitize(xy[:, 0], [-0.5, 0.66])
        pts = rng.normal(0, 0.67, (15, 2)) + np.repeat([[0.4, 2], [-0.76, 0.07], [2, -1]], 5, axis=0)
        points.append(dict(xy=xy, code=idx, centres=pts))
    return dict(a=dict(raw=raw, edges=edges, samples=names(8, 'Set '), keys=names(8, 'T'), categories=['Reference', 'Day 1', 'Day 2', 'Day 3', 'Day 4', 'Day 5', 'Day 6', 'Day 7'], variables=names(48, 'I'), windows=[4, 4, 4, 4, 4, 4, 4, 4], views=points, cut=0.67, subtitle='Group profiles', stages=['Start', 'Phase 1', 'Phase 2', 'Finish']), **{})


def group_palette():
    return colors.LinearSegmentedColormap.from_list("score",["#2172b5","#83bfe9","#fefefe","#f1b7ca","#cd4676"])


def profile_dots(ax,z,limit,samples,fs=6.39,rounding=False,focus=False):
    from matplotlib.cm import ScalarMappable
    v=np.asarray(z)
    h,w=v.shape
    ax.set_xlim(-.53,w-.47);ax.set_ylim(h-.47,-.53)
    ax.set_xticks([]);ax.set_yticks(range(h),samples,fontsize=fs);ax.yaxis.tick_right()
    ax.tick_params(pad=2.63,length=0)
    ax.spines[:].set_visible(False)
    m=ScalarMappable(colors.Normalize(-limit,limit),group_palette())
    for (j,k),t in np.ndenumerate(v):
        c=m.to_rgba(t)
        if rounding:
            ax.add_patch(patches.FancyBboxPatch((k-.471,j-.437),.93,.88,
                    boxstyle="round,pad=.001,rounding_size=.231",fc=c,lw=.211,ec="#c9c9c9"))
        else:
            s=(16+7*min(3,abs(t))) if focus else 32
            ax.scatter(k,j,s=s,fc=c,ec=INK,lw=.548)
    return m


def matrix_runs(q,d,labels=True):
    start=0
    for k,width in enumerate(d["windows"]):
        xf=q.get_xaxis_transform()
        q.plot([start-.462,start+width-.535],[1.02]*2,c="#78b8ac" if k%2 else INK,lw=1.14,transform=xf,clip_on=False)
        if labels:q.text(start-.5+width*.5,1.049,d["keys"][k],ha="center",fontsize=6.64,transform=xf)
        start+=width


def draw_matrixStages(ax,d,i):
    schematic(ax)
    data=np.asarray(d["raw"])
    cuts=d["edges"]
    n,f=data.shape
    if cuts[0]!=0 or cuts[-1]!=n or min(np.diff(cuts))<=0 or sum(d["windows"])!=f:raise ValueError("行组或列组没有覆盖完整数据区间")
    g=[data[l:r] for l,r in zip(cuts,cuts[1:])]
    s=np.stack([a.mean(0) for a in g])
    ax.text(.452,.697,d["subtitle"],fontsize=7.43,ha="center")
    q=ax.inset_axes([.589,.88,.356,.125])
    m=profile_dots(q,s,1.3,d["samples"],6.18,True);matrix_runs(q,d)
    inset_bar(q,m,[.688,-.189,.311,.048],5.92,ticks=[-1,0,1])
    for j,y in enumerate([.97,.894]):
        arrow(ax,(.046,y),(.447,y),lw=.931)
        for k,t in enumerate(d["stages"]):
            x=.067+k*.115
            for sample in range(5):
                u=x+.014*(sample%3);v=y+.016+.012*(sample//3)
                ax.scatter(u,v,s=47,fc=group_palette()(.11+.105*k if j else .94-.105*k),ec="#808080",lw=.453)
            ax.text(x+.013,y-.017,t,fontsize=6.72,ha="center")
    a=ax.inset_axes([.008,.484,.292,.323])
    art=a.pcolormesh(np.arange(f+1)-.5,np.arange(n+1)-.5,data,cmap=group_palette(),vmin=-3.1,vmax=3.1,lw=0)
    a.invert_yaxis();a.set_xticks([])
    a.set_yticks((np.asarray(cuts[1:])+cuts[:-1])*.5-.5,range(1,9))
    a.tick_params(labelsize=7.02,pad=2.06,length=0);a.spines[:].set_visible(False)
    for b in cuts:a.axhline(b-.5,lw=.758,c=PAPER)
    for k,name in enumerate(d["samples"]):
        y=cuts[k]+np.argmax(abs(g[k]).mean(1))
        a.annotate(name,xy=(f-.56,y),xytext=(f+.98,(cuts[k]+cuts[k+1])*.5),textcoords="data",va="center",fontsize=6.44,
                    arrowprops=dict(arrowstyle="-",lw=.455))
    matrix_runs(a,d)
    inset_bar(a,art,[.65,-.043,.352,.0173],5.73,ticks=[-3,0,3])
    b=subpanel(ax,[.699,.715,.221,.122],6.39,False,3)
    score=np.std(s,1)
    idx=np.argsort(score)
    b.barh(range(len(idx)),score[idx],fc="#dbcde8",height=.757)
    b.set_yticks(range(len(idx)),np.array(d["samples"])[idx])
    b.set_xlabel("Spread of group means",fontsize=6.57,labelpad=1.05)
    p=ax.inset_axes([.466,.487,.403,.156])
    art=profile_dots(p,s[:,::-1],1.26,d["samples"],6.82,True);matrix_runs(p,dict(d,keys=d["keys"][::-1],windows=d["windows"][::-1]))
    inset_bar(p,art,[.704,-.071,.294,.042],5.91,ticks=[-1,0,1])
    for j,raw in enumerate(d["views"]):
        y=.356-j*.114
        u=subpanel(ax,[.315,y,.117,.085],5.76,True,2)
        xx=np.array(raw["xy"]);u.scatter(*xx.T,c=raw["code"],s=1.04,cmap="winter",alpha=.436,lw=0)
        u.axhline(0,color=INK,lw=.67);u.axvline(0,color=INK,lw=.67)
        u.add_patch(patches.Rectangle((-.62,-.62),1.28,1.22,ec=INK,fc="none",lw=.883))
        a=subpanel(ax,[.489,y,.119,.085],5.77,True,2)
        for k,pts in enumerate(np.split(np.asarray(raw["centres"]),3)):
            c=["#c6c6c6","#5fa5b8","#7fb775"][k]
            a.scatter(*pts.T,fc=c,ec=INK,lw=.25,s=12.5)
            a.add_patch(patches.Ellipse(pts.mean(0),np.ptp(pts[:,0])*1.28,np.ptp(pts[:,1])*1.35,fc=c,lw=0,alpha=.29))
    q=ax.inset_axes([.678,.266,.166,.158]);summary=np.array([r.mean(1) for r in np.split(s,4,axis=1)]).T
    m=profile_dots(q,summary,1.241,d["samples"],6.56,True)
    inset_bar(q,m,[.417,-.085,.556,.042],5.91,ticks=[-1,0,1])
    for j in range(2):
        y=.407-.084*j
        for k in range(2):
            x=.042+.155*k
            ax.scatter(x,y,s=206,fc=["#ca9994","#86bbc8"][j],ec=INK,lw=.669)
            ax.text(x,y-.026,d["stages"][j*2+k],fontsize=6.91,ha="center")
        arrow(ax,(.069,y),(.168,y),lw=.864)
        arrow(ax,(.112,y-.013),(.112,y-.05),lw=1.07)
    for j,lab in enumerate(["Input","View"]):
        q=ax.inset_axes([.015+.127*j,.232,.091,.052]);workshop_icon(q,["laptop","search"][j])
        q.text(1.,.034,lab,fontsize=6.07)
    q=ax.inset_axes([.011,.045,.666,.113])
    width=len(d["variables"])
    if n<width:raise ValueError("逐行特征表至少需要和标签一样多的样本")
    z=np.array([np.mean(a,1) for a in np.split(data[:width],np.cumsum(d["windows"])[:-1],axis=1)])
    m=profile_dots(q,z,d["cut"],d["categories"],5.94,False,True);q.yaxis.tick_left()
    q.set_xticks(range(width),d["variables"],rotation=58,ha="right",fontsize=5.71)
    inset_bar(q,m,[1.017,.216,.013,.64],5.73,"vertical",[-.5,0,.5])
    for j,z in enumerate([s[:4],s[4:]]):
        q=ax.inset_axes([.835,.118-.079*j,.166,.054])
        q.pcolormesh(z[:,::2],cmap=group_palette(),vmin=-1.4,vmax=1.4)
        q.set_xticks([]);q.set_yticks(np.arange(4)+.5,d["samples"][j*4:j*4+4]);q.tick_params(labelsize=5.59,length=0)
        q.spines[:].set_visible(False)
    panel_letters(ax,[(-.039,1.035),(.534,1.047),(-.04,.839),(.565,.836),(.422,.684),(-.042,.45),(.268,.449),(.643,.451),(-.038,.201),(.752,.204)])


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
    'matrixStages': draw_matrixStages,
}
EXAMPLE = sample_matrixStages
make_example = page_sample
render = page_render


if __name__ == "__main__":
    main()
