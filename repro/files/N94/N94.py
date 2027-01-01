"""N94 · 锂矿到电池正极的多阶段桑基图
独立示例 · A 风格接近。使用模拟数据，仅用于看画法。
Reference: https://www.nature.com/articles/s41467-024-46418-1/figures/2

python N94.py --data data.json --out figures --format svg pdf png
python N94.py --write-example copy.json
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
ID = 'N94'
SEED = 94
PALETTE = ['#e70096', '#df1715', '#138013', '#f5be33', '#4862c6', '#c2c2c2', '#992d62', '#34bbb5']
SIZE = (10.41, 4.67)
PANELS = [
    ('a', 'ribbons', (0.021, 0.182, 0.939, 0.536)),
]
MARKS = [[]]
DESIGN = {'font': 8.75}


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



def sample_flowTable(rng):
    if ID == 'N29':
        headers = ['Origin', 'Mediator', 'Receiver', 'Destination']
        n = [6, 1, 7, 6]
        nt = 64
    elif ID == 'N94':
        headers = ['Extraction', 'Trade', 'Refining', 'Shipment', 'Processing', 'Output']
        n = [5, 6, 4, 5, 6, 7]
        nt = 32
    elif ID == 'N108':
        headers = ['Feedstock', 'Production', 'Assembly', 'Consumption', 'Management', 'End use']
        n = [1, 7, 6, 1, 8, 7]
        nt = 56
    else:
        headers = ['Pressure', 'Primary effect', 'Action', 'Outcome']
        n = [7, 10, 4, 11]
        nt = 87
    labels = [[f"{'Unit'} {chr(65 + j)}{k + 1}" for k in range(v)] for j, v in enumerate(n)]
    p = []
    for j, v in enumerate(n):
        if ID == 'N94':
            a = np.linspace(0, 1, nt) ** 1.45
            y = (np.minimum((a * v).astype(int), v - 1) + rng.choice([0, -1, 1], nt, p=[0.79, 0.1, 0.11])) % v
        else:
            y = rng.choice(v, nt, p=(lambda w: w / w.sum())(np.arange(1, v + 1, dtype=float) ** (-0.61 if ID != 'N29' else -0.14)))
        y[:v] = rng.permutation(v)
        p.append(y)
    data = dict(headers=headers, names=labels, paths=np.array(p).T, amount=rng.uniform(0.94, 1.15, nt) if ID == 'N29' else rng.gamma(2, 1.1, nt))
    if ID == 'N29':
        data.update(score=rng.uniform(0.35, 2, nt), legend='Score', title='Interaction pathways\nLayered groups')
    if ID == 'N94':
        data.update(stages=['Materials', 'Intermediate', 'Production'])
    if ID == 'N108':
        data.update(loop='Returned material', closed=[6])
    return dict(a=data)


def cubic_flow(ax,a,b,c,d,r,tint,alpha,lw=0,edge="none",bow=.47):
    """上下边界同宽，宽度单位与节点高度一致。"""
    s=(c-a)*bow
    path=Shape([(a,b),(a+s,b),(c-s,d),(c,d),(c,d+r),(c-s,d+r),(a+s,b+r),(a,b+r),(a,b)],
               [1,4,4,4,2,4,4,4,79])
    ax.add_patch(patches.PathPatch(path,fc=tint,alpha=alpha,lw=lw,ec=edge))


def draw_ribbons(ax,d,i):
    from matplotlib.cm import ScalarMappable
    schematic(ax)
    mass=vector(d["amount"]);paths=np.array(d["paths"])
    names=d["names"];N=len(names);weights=[len(v) for v in names]
    if paths.shape!=(len(mass),N) or len(d["headers"])!=N or min(mass)<0 or sum(mass)<=0 or paths.dtype.kind not in "iu" or np.any(paths<0) or np.any(paths>=weights):
        raise ValueError("请为每条路径提供非负流量和每一层的节点序号")
    fg=DESIGN.get("font",7.6)
    edges=np.linspace(.012,.992,N)
    if ID=="S36":edges=np.array([.075,.383,.59,.825])
    if ID=="N29":
        edges=np.array([.058,.38,.68,.936])
        vals=vector(d["score"])
        if len(vals)!=len(mass):raise ValueError("评分数量不对")
        scale=ScalarMappable(colors.Normalize(*tight_limits(vals,0)),colors.LinearSegmentedColormap.from_list("score",PALETTE))
    if ID=="N108":edges=np.array([.012,.2,.344,.502,.728,.958])
    thick=.014 if ID=="N29" else .027 if ID=="N94" else .018
    total=.916 if ID=="N29" else .653 if ID=="N94" else .536 if ID=="N108" else .626
    h=mass*total/mass.sum()
    boxes=[];floor=[]
    for j,n in enumerate(weights):
        lev=np.bincount(paths[:,j],weights=h,minlength=n)
        pad=(1-total)/(n-1) if n>1 else 0
        low=1.-np.cumsum(lev)-np.arange(n)*pad if n>1 else np.array([.5-total/2])
        boxes.append(lev);floor.append(low)
    for j in range(N-1):
        y0=floor[j].copy();y1=floor[j+1].copy()
        for k in np.lexsort((-paths[:,j+1],-paths[:,j])):
            s,t=paths[k,j:j+2]
            if ID=="N29":c=scale.to_rgba(vals[k])
            elif ID=="N94":c=color(s)
            elif ID=="N108":c=color(paths[k,1])
            else:c="#b6c5d8" if j<2 else color(t//2)
            cubic_flow(ax,edges[j]+thick/2,y0[s],edges[j+1]-thick/2,y1[t],h[k],c,.7 if ID=="N29" else .55,
                       .34 if ID=="N29" else 0,"#4e4759" if ID=="N29" else "none")
            y0[s]+=h[k];y1[t]+=h[k]
    for j,x in enumerate(edges):
        if ID!="N29":
            ax.text(x,1.09,d["headers"][j],fontsize=fg+1.15,ha="center",va="bottom",weight="bold",color="#18446d" if ID=="N108" else INK)
        for k,(s,v) in enumerate(zip(floor[j],boxes[j])):
            c=("#edeef1" if ID=="N29" else color(k) if ID=="N94" else "#275382" if ID=="N108" else "#6c849f" if j<N-1 else color(k//2))
            ax.add_patch(patches.Rectangle((x-thick*.5,s),thick,v,ec=INK if ID=="N29" else PAPER,lw=.56,fc=c,zorder=2))
            sign=1 if j==N-1 and ID=='S36' or ID=='N94' and j<N-1 else -1 if ID=='N94' or j==0 and ID=='S36' else 0
            tag=dict(fc="white",ec=INK,pad=.52,lw=.44) if ID=="N29" else dict(fc="white",alpha=.78,ec="none",pad=.32)
            ax.text(x+.021*sign,s+v*.5,names[j][k]+(f"   {v/total*mass.sum():.1f}" if ID=="N108" and 0<j<N-1 else ""),ha=["center","left","right"][sign],va="center",fontsize=fg,
                    bbox=tag,zorder=4)
    if ID=="N29":
        ax.text(.5,1.18,d["title"],ha="center",va="top",fontsize=11.2)
        cb=inset_bar(ax,scale,[.241,-.137,.523,.043],fg)
        cb.ax.xaxis.set_ticks_position("top")
        cb.ax.text(-.078,.54,d["legend"],transform=cb.ax.transAxes,ha="right",va="center",fontsize=fg)
    if ID=="N94":
        for k,title in enumerate(d["stages"]):
            x=edges[2*k]*.5+edges[2*k+1]*.5
            ax.text(x,1.361,title,ha="center",fontsize=10)
            if k:ax.plot([x-.194,x-.194],[-.078,1.43],c=INK,lw=.83,clip_on=False)
            arrow(ax,(x-.123,-.145),(x+.115,-.145),lw=.94,clip_on=False)
        ax.add_patch(patches.Rectangle((-.01,-.095),1.04,1.54,lw=.69,fc='none',ec=INK,clip_on=False))
    if ID=="N108":
        if d["closed"]!=[weights[-1]-1]:raise ValueError("本图下方回路需把回收流量放到最后一行")
        take=np.isin(paths[:,-1],d["closed"])
        width=np.sum(h[take])
        if width:
            cy=-.308
            pts=ax.get_position().height*ax.figure.get_figheight()*72*width
            yy=.018
            ax.plot([edges[-1],edges[-1],edges[1],edges[1]],[yy,cy,cy,.015],color="#accfda",lw=pts,
                    clip_on=False,solid_joinstyle="round",zorder=.5)
            ax.annotate("",xy=(.451,cy),xytext=(.649,cy),arrowprops=dict(arrowstyle="->",lw=.88,color=INK),annotation_clip=False)
            ax.text(.55,cy+.103+width*.5,f"{d['loop']}   {mass[take].sum():.2f}",ha="center",fontsize=fg,weight="bold",color="#155075")
    if ID=="S36":
        for k,y in enumerate(floor[-1]+boxes[-1]*.5):
            ax.scatter(.955,y,marker=["s","o","D"][k%3],fc=color(k//2),ec=INK,s=17,lw=.57)
        for j,x in enumerate(edges):ax.plot([x-.066,x+.063],[1.059,1.059],c=INK,lw=.61,clip_on=False)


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


DRAW = {
    'ribbons': draw_ribbons,
}
EXAMPLE = sample_flowTable
make_example = page_sample
render = page_render


if __name__ == "__main__":
    main()
