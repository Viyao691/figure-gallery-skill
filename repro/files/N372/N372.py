"""N372 · 影像分级与百分比堆叠柱
独立示例 · B 部分接近。使用模拟数据，仅用于看画法。
Reference: https://www.nature.com/articles/s43587-026-01238-4/figures/5

python N372.py --data data.json --out figures --format svg pdf png
python N372.py --write-example copy.json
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
ID = 'N372'
SEED = 372
PALETTE = ['#D00554', '#37BDB7', '#6094EF', '#7F7F7F']
SIZE = (15.47, 11.349)
PANELS = [
    ('a', 'denseTop', (0.009, 0.68, 0.983, 0.308)),
    ('b', 'denseMiddle', (0.008, 0.349, 0.983, 0.316)),
    ('c', 'denseLower', (0.008, 0.033, 0.981, 0.301)),
]
MARKS = [[], [], []]
DESIGN = {}


def blend(a, b=PAPER, t=.5):
    return (1 - t) * np.array(colors.to_rgb(a)) + t * np.array(colors.to_rgb(b))


def names(n, stem=""):
    return [stem + (chr(65 + i) if i < 26 else str(i + 1)) for i in range(n)]


def small(ax):
    return ax.get_position().width * ax.figure.get_figwidth() < 2.35


def legend(ax, columns=2):
    if small(ax):
        return
    handles, labels = ax.get_legend_handles_labels()
    if handles and len(handles) <= 6:
        ax.legend(loc="best", ncol=columns, fontsize=5.8, handlelength=1.3,
                  borderaxespad=.3, labelspacing=.3, columnspacing=.8, handletextpad=.45)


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


def synthetic_categories(rng,centers,spread=1.8,n=9,groups=None,ylabel="Score",tones=None,view="mean"):
    """每列一组原始样本，误差条默认为均值标准误。"""
    return dict(names=groups or names(len(centers)),samples=[rng.normal(mu,spread,n) for mu in centers],
               ylabel=ylabel,tones=tones or ["#9ba7af","#c94355"],view=view,error="sem")


def individual_values(ax,d,fs=7.32):
    """以同一批样本生成中心值、误差和点。配对按行对应；没有配对关系时不要连线。"""
    seq=[vector(v,"逐组观测",2) for v in d["samples"]];n=len(seq)
    if len(d["names"])!=n or not n:raise ValueError("需逐组提供名称和观测")
    if "range" in d:
        lo,hi=d["range"]
        if any(a.min()<lo or a.max()>hi for a in seq):raise ValueError("观测超出声明范围，请核对单位和数据")
    if d.get("paired") and len(set(map(len,seq)))!=1:raise ValueError("配对要求同序、等长的观测")
    tones=d["tones"];view=d.get("view","mean");err=d.get("error","sem")
    if err not in ("sem","sd","none"):raise ValueError("误差条请选 sem、sd 或 none")
    if view not in ("mean","box","points","line","violin"):raise ValueError("未知组图形式")
    t=np.arange(n)
    if d.get("paired"):
        ax.plot(t,np.array(seq),lw=.614,alpha=.638,c="#6b6c72",zorder=2.11)
    for j,v in enumerate(seq):
        tone=tones[j%len(tones)]
        mean=np.mean(v);sd=np.std(v,ddof=1)
        e=(sd/np.sqrt(len(v)) if err=="sem" else sd) if err!="none" else 0
        if view=="box":
            ax.boxplot(v,positions=[j],widths=.54,showfliers=False,patch_artist=True,manage_ticks=False,
                       boxprops=dict(facecolor=blend(tone,PAPER,.635),edgecolor=INK,linewidth=.676),
                       medianprops=dict(c=INK,lw=.899),whiskerprops=dict(lw=.763),capprops=dict(lw=.714))
        if view=="violin" and np.ptp(v)>1e-11:
            h=ax.violinplot([v],[j],widths=.767,showextrema=False)
            h["bodies"][0].set(fc=blend(tone,PAPER,.362),ec=INK,lw=.671,alpha=.696)
        if view=="mean":
            ax.bar(j,mean,.58,fc=blend(tone,PAPER,d.get("fade",.341)),ec=INK,lw=.721,zorder=1.632)
        if view!="box":
            ax.errorbar(j,mean,yerr=e if e else None,fmt="_",ms=fs*1.67,elinewidth=.719,c=INK,lw=.761,mew=.772,capsize=1.961,zorder=3.912)
        if d.get("points",True):
            sizes=d.get("size",max(2.616,fs**2*.164/(1+len(v)/73)))
            offset=(((np.arange(len(v))*.61803399+.57)%1)-.5)*(.127 if d.get("paired") else .369)
            if len(v)<24:
                ax.scatter(j+offset,v,fc=tone if d.get("solid") else PAPER,ec=INK if not d.get("solid") else tone,
                           lw=.529,s=sizes*1.299,marker="os^D"[j%4],zorder=3.267)
            else:
                ax.scatter(j+offset,v,c=tone,lw=0,s=sizes,zorder=3.267,alpha=.784)
    if view=="line":ax.plot(t,[np.mean(v) for v in seq],c=tones[0],lw=.987,zorder=2.236)
    if d.get("zero") or min(min(s) for s in seq)<0<max(max(s) for s in seq):
        ax.axhline(0,c=INK,lw=.477,zorder=1.78)
    rotation=d.get("rotation",0)
    ax.set_xticks(t,d["names"],rotation=rotation,ha="right" if rotation else "center",fontsize=fs*.945)
    ax.set_xlim(-.638,n-.362);ax.tick_params(pad=1.344,length=2.516,labelsize=fs*.94)
    ax.yaxis.set_major_locator(MaxNLocator(d.get("ticks",4)))
    ax.margins(y=.144);axis_names(ax,d,fs)
    for entry in d.get("brackets",[]):
        low,high,h,label=entry
        if not str(label).strip():continue
        p=ax.get_xaxis_transform()
        ax.plot([low,low,high,high],[h-.025,h,h,h-.025],c=INK,lw=.573,transform=p,clip_on=False)
        ax.text((low+high)/2,h+.025,label,ha="center",va="bottom",fontsize=fs,transform=p)


def individual_panel(ax,box,d,fs=7.32):
    q=board_axis(ax,box,fs,False)
    individual_values(q,d,fs)
    return q


def stat_trace(ax,box,d,fs=7.142,legend=False):
    q=board_axis(ax,box,fs)
    for s in d["series"]:
        x,y=paired(s);shade=s["color"]
        q.plot(x,y,c=shade,lw=s.get("lw",1.124),label=s.get("name"),ls=s.get("ls","-"),marker=s.get("marker"),ms=2.719)
        if "error" in s:
            v=vector(s["error"]);q.errorbar(x,y,yerr=v,fmt="none",ecolor=shade,lw=.765,capsize=1.431,capthick=.485)
        if "low" in s:q.fill_between(x,s["low"],s["high"],color=shade,alpha=.186,lw=0)
    if legend:q.legend(loc=d.get("legend","best"),fontsize=fs*.899,handlelength=1.34,labelspacing=.237,handletextpad=.429)
    q.tick_params(pad=1.416)
    q.margins(x=.024,y=.096);axis_names(q,d,fs)
    return q


def sample_denseMeasurements(rng):
    a = dict(assets=media_slots(['Graded sample ' + str(j) for j in range(4)], 'contain'), seed=int(rng.integers(10000)), fraction=rng.integers(1, 34, (3, 4)), title='Field scores')
    charts = []
    cmap = ['#bd3649', '#22242a']
    for j in range(7):
        n = [4, 4, 4, 2, 2, 4, 4][j]
        med = rng.uniform(3.1, 8.9, n)
        p = synthetic_categories(rng, med, 1.2, 17 if j > 2 else 43, tones=cmap, ylabel=['Mean score', 'Response', 'Mean score', 'Index', 'Index', 'Response', 'Response'][j])
        p.update(fade=0.858, solid=True, size=3.46)
        charts.append(p)
    t = np.linspace(2, 68, 113)
    scores = []
    for j, tone in enumerate(cmap):
        p = t + rng.normal(0, 3, len(t))
        v = 6.764 + 1.603 * j + -0.047 * p + rng.normal(0, 1.48, len(t))
        scores.append(dict(x=p, y=v, tone=tone))
    a.update(scatter=scores, tests=charts[:2], clouds=stat_clouds(rng, 2))
    x = [1, 2, 3, 4]
    b = dict(tests=charts[2:5], clouds=stat_clouds(rng, 4), profiles=dict(series=[dict(x=x, y=rng.uniform(6, 19, 4), color=tone, marker='o', name=tag) for tone, tag in zip(cmap, ['Case I', 'Case II'])], ylabel='Index', xlabel='Bin'))
    x = np.arange(5)
    c = dict(tests=charts[5:], clouds=stat_clouds(rng, 8), history=dict(series=[dict(x=x, y=np.cumsum(rng.uniform(1, 18, len(x))), error=rng.uniform(0.2, 6, len(x)), color=tone, marker='.', name=tag) for tone, tag in zip(['#bf4d4c', '#2283b5', '#e19929'], list('ABC'))], xlabel='Day', ylabel='Cumulative'))
    return dict(a=a, b=b, c=c)


def stat_clouds(rng, n):
    rows = []
    for j in range(n):
        p = rng.uniform(-0.63, 0.854)
        z = rng.multivariate_normal([0.49 + 0.089 * np.cos(j), 0.517], [[1, p], [p, 1]], 476) * 0.164
        a, b = (0.39 + z[:, 0], 0.461 + z[:, 1])
        keep = (a >= 0) & (a <= 1) & (b >= 0) & (b <= 1)
        rows.append(dict(x=a[keep], y=b[keep], limits=[0.564, 0.426], tag='Group ' + str(j + 1)))
    return rows


def gated_cloud(ax,box,d,fs=5.823,loud=False,show=True):
    q=board_axis(ax,box,fs,True,3);x,y=paired(d);a,b=d["limits"]
    if min(min(x),min(y),a,b)<0 or max(max(x),max(y),a,b)>1:raise ValueError("分区坐标与界线需归一至 [0,1]，避免占比包含框外的点")
    if loud:
        v=np.histogram2d(x,y,bins=17,range=[[0,1],[0,1]])[0]
        k=v[np.clip((x*17).astype(int),0,16),np.clip((y*17).astype(int),0,16)]
        q.scatter(x,y,s=1.213,c=k,cmap="turbo",lw=0)
    else:q.scatter(x,y,s=1.513,c=INK,lw=0,alpha=.365)
    q.axvline(a,color="#565759",lw=.622);q.axhline(b,color="#565759",lw=.622)
    q.set(xlim=(0,1),ylim=(0,1));q.set_xticks([]);q.set_yticks([])
    rate=np.mean((x>a)&(y>b))
    q.text(.974,.982,f"{rate:.0%}",ha="right",va="top",transform=q.transAxes,fontsize=fs,bbox=dict(fc="#ffffffa8",ec="none",pad=.293))
    if show:q.set_title(d.get("tag",""),fontsize=fs*1.136,pad=1.422)
    return q


def draw_denseTop(ax,d,i):
    drawing_board(ax,780,164)
    for j in range(4):
        box=[7+67*(j%2),84-67*(j//2),64,62]
        if not artwork(ax,d,j,box):
            mock_texture(ax,box,d["seed"]+j,["#090911","#505054","#dddddd"],mode="cut",detail=46)
        panel_stamp(ax,box[0]+2,box[1]+60,str(j),6.993,PAPER,back=INK)
    sheet_note(ax,66,8,d["title"],7.213)
    for x,s in [(1,"a"),(280,"b"),(574,"c")]:panel_stamp(ax,x,163,s,10.327)
    q=board_axis(ax,[170,28,80,108],6.541)
    vals=np.array(d["fraction"],float)
    if np.min(vals)<0 or min(vals.sum(1))<=0:raise ValueError("各档按非负数量登记")
    p=100*vals/vals.sum(1)[:,None];base=np.zeros(len(p))
    for k,tone in enumerate(["#b72033","#358fa4","#b5cdd7","#cacacc"]):
        q.bar(range(len(p)),p[:,k],.686,bottom=base,fc=tone,lw=.564,ec=INK,label=str(k))
        base+=p[:,k]
    q.set_xticks(range(len(p)),names(len(p)));q.set_ylim(0,100)
    q.legend(fontsize=5.839,ncol=4,loc="lower center",bbox_to_anchor=(.5,1.015),handlelength=.97,handletextpad=.186,columnspacing=.444)
    q.set_ylabel("Share (%)",fontsize=7.223)
    q=board_axis(ax,[313,29,92,111],6.881)
    for s in d["scatter"]:
        x,y=paired(s);m,b=np.polyfit(x,y,1)
        q.scatter(x,y,s=3.364,lw=0,c=s["tone"],alpha=.812)
        q.plot(x,m*x+b,c=s["tone"],lw=1.144)
    q.set_xlabel("Index",fontsize=7.117);q.set_ylabel("Score",fontsize=7.239)
    for x,v in zip([449,690],d["tests"]):individual_panel(ax,[x,29,81,111],v,6.941)
    for k,item in enumerate(d["clouds"]):gated_cloud(ax,[586,85-67*k,54,52],item,5.897)


def draw_denseMiddle(ax,d,i):
    drawing_board(ax,780,168)
    for x,s in [(1,"d"),(166,"e"),(326,"f"),(375,"g"),(509,"h")]:panel_stamp(ax,x,165,s,10.137)
    stat_trace(ax,[32,29,103,106],d["profiles"],6.826,True)
    for x,w,v in zip([209,408,691],[99,66,83],d["tests"]):individual_panel(ax,[x,29,w,106],v,7.217)
    for j,(x,c) in enumerate([(335,"#4a729c"),(357,"#cb7a60")]):
        plate_rect(ax,[x,39,15,84],fc=blend(c,PAPER,.817),ec="none")
        sheet_note(ax,x+7,83,"Group "+str(j+1),7.051,rot=90)
    for k,item in enumerate(d["clouds"]):gated_cloud(ax,[524+63*(k%2),87-65*(k//2),57,50],item,5.967)


def draw_denseLower(ax,d,i):
    drawing_board(ax,780,160)
    for x,s in [(1,"i"),(306,"j"),(612,"k")]:panel_stamp(ax,x,156,s,10.162)
    for k,item in enumerate(d["clouds"]):
        j=k%4
        gated_cloud(ax,[24+306*(k//4)+67*(j%2),83-63*(j//2),59,49],item,6.217)
    for x,v in zip([195,502],d["tests"]):individual_panel(ax,[x,25,85,108],v,7.088)
    stat_trace(ax,[653,27,115,107],d["history"],6.798,True)


def board_axis(ax,box,fs=6.75,frame=False,ticks=4):
    left,bottom,width,height=box
    u,v=ax.get_xlim();x,y=ax.get_ylim()
    b=subpanel(ax,[(left-u)/(v-u),(bottom-x)/(y-x),width/(v-u),height/(y-x)],fs,frame,ticks)
    b.set_zorder(5);return b


def mock_texture(ax,box,seed,palette=None,z=1.423,mode="grain",detail=57):
    """与任何原始影像无关的合成纹理。正式模式在调用此函数前必须读取素材。"""
    rng=np.random.default_rng(seed)
    x,y,w,h=box;nx=detail;ny=max(9,round(detail*h/w))
    a,b=np.meshgrid(np.linspace(0,1,nx),np.linspace(0,1,ny))
    v=rng.normal(0,.396,(ny,nx))
    if mode=="grain":v+=.23*np.cos(29*a+12*b)
    if mode=="stripe":v+=.423*np.cos(72*b+np.sin(34*a))
    if mode=="frame":v+=.527*np.cos(6.421*b+7.24*np.sin(a*2.115))+.37*np.sin(9*a+4*b)
    if mode=="spot":
        v*=.235
        for _ in range(36):
            u,r=rng.random(2)
            v+=rng.uniform(.21,1.34)*np.exp(-((a-u)**2+(b-r)**2)*rng.uniform(100,1200))
        v-=.665
    if mode=="cut":
        v*=.28
        for u,r,dx,dy,tone in [(.5,.5,.394,.466,.736),(.5,.5,.37,.427,-.382),(.29,.44,.086,.231,.292),(.688,.433,.087,.22,.258),
                                   (.55,.67,.18,.077,-.295),(.5,.64,.029,.26,.417)]:
            v+=np.where(((a-u)/dx)**2+((b-r)/dy)**2<1,tone,0)
        v-=.961
    cmap=colors.LinearSegmentedColormap.from_list("sample",palette or ["#0d0e12","#8b8b8c","#f7f7f7"])
    ax.pcolormesh(np.linspace(x,x+w,nx+1),np.linspace(y,y+h,ny+1),v,vmin=-.986,vmax=.987,cmap=cmap,zorder=z)


def asset_slot(name,required=True,fit="contain"):
    """路径和来源记录随 JSON 走。演示图只提供矢量图层示例。"""
    return dict(role=name,image="",source="",required=required,fit=fit)


def local_asset(asset,root):
    """从输入表同目录或其子目录读取位图，不跟随指向外部的链接。"""
    value=asset.get("image","")
    if not isinstance(value,str) or not value.strip():
        raise ValueError("请提供当前项目素材 "+str(asset.get("role","")))
    p=Path(value)
    base=Path(root).resolve()
    if p.is_absolute() or p.drive or ".." in p.parts or ":" in value:
        raise ValueError("请把素材放在输入 JSON 旁，用相对路径引用")
    path=(base/p).resolve()
    if not path.is_relative_to(base) or path.suffix.lower() not in {".png",".jpg",".jpeg",".tif",".tiff",".bmp"}:
        raise ValueError("请使用本地 PNG、JPEG、BMP 或 TIFF 文件")
    arr=imread(path)
    if arr.ndim not in (2,3) or min(arr.shape[:2])<1:raise ValueError("无法读取图片像素 "+value)
    return arr


def place_asset(ax,d,asset,box,mask=None,z=2.6):
    """实拍图等比例显示，可选择保留完整图幅或裁至版心。返回每像素宽度和实际位置。"""
    if not asset.get("image"):
        if asset.get("required",True) and not d.get("_demo"):
            raise ValueError("正式出图需提供本题素材 "+str(asset.get("role","")))
        return None
    if not d.get("_demo") and not str(asset.get("source") or "").strip():
        raise ValueError("请在 source 记录素材的取得方式或来源 "+str(asset.get("role","")))
    arr=local_asset(asset,d.get("_root","."))
    ph,pw=arr.shape[:2];x,y,w,h=box
    if asset.get("fit","contain") not in ("contain","cover"):raise ValueError("fit 请用 contain 或 cover")
    a=(max if asset.get("fit")=="cover" else min)(w/pw,h/ph)
    x0=x+(w-a*pw)/2;y0=y+(h-a*ph)/2
    p=ax.imshow(arr,extent=(x0,x0+pw*a,y0,y0+ph*a),origin="upper",interpolation="none",
                cmap="gray",aspect=ax.get_aspect(),zorder=z)
    if mask is None:mask=patches.Rectangle((x,y),w,h,transform=ax.transData)
    p.set_clip_path(mask)
    if asset.get("scale_pixels") is not None:
        length=float(asset["scale_pixels"])*a
        if not 0<length<=.87*min(w,pw*a) or not asset.get("scale_label"):
            raise ValueError("请核对标尺像素宽度、原图尺寸与实际标注")
        x1=max(x,x0)+.057*min(w,pw*a);y1=max(y,y0)+.067*min(h,ph*a)
        c=asset.get("scale_color",PAPER)
        wire(ax,[(x1,y1),(x1+length,y1)],c,2.162,0,z=z+.044)
        sheet_note(ax,x1,y1+.036*min(h,ph*a),asset["scale_label"],asset.get("scale_font",7.02),c,
                   ha="left",va="bottom",z=z+.075)
    return dict(scale=a,extent=(x0,y0,pw*a,ph*a),pixels=[pw,ph])


def artwork(ax,d,k,box,z=2.6,r=0):
    """必需的影像格。正式出图不绘制示教底图，仅允许载入自有素材。"""
    asset=dict(d["assets"][k],required=True)
    mask=None
    if r:mask=plate_rect(ax,box,fc="none",ec="none",r=r,z=z-.01)
    return place_asset(ax,d,asset,box,mask,z)


def media_slots(names,fit="cover"):
    return [asset_slot(name,True,fit) for name in names]


def panel_stamp(ax,x,y,s,fs=10,c=INK,back=None,va="top",z=6):
    args=dict(bbox=dict(fc=back,ec="none",pad=1.83)) if back else {}
    sheet_note(ax,x,y,s,fs,c,True,ha="left",va=va,z=z,**args)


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


def subpanel(ax,box,fs=6.8,frame=False,ticks=4):
    a=ax.inset_axes(box)
    if not frame:a.spines[["top","right"]].set_visible(False)
    a.xaxis.set_major_locator(MaxNLocator(ticks))
    a.yaxis.set_major_locator(MaxNLocator(ticks))
    a.tick_params(length=1.95,width=.55,pad=1.53,labelsize=fs)
    a.spines[:].set_linewidth(.621)
    return a


DRAW = {
    'denseLower': draw_denseLower,
    'denseMiddle': draw_denseMiddle,
    'denseTop': draw_denseTop,
}
EXAMPLE = sample_denseMeasurements
make_example = page_sample
render = page_render


if __name__ == "__main__":
    main()
