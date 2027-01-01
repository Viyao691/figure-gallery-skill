"""N255 · 减排成本的分布与边际排序
独立示例 · B 部分接近。使用模拟数据，仅用于看画法。
Reference: https://www.nature.com/articles/s41586-023-06180-8/figures/2

python N255.py --data data.json --out figures --format svg pdf png
python N255.py --write-example copy.json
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
ID = 'N255'
SEED = 255
PALETTE = ['#a9f4ff', '#d1ebb1', '#ffe39a', '#fd928b']
SIZE = (11.87, 8.73)
PANELS = [
    ('a', 'testCosts', (0.07, 0.099, 0.887, 0.854)),
]
MARKS = [[]]
DESIGN = {'font': 7.11}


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



def radial_frame(ax,x=1.45,y=None):
    ax.set_aspect("equal")
    ax.set_xlim(-x,x);ax.set_ylim(-(y or x),y or x);ax.set_axis_off()


def sample_testCosts(rng):
    x = np.linspace(0.01, 13.38, 125)
    costs = [(16 + 1.73 * x + 21 / (14.8 - x) - 1.25 / x) * (1 + 0.23 * (k - 3)) + np.maximum(x - 2.13 - k * 1.92, 0) ** 2 * 146 for k in range(7)]
    policies = ['Base', 'Case A', 'Case B', 'Case C', 'Case D', 'Case E', 'Optimum']
    layers = rng.gamma(1.7, 0.96, (8, 4)) * np.tile([0.41, 1.45, 0.736, 1.086], (8, 1))
    trial = []
    mark = []
    for j, dev in enumerate([39, 31, 24, 17, 13, 10, 7]):
        centre = [212, 135, 85, 58, 33, 21, 8][j]
        trial.append(rng.normal(centre, dev, 238))
        mark.append(rng.normal(centre, 0.74 * dev, 7))
    return dict(a=dict(x=x, policies=policies, costs=costs, layers=layers, reference='Current', bins=['< 0', '0–25', '25–50', '50–100'], samples=trial, points=mark, other=rng.normal(9, 6, (7, 71)), contributions=rng.gamma(1.7, 0.49, (7, 8)) * [6, 2, 2, 1, 1, 1, 0.86, 1], income=rng.uniform(3, 16, 7), tags=['Module', 'Line', 'Land', 'Storage', 'O&M', 'Converter', 'Battery', 'Transport', 'Income'], xlabel='Abated output', ylabel='Unit cost', ylabel2='Cost spread'))


def value_rings(ax,values,revenue,labels,keys):
    """各同心环的扇角使用相同单位。收入从同一竖直基准向相反方向累计。"""
    v=np.asarray(values);inc=vector(revenue)
    if v.shape!=(len(inc),len(keys)-1) or v.min()<0 or inc.min()<0:raise ValueError("各项支出及收入应按情景一一对应，输入均为非负量")
    scale=350./max(1e-10,(v.sum(1)+inc).max())
    radial_frame(ax,1.065)
    tones=["#ff8f8f","#ffe69a","#c8e4a0","#ffbdbf","#ffd3ac","#e0d3fd","#a5d6fe","#d4fffa","#cccccc"]
    for j,(row,s) in enumerate(zip(v,inc)):
        r=1-j*.91/len(v);w=.875/len(v)
        edge=90
        for k,cost in enumerate(row):
            angle=cost*scale
            ax.add_patch(patches.Wedge((0,0),r,edge-angle,edge,width=w,fc=tones[k],ec=PAPER,lw=.75))
            edge-=angle
        ax.add_patch(patches.Wedge((0,0),r,90,90+s*scale,width=w,fc=tones[-1],ec=PAPER,lw=.689))
        ax.text(.021,r-w*.476,labels[j],fontsize=5.41,va="center",ha="left")
    ax.plot([0,0],[0,1],lw=.942,c=INK)
    ax.legend(handles=[patches.Patch(fc=t,label=s) for t,s in zip(tones,keys)],ncols=3,loc="upper center",
              bbox_to_anchor=(.506,1e-3),columnspacing=.584,handlelength=.784,handletextpad=.334,labelspacing=.366,fontsize=5.81)


def draw_testCosts(ax,d,i):
    schematic(ax)
    x=vector(d["x"]);keys=d["policies"]
    a=subpanel(ax,[.008,.559,.277,.436],7.29)
    tints=["#2731fe","#55a2ff","#a6e0ff","#cddeaa","#f9e144","#fc8e3d","#fc1619"]
    for j,(series,label) in enumerate(zip(d["costs"],keys,strict=True)):
        a.step(x,series,c=tints[j],lw=1.82 if j==6 else .781,label=label,where="post")
    a.set_xlim(x[0],x[-1]);a.set_ylim(-80,269)
    a.axhline(0,c="#787878",lw=.792,ls="--")
    a.legend(loc="upper right",fontsize=6.4,labelspacing=.356)
    a.set_xlabel(d["xlabel"],fontsize=7.35);a.set_ylabel(d["ylabel"],fontsize=8.18)
    b=subpanel(ax,[.375,.559,.649,.436],7.22)
    v=np.asarray(d["layers"])
    top=np.max(v.sum(1))
    for j,row in enumerate(v):
        step=np.cumsum(row)
        for k,z in enumerate(row):
            x0=j-.32+.208*k;y0=step[k]-z
            b.bar(x0,z,width=.2,bottom=y0,color=color(k),ec="#656565",lw=.473,label=d["bins"][k] if j==0 else None)
            b.text(x0,step[k]+.02*top,f"{step[k]:.1f}",fontsize=5.93,ha="center",va="bottom")
            if k:b.plot([x0-.203,x0+.1],[y0,y0],lw=.484,color=INK)
    b.set_xticks(np.arange(len(v)),keys+[d["reference"]],fontsize=6.92);b.set_ylim(0,top*1.26)
    b.set_ylabel("Cumulative change",fontsize=8.17);b.set_xlabel("Sensitivity tests",fontsize=7.84)
    b.legend(ncols=4,loc="upper center",fontsize=6.61)
    for j,total in enumerate(v.sum(1)):
        b.text(j,top*1.096,f"Δ {total-v[0].sum():+.1f}",fontsize=6.46,ha="center")
        b.plot([j-.38,j+.38],[top*1.068]*2,color="#667b8d",lw=.637)
    q=subpanel(ax,[.008,.012,.645,.408],7.39)
    lim=max(np.max(d["samples"]),np.max(d["other"]))
    for j,data in enumerate(d["samples"]):
        for s,tint,spread in [(data,blend("#6e6efb","#ffffce",j*.166),.417),(d["other"][j],"#d7dbeb",.299)]:
            y=vector(s)
            height=np.linspace(min(y)-.11*np.std(y),max(y)+.11*np.std(y),110)
            breadth=density(y,height)
            w=breadth/max(breadth)*spread
            q.fill_betweenx(height,j-w,j+w,fc=tint,ec="#454545",lw=.526,alpha=.884)
            q.plot([j-.11,j+.11],[np.median(y)]*2,c=INK,lw=.816)
        pts=d["points"][j]
        q.scatter(j+np.linspace(-.191,.191,len(pts)),pts,fc=tints,ec=INK,lw=.49,s=16.6,marker="d",zorder=4)
    for j,vals in enumerate(d["samples"]):
        q.text(j,np.quantile(vals,.975)+lim*.058,f"{np.median(vals):.1f}",ha="center",fontsize=6.37)
    q.axhline(np.mean(d["other"]),c="#d0596b",lw=.748,ls=(0,(4,3)))
    q.set_ylim(bottom=min(np.min(d["samples"]),np.min(d["other"]))-.076*lim,top=1.08*lim)
    q.set_xticks(range(len(keys)),keys);q.set_ylabel(d["ylabel2"],fontsize=8.26)
    q.set_xlabel("Sensitivity tests",fontsize=7.83)
    q.legend(handles=[Line2D([],[],lw=0,c=c,marker="d",ms=4.46,label=k) for c,k in zip(tints,keys)],loc="upper right",
            ncols=2,fontsize=6.44,labelspacing=.366,columnspacing=.774)
    r=ax.inset_axes([.671,.019,.353,.421]);value_rings(r,d["contributions"],d["income"],keys,d["tags"])
    r.set_title("Expenditure and income",fontsize=8.37,pad=.68)
    for key,l,y in zip("abcd",[-.055,.302,-.055,.655],[1.,1.,.452,.452]):ax.text(l,y,key,fontsize=10.25,weight="bold")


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


def subpanel(ax,box,fs=6.8,frame=False,ticks=4):
    a=ax.inset_axes(box)
    if not frame:a.spines[["top","right"]].set_visible(False)
    a.xaxis.set_major_locator(MaxNLocator(ticks))
    a.yaxis.set_major_locator(MaxNLocator(ticks))
    a.tick_params(length=1.95,width=.55,pad=1.53,labelsize=fs)
    a.spines[:].set_linewidth(.621)
    return a


DRAW = {
    'testCosts': draw_testCosts,
}
EXAMPLE = sample_testCosts
make_example = page_sample
render = page_render


if __name__ == "__main__":
    main()
