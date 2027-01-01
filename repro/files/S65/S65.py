"""S65 · 群体活动的多尺度关联
独立示例 · B 部分接近。使用模拟数据，仅用于看画法。
Reference: https://pmc.ncbi.nlm.nih.gov/articles/PMC7616439/figure/F2/

python S65.py --data data.json --out figures --format svg pdf png
python S65.py --write-example copy.json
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
ID = 'S65'
SEED = 1065
PALETTE = ['#242424', '#f0191b', '#292775', '#9d3690']
SIZE = (8.63, 13.27)
PANELS = [
    ('a', 'activityTiles', (0.065, 0.781, 0.635, 0.169)),
    ('b', 'deltaSwarm', (0.812, 0.788, 0.149, 0.165)),
    ('c', 'rasterEvents', (0.062, 0.565, 0.567, 0.185)),
    ('d', 'coherenceMap', (0.716, 0.594, 0.205, 0.133)),
    ('e', 'matrixNetwork', (0.088, 0.436, 0.337, 0.112)),
    ('f', 'weightGlyph', (0.033, 0.271, 0.431, 0.122)),
    ('g', 'networkPair', (0.508, 0.299, 0.431, 0.222)),
    ('h', 'deltaSwarm', (0.134, 0.063, 0.157, 0.165)),
    ('i', 'deltaSwarm', (0.452, 0.063, 0.157, 0.165)),
    ('j', 'deltaSwarm', (0.765, 0.063, 0.157, 0.165)),
]
MARKS = [[0.014, 0.995], [0.752, 0.995], [0.014, 0.752], [0.671, 0.754], [0.014, 0.552], [0.014, 0.413], [0.488, 0.552], [0.018, 0.249], [0.336, 0.249], [0.65, 0.249]]
DESIGN = {'letter': 13}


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



def sample_coherence(rng):
    n, m = (69, 126)
    x, y = np.meshgrid(*[np.linspace(0, 1, 18)] * 2)
    planes = []
    for g in range(2):
        row = []
        for j in range(6):
            z = sum((rng.uniform(0.36, 1.0) * np.exp(-((x - a) ** 2 + (y - b) ** 2) / 0.014) for a, b in rng.random((3 + g * 2, 2))))
            row.append((z + rng.uniform(0, 0.12, x.shape)).clip(0, 1))
        planes.append(row)
    t = np.linspace(0, 4, m)
    signals = rng.normal(0, 1, (n, m)) + rng.normal(0, 0.6, (n, 1)) * np.cos(14 * t)
    signals[np.arange(n) % 3 == 1] += np.sin(6 * t) * 0.62

    def delta(title, k):
        n = 402
        if title == 'Clustering coefficient':
            v = rng.lognormal(-5.3, 0.73, n)
            w = v * rng.lognormal(k, 0.19, n)
            v, w = (v.clip(1e-06, 1), w.clip(1e-06, 1))
        elif title == 'Geodesic length':
            v = rng.lognormal(3.8, 0.51, n)
            w = v * rng.lognormal(k, 0.13, n)
        else:
            v = rng.normal(0.173, 0.076, n)
            w = v + rng.normal(k, 0.097, n)
        return dict(ylabel=title, log=title in ['Clustering coefficient', 'Geodesic length'], values=[v, w], keys=['X', 'Y'])
    labels = ['Events', 'Per channel', 'Network', 'Sum', 'Coupling']
    return dict(a=dict(fields=planes, groups=['Context X', 'Context Y'], times=['Baseline', 'Sample', 'Test 1', 'Test 2', 'Test 3', 'Test 4']), b=delta('Peak rate', 0.08), c=dict(time=t, threshold=1.86, series=signals, labels=labels), d=dict(signals=signals, unit='Channels'), e=dict(records=signals, threshold=0.115, title='Co-activity graph'), f=dict(edges=[[0, 1, 0.8], [1, 2, -0.6], [2, 3, 0.4], [3, 0, 0.3], [1, 3, 0.1]], names=['i', 'j', 'k', 'q']), g=dict(samples=[signals[:10], signals[12:22] + 0.68 * np.sin(4 * t)], cut=0.14, keys=['Context X', 'Context Y']), h=delta('Clustering coefficient', 0.13), i=delta('Geodesic length', -0.12), j=delta('Group statistic', 0.04))


def draw_activityTiles(ax,d,i):
    schematic(ax)
    cmap=colors.LinearSegmentedColormap.from_list("activity",[color(2),"#2546d5","#41ace8","#56cf8e","#ffff11","#fd2615"])
    for j,row in enumerate(d["fields"]):
        for k,s in enumerate(row):
            z=np.asarray(s,float)
            x,y=np.meshgrid(np.linspace(-1,1,z.shape[1]),np.linspace(-1,1,z.shape[0]))
            a=subpanel(ax,[.046+.153*k,.561-.457*j,.126,.32])
            a.set_axis_off()
            artist=a.pcolormesh(np.ma.masked_where((x**2+y**2)>1.22,z),cmap=cmap,vmin=0,vmax=1,linewidth=0)
            a.text(.95,1.027,"%.2f"%np.max(z),transform=a.transAxes,ha="right",fontsize=6.25)
            if not k:a.text(-.27,.5,d["groups"][j],color=color(j),rotation=90,ha="center",va="center",transform=a.transAxes,fontsize=7.47)
            if not j:ax.text(.111+.153*k,1.003,d["times"][k],ha="center",fontsize=7.54)
    inset_bar(ax,artist,[.965,.446,.018,.273],6.47,"vertical",[0,1])


def draw_deltaSwarm(ax,d,i):
    schematic(ax)
    u,v=[vector(x) for x in d["values"]]
    if len(u)!=len(v):raise ValueError("相同个体须成对输入")
    a=subpanel(ax,[0,.588,1,.412],6.88,ticks=3)
    dot_quartiles(a,[u,v],PALETTE,mean=True)
    if d.get("log"):a.set_yscale("log")
    a.set_xticks([]);a.set_ylabel(d["ylabel"],fontsize=7.71,labelpad=2)
    p=subpanel(ax,[0,0,1,.454],6.88,ticks=3)
    gap=v-u
    if "contrast" in d:dist=vector(d["contrast"])
    else:
        from statistics import NormalDist
        dist=gap.mean()+gap.std()/np.sqrt(len(gap))*np.array([NormalDist().inv_cdf(s) for s in np.linspace(.005,.995,151)])
    x=np.linspace(*tight_limits(dist,.15),80)
    z=density(dist,x)
    p.fill_betweenx(x,1,1+.363*z/max(z),color=color(1),lw=.41)
    p.axhline(0,color=INK,ls="--",lw=.65);p.plot([0,1],[0,dist.mean()],".",c=INK,ms=3.6)
    p.set_xticks([0,1],d["keys"],fontsize=7.5);p.set_xlim(-.41,1.59)
    p.set_ylabel("Mean Δ",fontsize=7.38,labelpad=2)
    p.get_xticklabels()[-1].set_color(color(1))


def draw_rasterEvents(ax,d,i):
    schematic(ax)
    t=vector(d["time"]);a=np.asarray(d["series"],float);on=a>d["threshold"]
    z=subpanel(ax,[.058,.091,.54,.705],6.57,True,ticks=2)
    v,u=np.nonzero(on)
    z.scatter(t[u],len(a)-v,s=2.24,marker="|",lw=.45,c=INK)
    z.set_xlim(min(t),max(t));z.set_ylim(0,len(a)+1);z.set_xticks([])
    z.set_ylabel(d["labels"][1],fontsize=7.59)
    for j,y in enumerate([on.sum(axis=0),a.mean(axis=0)]):
        p=subpanel(ax,[.058,[.017,.843][j],.54,[.069,.111][j]])
        p.set_axis_off()
        if not j:p.fill_between(t,0,y,color=color(3),lw=0)
        p.plot(t,y,c=[color(3),INK][j],lw=.75);p.set_xlim(min(t),max(t))
    ax.text(.059,.801,d["labels"][0],fontsize=7.1)
    ax.text(.061,.139,d["labels"][3],color=color(3),fontsize=7.2)
    for j,(y,z) in enumerate([(.66,.568),(.38,.568),(.231,.077)]):
        c=[color(2),color(1),color(3)][j]
        v=.697+.051*j
        ax.plot([.601,v,v],[y,y,z],c=c,lw=.94)
    for j,y in enumerate([.568,.077]):
        tone=color(2+j)
        arrow(ax,(.691,y),(.86,y),tone,1.2)
        ax.text(.884,y,d["labels"][2+j*2],color=tone,fontsize=7.35,va="center")
    ax.scatter(.684,.568,c=PAPER,ec=INK,lw=.78,s=130,zorder=4)
    ax.text(.684,.568,"Σ",ha="center",va="center",zorder=5)
    ax.text(.688,.734,"Model",ha="center",fontsize=7.1)


def signal_similarity(a):
    a=np.array(a,float)
    if a.ndim!=2 or np.any(np.std(a,axis=1)==0) or not np.isfinite(a).all():raise ValueError("请按行输入非恒定、同长度的通道数据")
    return np.corrcoef(a)


def signed_tiles(ax,s,limit=.34,split=False):
    z=np.ma.array(s,mask=np.eye(len(s),dtype=bool))
    return ax.pcolormesh(z,cmap="bwr",vmin=-limit,vmax=limit,lw=.095 if split else 0,ec=PAPER if split else "none")


def draw_coherenceMap(ax,d,i):
    a=signal_similarity(d["signals"]);n=len(a)
    q=signed_tiles(ax,a);ax.invert_yaxis()
    inset_bar(ax,q,[1.061,0,.061,1],6.55,"vertical",[-.3,0,.3])
    ax.set(xticks=[1,n],yticks=[1,n])
    axis_names(ax,dict(xlabel=d["unit"],ylabel=d["unit"]),7.82)


def signed_web(ax,xy,S,cut,width=.7,alpha=.7,size=7):
    from matplotlib.collections import LineCollection
    xy=np.asarray(xy,float)
    x,y=np.nonzero(np.triu(np.abs(S)>cut,1))
    ax.add_collection(LineCollection(np.stack([xy[x],xy[y]],axis=1),colors=np.where(S[x,y]>0,color(1),color(2)),
            linewidths=width*(.42+np.abs(S[x,y])*2.29),alpha=alpha))
    ax.scatter(*xy.T,s=size,c=INK,lw=0,zorder=3)


def draw_matrixNetwork(ax,d,i):
    schematic(ax)
    s=signal_similarity(d["records"]);t=np.arange(len(s))*2*np.pi/len(s)
    signed_web(ax,np.c_[.5+.464*np.cos(t),.45+.395*np.sin(t)],s,d['threshold'],.36,.42)
    ax.text(.5,.942,d["title"],fontsize=8,ha="center")


def draw_weightGlyph(ax,d,i):
    schematic(ax)
    pos=np.array([[.25,.925],[.044,.467],[.209,.047],[.367,.413]])
    a=np.zeros((4,4))
    for r,b,w in d["edges"]:a[r,b]=a[b,r]=w
    signed_web(ax,pos,a,0,.86,.89,19)
    for x,y,w in d["edges"]:
        px,py=(pos[x]+pos[y])/2
        ax.text(px,py,"%.1f"%w,color=color(1 if w>0 else 2),ha="center",va="center",fontsize=7.36,bbox=dict(facecolor=PAPER,edgecolor="none",pad=.22))
    for (x,y),name in zip(pos,d["names"]):ax.text(x-.035,y+.014,name,fontsize=8.81,style="italic")
    ax.text(.474,.865,"Edge weights",fontsize=8.62)
    ax.text(.474,.675,r"$w_{ij} = w_{ji}$",fontsize=8.92)
    ax.text(.474,.423,"Incident strength",fontsize=8.62)
    ax.text(.474,.189,r"$s_i = \sum_j |w_{ij}|$"+" = %.2f"%abs(a[0]).sum(),fontsize=8.69)


def draw_networkPair(ax,d,i):
    schematic(ax)
    for j,r in enumerate(d["samples"]):
        s=signal_similarity(r);n=len(s);b=(abs(s)>d["cut"]).astype(float)
        np.fill_diagonal(b,0)
        k=b.sum(1)
        score=np.diag(b @ b @ b)/np.maximum(1,k*(k-1))
        a=subpanel(ax,[.043+.516*j,.428,.334,.423],6.81,True)
        p=signed_tiles(a,s,.52,True);a.invert_yaxis()
        a.set(xticks=[1,n],yticks=[1,n])
        a.set_title("Clustering\nmean = %.2f"%score.mean(),pad=3,fontsize=7.8)
        t=np.arange(n)*2*np.pi/n
        q=ax.inset_axes([.043+.516*j,.016,.334,.317]);schematic(q)
        signed_web(q,np.c_[.5+.472*np.cos(t),.5+.456*np.sin(t)],s,d['cut'],.91,.81,9.3)
        ax.text(.21+.516*j,-.063,d["keys"][j],color=color(j),ha="center",fontsize=7.67)
    inset_bar(ax,p,[.937,.428,.024,.423],6.48,"vertical",[-.5,0,.5])


def dot_quartiles(ax,items,styles,labels=None,edge=.857,show=True,fs=7.4,mean=False,spread=.21):
    """每个列表画一列原始点。横向用固定低差异偏移，数据变化时点序不动。"""
    for j,raw in enumerate(items):
        y=vector(raw);tone=styles[j%len(styles)]
        if show:
            dx=(np.mod(np.arange(len(y))*.61803398875,1)-.5)*spread*2
            ax.scatter(j+dx,y,c=tone,s=3.42 if len(y)>80 else 7.17,lw=0,alpha=.68,zorder=1)
        if mean:
            m=y.mean();se=np.std(y,ddof=1)/np.sqrt(len(y)) if len(y)>1 else 0.
            ax.errorbar(j,m,yerr=se,fmt="_",color=INK,ms=12.3,capsize=3.05,elinewidth=.89,mew=1.12,zorder=4)
        else:
            line=dict(color=tone,lw=edge)
            ax.boxplot([y],positions=[j],widths=.646,whis=1.5,showfliers=not show,manage_ticks=False,patch_artist=True,
                boxprops=dict(fc=colors.to_rgba(tone,.17 if show else .0),ec=tone,lw=edge),medianprops=line,capprops=line,whiskerprops=line,
                flierprops=dict(marker="o",markerfacecolor="none",markersize=2.19,markeredgewidth=.567,markeredgecolor=tone))
    ax.set_xlim(-.566,len(items)-.434)
    ax.set_xticks(range(len(items)),labels or [str(k+1) for k in range(len(items))],fontsize=fs)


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


def axis_names(ax,d,fs=8.3):
    if d.get('xlabel'):ax.set_xlabel(d['xlabel'],fontsize=fs,labelpad=2.7)
    if d.get('ylabel'):ax.set_ylabel(d['ylabel'],fontsize=fs,labelpad=2.7)
    if d.get('title'):ax.set_title(d['title'],fontsize=d.get('title_size',fs),pad=d.get('pad',4),weight=d.get('weight','normal'))
    if 'xlim' in d:ax.set_xlim(*d['xlim'])
    if 'ylim' in d:ax.set_ylim(*d['ylim'])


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
    'activityTiles': draw_activityTiles,
    'coherenceMap': draw_coherenceMap,
    'deltaSwarm': draw_deltaSwarm,
    'matrixNetwork': draw_matrixNetwork,
    'networkPair': draw_networkPair,
    'rasterEvents': draw_rasterEvents,
    'weightGlyph': draw_weightGlyph,
}
EXAMPLE = sample_coherence
make_example = page_sample
render = page_render


if __name__ == "__main__":
    main()
