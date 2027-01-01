"""N179 · 参数扫描阵列与性能轨迹
独立示例 · B 部分接近。使用模拟数据，仅用于看画法。
Reference: https://www.nature.com/articles/s41586-025-09490-1/figures/2

python N179.py --data data.json --out figures --format svg pdf png
python N179.py --write-example copy.json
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
ID = 'N179'
SEED = 179
PALETTE = ['#1570b2', '#ec6504', '#58af0f', '#df0b26', '#a25fd7']
SIZE = (10.39, 12.798)
PANELS = [
    ('a', 'routeSteps', (0.023, 0.688, 0.435, 0.29)),
    ('b', 'routeSteps', (0.519, 0.688, 0.435, 0.29)),
    ('c', 'yieldScatter', (0.038, 0.384, 0.361, 0.285)),
    ('d', 'yieldScatter', (0.526, 0.384, 0.361, 0.285)),
    ('e', 'sweepLines', (0.089, 0.076, 0.346, 0.255)),
    ('f', 'sweepLines', (0.575, 0.076, 0.346, 0.255)),
]
MARKS = [[0.008, 0.996], [0.504, 0.996], [0.008, 0.676], [0.504, 0.676], [0.008, 0.353], [0.504, 0.353]]
DESIGN = {'proj': {'yieldScatter': '3d'}, 'font': 8.48, 'letter': 12}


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



def grid3(ax,labels,angle,ratio,zoom=1.07,fs=7.43,pad=1.24):
    ax.view_init(elev=angle[0],azim=angle[1])
    ax.set_box_aspect(ratio,zoom=zoom)
    for j,(t,name) in enumerate(zip((ax.xaxis,ax.yaxis,ax.zaxis),labels)):
        t.set_major_locator(MaxNLocator(4 if j<2 else 3));t.set_label_text(name,fontsize=fs+.61);t.labelpad=pad
        t.set_tick_params(labelsize=fs,pad=-1.63,length=2.1)
        t.pane.set_facecolor("#f6f6f6")
        t._axinfo["grid"].update(color="#c6c6c6",linewidth=.51)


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


def axis_poly(ax,x,y,r,n=6,turn=0):
    t=np.linspace(0,2*np.pi,n,endpoint=False)+np.deg2rad(turn)
    return np.c_[x+r*np.cos(t),y+r*np.sin(t)]


def route_symbol(ax,x,y,r,variant,c=INK,label="",fs=8,arms=3):
    """多边形图标，边与端点可单独编辑。"""
    k=5+int(variant)%2
    v=axis_poly(ax,x,y,r,k,90 if k==5 else 30)
    wire(ax,[*v,v[0]],c,.981,0)
    for a in range(1,k,2):
        line=.812*v[[a,(a+1)%k]]+.188*np.array([x,y])
        wire(ax,line,c,.716,0)
    for a in range(min(arms,k)):
        start=v[int((a*k/arms)+variant)%k]
        q=start-[x,y];u=start+.661*q
        wire(ax,[start,u,u+.497*q[::-1]*[1,-1]],c,1.014,0)
    if label:sheet_note(ax,x,y-2.11*r,label,fs,c,True)


def sample_sweepScheme(rng):
    doc = {}
    for j in range(2):
        labels = ['A', 'B', 'C', 'D']
        doc['ab'[j]] = dict(nodes=labels, states=[0, 1, 2, 3], flow=['Stage 1', 'Gate', 'Switch', 'Stage 2'], return_path=[True, True, True, j == 1])
        x = np.linspace(0, 10 if j == 0 else 300, 9)
        y = np.linspace(1, 12 + 26 * j, 5)
        z = np.linspace(16, 36 + 34 * j, 5)
        u, v, w = np.meshgrid(x, y, z, indexing='ij')
        score = (0.13 + 0.862 * (1 - np.exp(-u / (x.max() * 0.278)))) * (0.49 + 0.51 * (w - z.min()) / np.ptp(z)) - 0.092 * (v / y.max())
        doc['cd'[j]] = dict(x=x, y=y, z=z, score=score, axes=['Input A', 'Level B', 'Temperature (°C)'], bar='Score')
        xx = np.linspace(0, x.max(), 31)
        series = []
        for k, level in enumerate(y):
            expected = (1 - np.exp(-xx / (x.max() * (0.036 + 0.094 * k)))) * (0.756 + 0.17 * j - 0.041 * j * k)
            series.append(dict(x=xx, fit=expected, y=expected + rng.normal(0, 0.027, xx.size), name=f'{level:g}'))
        doc['ef'[j]] = dict(series=series, xlabel='Input A', ylabel='Fraction of output', legend='Level B')
    return doc


def draw_routeSteps(ax,d,i):
    drawing_board(ax,310,241)
    for j,(x,y) in enumerate([(61,182),(243,182),(61,46),(243,46)]):
        q=d["states"][j]
        route_symbol(ax,x,y,19.26,q,arms=1,fs=7.81)
        for sign in [-1,1]:route_symbol(ax,x+sign*32.8,y-4.5,19.75,sign*2,arms=0)
        sheet_note(ax,x,y-33,d["nodes"][j],10.32,b=True)
        sheet_note(ax,x+22,y+33,("R" if j==0 else "Q")+str(q),9.45,"#d22b31" if j>1 else INK)
    for k,(p,q) in enumerate([((115,180),(186,180)),((60,139),(60,82)),((242,139),(242,82)),((186,46),(115,46))]):
        t=np.array([0,2.24]) if p[1]==q[1] else np.array([2.24,0])
        wire(ax,[p+t,q+t],INK,1.088,8.13)
        if d["return_path"][k]:wire(ax,[q-t,p-t],INK,.923,7.61)
        sheet_note(ax,*((np.array(p)+q)*.5+t*(7 if k in (0,3) else 10.21)),d["flow"][k],8.37,"#8f2133")


def draw_yieldScatter(ax,d,i):
    t=[vector(d[k],minimum=2) for k in "xyz"];s=np.asarray(d["score"],float)
    if s.shape!=tuple(map(len,t)):raise ValueError("得分数组按 X、Y、Z 顺序排列")
    u,v,w=np.meshgrid(*t,indexing="ij");lo,hi=d.get("range",[0,1])
    if lo>=hi:raise ValueError("需要递增的色标范围")
    grid3(ax,d["axes"],(14,-72 if i==2 else -63),[1,1,1.19],1.053,6.92,-1.9)
    q=np.clip((s-lo)/(hi-lo),0,1)
    graph=ax.scatter(u,v,w,c=s,s=6.23+112*q**1.55,cmap="turbo",vmin=lo,vmax=hi,
                     edgecolors="#47300766",linewidth=.294,depthshade=False)
    for j in [1,-2]:
        ax.plot_surface(u[:,:,j],v[:,:,j],w[:,:,j],facecolors=graph.cmap(graph.norm(s[:,:,j])),
                        alpha=.131,shade=False,linewidth=0)
    cb=inset_bar(ax,graph,[1.078,.48,.029,.476],7.17,"vertical",ticks=np.linspace(lo,hi,6))
    cb.ax.set_title(d["bar"],fontsize=8.03,pad=4)


def draw_sweepLines(ax,d,i):
    from matplotlib.ticker import PercentFormatter
    for j,s in enumerate(d["series"]):
        x,y=paired(s);fit=vector(s["fit"])
        ax.plot(x,fit,c=color(j),lw=1.07,label=s["name"])
        ax.scatter(x,y,c=color(j),s=12.416,ec=PAPER,lw=.429)
    axis_names(ax,d,9.42)
    ax.yaxis.set_major_formatter(PercentFormatter(1,0))
    ax.legend(fontsize=7.617,title=d["legend"],title_fontsize=8.13,loc="lower right",labelspacing=.315)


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
    'routeSteps': draw_routeSteps,
    'sweepLines': draw_sweepLines,
    'yieldScatter': draw_yieldScatter,
}
EXAMPLE = sample_sweepScheme
make_example = page_sample
render = page_render


if __name__ == "__main__":
    main()
