"""N17 · 重复干预的时间轨迹与终点
独立示例 · B 部分接近。使用模拟数据，仅用于看画法。
Reference: https://www.nature.com/articles/s41586-026-10432-8/figures/10

python N17.py --data data.json --out figures --format svg pdf png
python N17.py --write-example copy.json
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
ID = 'N17'
SEED = 17
PALETTE = ['#0001FC', '#FB0206', '#9A99FF', '#FD9999']
SIZE = (13.172, 16.907)
PANELS = [
    ('a', 'traceWave', (0.005, 0.818, 0.99, 0.17)),
    ('b', 'traceTests', (0.005, 0.641, 0.99, 0.165)),
    ('c', 'traceCollection', (0.005, 0.433, 0.99, 0.196)),
    ('d', 'moreTraces', (0.005, 0.282, 0.99, 0.141)),
    ('e', 'lastTests', (0.005, 0.021, 0.99, 0.252)),
]
MARKS = [[], [], [], [], []]
DESIGN = {'letter': 11.33}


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


def board_axis(ax,box,fs=6.75,frame=False,ticks=4):
    left,bottom,width,height=box
    u,v=ax.get_xlim();x,y=ax.get_ylim()
    b=subpanel(ax,[(left-u)/(v-u),(bottom-x)/(y-x),width/(v-u),height/(y-x)],fs,frame,ticks)
    b.set_zorder(5);return b


def panel_stamp(ax,x,y,s,fs=10,c=INK,back=None,va="top",z=6):
    args=dict(bbox=dict(fc=back,ec="none",pad=1.83)) if back else {}
    sheet_note(ax,x,y,s,fs,c,True,ha="left",va=va,z=z,**args)


def study_group(rng, n=2, ylabel='Value', tones=None, view='mean', points=6):
    means = rng.uniform(8, 31, n)
    d = synthetic_categories(rng, means, 1.733, points, tones=tones or ['#18191e', '#7fafd2'], view=view, ylabel=ylabel)
    d.update(solid=view == 'points', ticks=3, fade=0.176, size=6.873)
    return d


def group_band(rng, tones, title=''):
    x = np.linspace(0, 10, 119)
    rows = []
    for j, tone in enumerate(tones):
        y = rng.uniform(0.026, 0.138, len(x))
        q = rng.uniform(3.088, 8.04)
        y += np.exp(-0.5 * ((x - q) / rng.uniform(0.311, 1.242)) ** 2)
        if j % 2:
            y += 0.418 * np.exp(-0.5 * ((x - q + 1.743) / 0.627) ** 2)
        rows.append(dict(values=y, color=tone, tag=chr(65 + j)))
    return dict(x=x, bands=rows, title=title, xlabel='Level')


def band_stack(ax,box,d,fs=7.142):
    """各行只比较形状。单行按最大高度归一化，共享同一横坐标。"""
    x=vector(d["x"]);n=len(d["bands"])
    q=board_axis(ax,box,fs,True,3)
    if np.any(np.diff(x)<=0):raise ValueError("横坐标严格递增")
    for j,t in enumerate(d["bands"]):
        v=vector(t["values"]);tone=t["color"]
        if len(v)!=len(x) or v.min()<0:raise ValueError("逐行给出与横坐标相同长度的非负读数")
        y=j+.863*v/(max(v) if max(v)>0 else 1.)
        q.fill_between(x,j,y,fc=tone,alpha=.367,lw=0)
        q.plot(x,y,lw=.686,c=tone)
        q.axhline(j,c=tone,lw=.459)
    q.set_ylim(0,n+.04);q.set_xlim(x[0],x[-1])
    q.set_yticks(np.arange(n)+.43,[t["tag"] for t in d["bands"]],fontsize=fs*.936)
    q.tick_params(pad=1.36,length=1.793);axis_names(q,d,fs)
    return q


def change_scores(rng, title):
    n = 1562
    x = rng.standard_t(3, n) * 0.712
    y = 0.314 * abs(x) + rng.exponential(0.483, n)
    return dict(x=x, y=y, xcut=0.987, ycut=1.033, title=title, xlabel='Change', ylabel='Score', labels={str(int(j)): 'P' + str(i + 1) for i, j in enumerate(np.argsort(y)[-5:])})


def threshold_map(ax,box,d,fs=7.164,split=False):
    """双向差异量与非负评分。两条竖线和横线全由调用者给出，无隐含的统计检验。"""
    x,y=paired(d)
    a,b=d["xcut"],d["ycut"]
    if a<0 or b<0 or min(y)<0:raise ValueError("评分和阈值均需非负")
    q=board_axis(ax,box,fs)
    keep=(abs(x)>=a)&(y>=b)
    c=np.where(keep,np.where(x<0,"#2121d5" if split else "#dd1421","#ec1730"),INK)
    q.scatter(x[~keep],y[~keep],s=3.182,ec=INK if split else "none",fc=PAPER if split else INK,lw=.376)
    q.scatter(x[keep],y[keep],s=4.72,fc=c[keep],lw=0,zorder=3)
    for u in [-a,a]:q.axvline(u,c=("#2121d5" if u<0 else "#ed162a") if split else INK,ls="--",lw=.783)
    q.axhline(b,c=INK,lw=.646,ls="--")
    r=max(abs(x).max(),a,.001)*1.21;q.set(xlim=(-r,r),ylim=(0,max(y.max(),b,.01)*1.16))
    q.tick_params(length=2.491,pad=1.465);axis_names(q,d,fs)
    q.text(.957,.934,f"n = {len(x)}",ha="right",va="top",fontsize=fs,transform=q.transAxes)
    point_names(q,np.c_[x[keep],y[keep]],[(label,x[int(k)],y[int(k)],INK,(11,3)) for k,label in d.get("labels",{}).items()],1.63,fs*.891)


def sample_course(rng, k=0, n=2):
    t = np.linspace(0, 24, 19)
    events = [5, 11, 19]
    a, b, c = events
    tone = ['#1716eb', '#f30917', '#29292a', '#9a83c4', '#90a87c']
    series = []
    for j in range(n):
        mu = 42 + 13 * j + 4 * k
        y = np.select([t < a, t < b, t < c], [mu, mu * 0.474, mu * 1.62], default=mu * 0.133)
        y = np.maximum(0, y + rng.normal(0, 2.812, len(t)))
        series.append(dict(name='Set ' + chr(65 + j), x=t, y=y, error=rng.uniform(0.911, 5.14, len(t)), color=tone[j % len(tone)], marker=['o', 's', '^', 'D', 'v'][j % 5], lw=0.947, ls='-' if j < 2 else '--'))
    return dict(series=series, events=events, tags=['T1', 'T2', 'T3'], xlabel='Time', ylabel='Signal')


def course_box(ax,box,d,fs=6.851,legend=False):
    q=stat_trace(ax,box,d,fs)
    if len(d["events"])!=len(d["tags"]):raise ValueError("时刻与标签数量不一致")
    for x,t in zip(d["events"],d["tags"]):
        q.axvline(x,c=INK,ls="--",lw=.613,zorder=.762)
        q.text(x,1.034,t,ha="center",va="bottom",fontsize=fs*.932,transform=q.get_xaxis_transform())
    q.xaxis.set_major_locator(MaxNLocator(4));q.yaxis.set_major_locator(MaxNLocator(3))
    if legend:q.legend(loc="lower left",bbox_to_anchor=(-.138,1.153),borderpad=0,fontsize=fs*.948,
                       ncol=2,handlelength=1.464,handletextpad=.43,columnspacing=1.029,labelspacing=.324)
    return q


def red_comparisons(rng, n=4, kind='mean'):
    blue = '#1412f2'
    red = '#ef0412'
    p = study_group(rng, n, 'Value', [blue, '#747aff', red, '#ff797b'] if n > 2 else [blue, red], kind, points=5)
    p.update(size=4.931, fade=0.035)
    return p


def dual_band(rng, n=4):
    return group_band(rng, ['#1716ed', '#928afb', '#ee142d', '#ff8793'] if n == 4 else ['#1517f1', '#6461ed', '#868af9', '#ec0a19', '#f24447', '#f58f92'] if n == 6 else ['#a9a9ae', '#1615e8', '#ec0615'])


def sample_responseAtlas(rng):

    def panel(series, groups, bands):
        return dict(signals=[sample_course(rng, j % 3, n) for j, n in enumerate(series)], groups=[red_comparisons(rng, abs(m), 'points' if m < 0 else 'mean') for m in groups], bands=[dual_band(rng, n) for n in bands])
    a = panel([3], [3, -2, -2], [])
    a.update(clouds=stat_clouds(rng, 2))
    for k in [1, 2]:
        a['groups'][k]['paired'] = True
    b = panel([2, 2], [12], [3, 3])
    b.update(steps=['Start', 'Stage I', 'Stage II', 'Result'])
    c = panel([2, 2, 5, 3, 3, 3], [-2, -2, 2, 2], [3])
    d = panel([3, 3], [-3, -3], [6, 6, 6])
    e = panel([3, 3], [3, 3, 2, -2, 6, 6, 6], [3, 3])
    e.update(scores=change_scores(rng, 'Contrast'), steps=['Stage I', 'Stage II'])
    e['groups'][3]['paired'] = True
    return dict(a=a, b=b, c=c, d=d, e=e)


def draw_traceWave(ax,d,i):
    drawing_board(ax,785,169)
    for j,x in enumerate([1,246]):panel_stamp(ax,x,165,"ab"[j],12.392)
    course_box(ax,[28,42,115,77],d["signals"][0],6.811,True)
    individual_panel(ax,[181,42,44,78],d["groups"][0],6.763)
    for j,cloud in enumerate(d["clouds"]):
        x=269+99*j
        gated_cloud(ax,[x,42,95,84],cloud,7.276)
        individual_panel(ax,[515+156*j,42,79,78],d["groups"][j+1],6.562)
    wire(ax,[(271,146),(463,146)],INK,.733,0)


def draw_traceTests(ax,d,i):
    drawing_board(ax,785,166)
    for j,x in enumerate([1,544,673]):panel_stamp(ax,x,164,"cde"[j],12.142)
    for j,tag in enumerate(d["steps"]):
        x=30+91*j
        sheet_note(ax,x,152,tag,7.891)
        if j:wire(ax,[(x-88,140),(x,140)],[INK,"#1a1ee4","#fa0c13"][j-1],1.627,7)
    for j,case in enumerate(d["signals"]):
        course_box(ax,[26+158*j,26,117,75],case,6.882,True)
        band_stack(ax,[557+129*j,28,90,98],d["bands"][j],6.952)
    individual_panel(ax,[338,26,184,84],d["groups"][0],6.761)


def draw_traceCollection(ax,d,i):
    drawing_board(ax,785,196)
    for j,x in enumerate([1,182,377,502]):panel_stamp(ax,x,194,"fghi"[j],11.657)
    for j in range(2):
        course_box(ax,[24+188*j,121,86,47],d["signals"][j],6.254,True)
        individual_panel(ax,[143+188*j,121,36,49],d["groups"][j],6.223)
    individual_panel(ax,[416,121,51,52],d["groups"][2],6.626)
    course_box(ax,[546,121,184,43],d["signals"][2],6.318,True)
    panel_stamp(ax,1,98,"j",11.657)
    for j in range(3):course_box(ax,[23+173*j,23,119,45],d["signals"][3+j],6.162,True)
    panel_stamp(ax,535,94,"k",11.657)
    band_stack(ax,[555,28,98,57],d["bands"][0],6.525)
    individual_panel(ax,[703,25,58,59],d["groups"][3],6.524)


def draw_moreTraces(ax,d,i):
    drawing_board(ax,785,141)
    for j,x in enumerate([1,181,374]):panel_stamp(ax,x,140,"lmn"[j],11.655)
    for j,case in enumerate(d["signals"]):
        course_box(ax,[25+182*j,31,81,72],case,6.379,True)
        individual_panel(ax,[138+182*j,34,39,75],d["groups"][j],6.135)
    for j,band in enumerate(d["bands"]):
        band_stack(ax,[393+131*j,38,111,96],band,6.449)


def draw_lastTests(ax,d,i):
    drawing_board(ax,785,253)
    for letter,x,y in [("o",1,250),("p",238,248),("q",539,149),("r",666,149)]:panel_stamp(ax,x,y,letter,11.884)
    for j,case in enumerate(d["signals"]):
        x=27+118*j
        sheet_note(ax,x+42,239,d["steps"][j],7.581)
        wire(ax,[(x,229),(x+88,229)],INK,.743,6)
        course_box(ax,[x,135,88,57],case,6.527,True)
        individual_panel(ax,[x+12,43,64,57],d["groups"][j],6.426)
    threshold_map(ax,[271,43,188,172],d["scores"],7.348,True)
    for j in range(3):
        individual_panel(ax,[509+95*j,181,67,57],d["groups"][4+j],6.385)
    for j,band in enumerate(d["bands"]):
        band_stack(ax,[559+130*j,83,82,58],band,6.653)
        individual_panel(ax,[582+130*j,12,41,42],d["groups"][j+2],6.267)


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


def point_names(ax,xy,items,block=6,fs=8.8):
    """按排版点距试排，优先避开所有点、相邻标签和边框。"""
    from matplotlib.textpath import TextPath
    ax.get_xlim();ax.get_ylim()  # 在计算字距前刷新惰性缩放。
    scatter=np.array(ax.transData.transform(np.asarray(xy,float)))*72/ax.figure.dpi
    frame=np.array(ax.bbox.extents)*72/ax.figure.dpi
    reserved=[(x-block,y-block,x+block,y+block) for x,y in scatter]
    for name,a,b,c,prefer in items:
        x,y=ax.transData.transform((a,b))*72/ax.figure.dpi
        bounds=TextPath((0,0),str(name),size=fs).get_extents()
        w,h=max(fs*.27,bounds.width*.5)+1.7,fs*.56+1
        def cost(delta):
            u,v=x+delta[0],y+delta[1]
            box=(u-w,v-h,u+w,v+h)
            edge=sum(max(0,z) for z in (frame[0]+2-box[0],frame[1]+2-box[1],box[2]-frame[2]+2,box[3]-frame[3]+2))
            overlap=sum(max(0,min(box[2],t)-max(box[0],s))*max(0,min(box[3],q)-max(box[1],r)) for s,r,t,q in reserved)
            return 50*edge+overlap,box
        options=[prefer]
        for off in (0,5,11,17,25):
            dx,dy=w+block+off,h+block+off
            options+=[(dx,0),(-dx,0),(0,-dy),(0,dy),(dx,-dy),(-dx,dy),(dx,dy),(-dx,-dy)]
        chosen=min(options,key=lambda p:cost(p)[0])
        reserved.append(cost(chosen)[1])
        ax.annotate(str(name),(a,b),xytext=chosen,textcoords="offset points",ha="center",va="center",color=c,fontsize=fs)


def subpanel(ax,box,fs=6.8,frame=False,ticks=4):
    a=ax.inset_axes(box)
    if not frame:a.spines[["top","right"]].set_visible(False)
    a.xaxis.set_major_locator(MaxNLocator(ticks))
    a.yaxis.set_major_locator(MaxNLocator(ticks))
    a.tick_params(length=1.95,width=.55,pad=1.53,labelsize=fs)
    a.spines[:].set_linewidth(.621)
    return a


DRAW = {
    'lastTests': draw_lastTests,
    'moreTraces': draw_moreTraces,
    'traceCollection': draw_traceCollection,
    'traceTests': draw_traceTests,
    'traceWave': draw_traceWave,
}
EXAMPLE = sample_responseAtlas
make_example = page_sample
render = page_render


if __name__ == "__main__":
    main()
