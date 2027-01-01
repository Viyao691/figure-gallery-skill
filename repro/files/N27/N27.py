"""N27 · 二维响应表与三维交互曲面
独立示例 · B 部分接近。使用模拟数据，仅用于看画法。
Reference: https://www.nature.com/articles/s41467-025-65441-4/figures/2

python N27.py --data data.json --out figures --format svg pdf png
python N27.py --write-example copy.json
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
ID = 'N27'
SEED = 27
PALETTE = ['#AC2427', '#4389BF', '#F3D8D9', '#E56465']
SIZE = (9.55, 12.82)
PANELS = [
    ('a', 'compareSurface', (0.051, 0.055, 0.925, 0.901)),
]
MARKS = [[]]
DESIGN = {'font': 7.38}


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



def sample_compareSurface(rng):
    y, x = np.mgrid[0:1.01:0.25, 0:1.01:0.25]
    level = []
    grids = []
    for j in range(4):
        change = np.sin(3 * x + 0.32) * np.sin(3 * y + 0.24) * (4 if j < 2 else 22) * (-1 if j == 1 else 1)
        grids.append(change)
        level.append((100 - 50 * x - 28 * y + change + rng.normal(0, 3, x.shape)).clip(min=0))
    points = []
    for j in range(4):
        u = rng.normal((-1) ** j * 0.21, 0.835, 926)
        z = rng.exponential(0.81, len(u)) + 0.39 * u ** 2 + 0.43 * u
        points.append(dict(x=u, y=z))
    return dict(a=dict(maps=level, interactions=grids, xlabel='Level A', ylabel='Level B', labels=list('ABCDE'), points=points, titles=names(4, 'Option '), units=['Score', 'Deviation'], tree=names(12, 'Node '), bars=[rng.gamma(2, 0.714, (3, 3, 5)) for j in range(4)], totals=[rng.normal(5.5, 1.39, (5, k, 6)) for k in [7, 4, 6, 3]], groups=names(7, 'G')))


def iso_table(ax,values,vmax,cm):
    """按输入网格双线性插值，用等轴投影画出网格，线与面均为 SVG 路径。"""
    from matplotlib.collections import PolyCollection
    from matplotlib.cm import ScalarMappable
    z=np.asarray(values)
    if z.ndim!=2 or min(z.shape)<2 or vmax<=0:raise ValueError("曲面要求至少两行两列，并给出正的对称色限")
    t=np.linspace(0,1,21)
    m=np.array([np.interp(t,np.linspace(0,1,len(v)),v) for v in z])
    zz=np.array([np.interp(t,np.linspace(0,1,len(v)),v) for v in m.T]).T
    def project(x,y,w):return np.array([.5+.468*(x-y),.23+.227*(x+y)+.27*w])
    schematic(ax)
    a,b=np.meshgrid(t,t)
    u,v=project(a,b,zz/vmax)
    tris=[];fc=[]
    scale=ScalarMappable(colors.Normalize(-vmax,vmax),cm)
    for k in np.linspace(0,1,6):
        for w in [-.41,.02,.43,.86]:
            if k==0:
                for x1,y1 in [([0,1],[1,1]),([1,1],[0,1])]:
                    ax.plot(*project(np.asarray(x1),np.asarray(y1),w),lw=.353,c="#989898")
        for xx,yy in [(1,k),(k,1)]:
            ax.plot(*project(np.full(2,xx),np.full(2,yy),np.array([-.41,.86])),lw=.327,c="#b0b0b0")
    for j in range(19,-1,-1):
        for k in range(19,-1,-1):
            ii=[j,j,j+1,j+1];jj=[k,k+1,k+1,k]
            tris.append(np.c_[u[ii,jj],v[ii,jj]])
            fc.append(scale.to_rgba(np.mean(zz[ii,jj])))
    ax.add_collection(PolyCollection(tris,facecolors=fc,edgecolors="#666666",lw=.233,zorder=3))
    return scale


def replicate_columns(q,rows,tones,groups,fs=6.76,mini=False):
    z=np.asarray(rows)
    if z.ndim!=3 or z.shape[2]<2 or len(groups)!=len(z):raise ValueError("各组以类别、系列、重复观测三维数组输入，每项至少两个观测")
    m,n,count=z.shape
    w=.778/n
    for j in range(n):
        x=np.arange(m)+(j-(n-1)/2)*w
        y=z[:,j,:]
        c=tones[j%len(tones)]
        mu=y.mean(1);se=y.std(1,ddof=1)/np.sqrt(count)
        q.bar(x,mu,width=.84*w,fc=c,yerr=se,error_kw=dict(ecolor=INK,elinewidth=.558,capsize=1.,capthick=.55))
        q.scatter((x[:,None]+np.linspace(-.325,.325,count)*w).ravel(),y.ravel(),s=4.77 if mini else 6.04,c=INK,lw=.341,ec=PAPER,zorder=4)
    q.set_xticks(range(m),groups,fontsize=fs)
    q.set_ylim(top=1.211*z.max())


def draw_compareSurface(ax,d,i):
    schematic(ax)
    titles=d["titles"];cm=colors.LinearSegmentedColormap.from_list("changes",["#1d84bc","#f7f7f7","#e41918"])
    lim=np.max(np.abs(d["interactions"]))
    for j,(v,h) in enumerate(zip(d["maps"],d["interactions"])):
        x=.022+.503*(j%2);y=.886-.164*(j//2)
        q=subpanel(ax,[x,y,.167,.119],6.15,True,2)
        a=q.pcolormesh(v,cmap="Reds",vmin=0,vmax=100,ec=PAPER,lw=.521)
        for (l,k),value in np.ndenumerate(v):
            q.text(k+.5,l+.5,f"{value:.1f}",ha="center",va="center",fontsize=5.91,c=PAPER if value>74 else INK)
        q.set_xticks(np.arange(5)+.5,d["labels"]);q.set_yticks(np.arange(5)+.5,d["labels"])
        q.set_xlabel(d["xlabel"],fontsize=6.76,labelpad=1.)
        q.set_ylabel(d["ylabel"],fontsize=6.76,labelpad=1.)
        q.set_title(titles[j],fontsize=8.43,weight="bold",pad=4.71)
        inset_bar(q,a,[.036,1.019,.903,.029],5.42,ticks=[])
        ob=ax.inset_axes([x+.195,y-.027,.237,.161])
        art=iso_table(ob,h,lim,cm)
        ob.text(.209,.127,d["xlabel"],rotation=-24,ha="center",fontsize=6.53)
        ob.text(.786,.127,d["ylabel"],rotation=24,ha="center",fontsize=6.53)
        inset_bar(ob,art,[.233,.921,.53,.023],5.93,ticks=[-round(lim,1),0,round(lim,1)])
    boxes=[[x,y,.054,.032] for y in [.641,.574,.507,.44] for x in [.025,.117,.207]]
    links=[(k,k+1,INK) for k in range(11) if k%3!=2]+[(k,k+3,"#4584be") for k in range(9)]
    branch_boxes(ax,boxes,links,d["tree"],5.74)
    for j,point in enumerate(d["points"]):
        y=.561-.153*(j//2);x=.294+.16*(j%2)
        q=subpanel(ax,[x,y,.139,.117],6.23,True,3)
        u,v=paired(point)
        q.scatter(u,v,c=np.where(u>1,"#fa2a29",np.where(u<-1,"#2551be","#bbbbbb")),s=1.03,lw=0,alpha=.727)
        q.axhline(1,lw=.489,c=INK,ls="--")
        q.axvline(-1,lw=.492,c=INK,ls="--");q.axvline(1,lw=.492,c=INK,ls="--")
        q.set_title(titles[j],fontsize=6.96,pad=1.22)
        r=subpanel(ax,[x+.35,y,.128,.117],6.11,False,3)
        replicate_columns(r,d["bars"][j],["#3d3d3d","#f2161a","#4484be"],d["labels"][:3],6.36,True)
        r.set_title(titles[j],fontsize=6.67,pad=1.32)
    for k,v in enumerate(d["totals"]):
        l=[.019,.64,.019,.686][k];b=.217-.202*(k//2)
        q=subpanel(ax,[l,b,.54 if k==0 else .351 if k==1 else .591 if k==2 else .306,.136],6.39)
        t=["#797979","#0a0a0a","#fc1e1a","#1e619d","#f49524","#9ddf53","#ffaa6e"]
        replicate_columns(q,v,t,d["labels"],6.43)
        q.set_ylabel(d["units"][k//2],fontsize=7.27)
        q.legend(handles=[patches.Patch(fc=c,label=label) for c,label in zip(t[:len(v[0])],d["groups"])],
                   loc="upper center",bbox_to_anchor=(.5,-.102),fontsize=6.04,ncols=4,handlelength=.71,columnspacing=.669,labelspacing=.201)
    panel_letters(ax,[(-.042,1.04,"A"),(-.041,.694,"B"),(.25,.698,"C"),(.594,.697,"D"),
                    (-.036,.381,"E"),(.576,.38,"F"),(-.038,.178,"G"),(.623,.178,"H")])


def panel_letters(ax,coords,fs=10.16,start=0):
    for j,row in enumerate(coords):
        x,y,*tag=row
        ax.text(x,y,tag[0] if tag else chr((65 if ID.startswith("S") else 97)+j+start),fontsize=fs,weight="bold",va="top")


def branch_boxes(ax,boxes,links,labels,fs=7.64):
    """按矩形边缘与连心线交点收短箭头，避免穿字。"""
    def boundary(i,j):
        x,y,w,h=boxes[i];u,v=boxes[j][:2]
        k=max(abs(u-x)/w,abs(v-y)/h)
        if not k:raise ValueError("流程图节点中心重合")
        return x+(u-x)*.5/k,y+(v-y)*.5/k
    if len(boxes)!=len(labels):raise ValueError("流程节点与标签应一一对应")
    for a,b,c in links:arrow(ax,boundary(a,b),boundary(b,a),c,1.18)
    for (x,y,w,h),lab in zip(boxes,labels):
        ax.add_patch(patches.Rectangle((x-w/2,y-h/2),w,h,fc=PAPER,ec=INK,lw=1.02))
        ax.text(x,y,lab,ha="center",va="center",fontsize=fs)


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


def paired(s):
    x=vector(s['x'],'横坐标')
    y=vector(s['y'],'纵坐标')
    if len(x)!=len(y):
        raise ValueError('横坐标和纵坐标长度不同')
    return x,y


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
    'compareSurface': draw_compareSurface,
}
EXAMPLE = sample_compareSurface
make_example = page_sample
render = page_render


if __name__ == "__main__":
    main()
